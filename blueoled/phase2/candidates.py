"""Classify observed candidate failures and compute exact replacement oracles."""

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, Draw

from ..acquire import write_json
from ..audit import PROCESSED
from ..experiment import interval, with_gaps
from .common import RAW, capture, run_option

KEYS = ("gap", "s1", "f1")
METHODS = {"TD-DFT":"TDDFT_", "SA-CASSCF":"SA_CASSCF_", "SC-NEVPT2":"NEVPT2_"}
CORE = ["ASIHOZ","QIHFAQ"]
PARENT = ["GITWEO","MUKJOR","VUYYIA"]


def property_pass(frame, source, target):
    value = frame[f"{source}_{target}"]
    if target == "gap":
        return interval(value,0,.20)
    if target == "s1":
        return interval(value,2.7,3.2)
    return value.ge(.05)


def family(mol):
    aromatic = [ring for ring in mol.GetRingInfo().AtomRings()
                if all(mol.GetAtomWithIdx(i).GetIsAromatic() for i in ring)]
    if any(mol.GetAtomWithIdx(i).GetSymbol()!="C" for ring in aromatic for i in ring):
        return "heteroaromatic"
    if any(len(set(a)&set(b))>=2 for a,b in combinations(aromatic,2)):
        return "fused_aromatic_carbocycle"
    if aromatic:
        return "other_aromatic_carbocycle"
    if mol.GetRingInfo().NumRings():
        return "nonaromatic_ring"
    return "acyclic"


def screen(run):
    frame = with_gaps(pd.read_parquet(PROCESSED/"paired_screening.parquet"))
    split = pd.read_csv("results/split_manifest.csv",dtype=str,keep_default_na=False)
    frame = frame.merge(split[["id","partition","group"]],on="id",validate="one_to_one")
    if len(frame)!=1581:
        raise ValueError("Paired screening cohort changed")
    for tier in ("lf","hf"):
        for target in KEYS:
            frame[f"{target}_pass_{tier}"] = property_pass(frame,tier,target)
        frame[f"all_pass_{tier}"] = frame[[f"{target}_pass_{tier}" for target in KEYS]].all(axis=1)

    molecules = [Chem.MolFromSmiles(text) for text in frame["canonical_smiles"]]
    frame["family"] = [family(mol) for mol in molecules]
    frame["heavy_atoms"] = [mol.GetNumHeavyAtoms() for mol in molecules]
    frame["heteroatoms"] = [Descriptors.NumHeteroatoms(mol) for mol in molecules]
    frame["rotatable_bonds"] = [Descriptors.NumRotatableBonds(mol) for mol in molecules]
    frame["selenium_atoms"] = [sum(atom.GetSymbol()=="Se" for atom in mol.GetAtoms()) for mol in molecules]
    frame["silicon_atoms"] = [sum(atom.GetSymbol()=="Si" for atom in mol.GetAtoms()) for mol in molecules]
    frame["lf_failure_combination"] = [
        "+".join(key for key,passed in zip(KEYS,values) if not passed)
        for values in frame[[f"{key}_pass_lf" for key in KEYS]].to_numpy()
    ]
    frame["lf_fail_n"] = (~frame[[f"{key}_pass_lf" for key in KEYS]]).sum(axis=1)
    failures = frame.loc[frame["all_pass_hf"]&~frame["all_pass_lf"]].copy()
    if len(failures)!=23 or set(CORE)-set(failures["id"]):
        raise ValueError("Expected the immutable 23 Phase 1 failures")
    selected = ["id","partition","connectivity","scaffold","group","family","canonical_smiles","lf_failure_combination","lf_fail_n",
                "heavy_atoms","heteroatoms","rotatable_bonds","selenium_atoms","silicon_atoms"]
    selected += [f"{tier}_{key}" for tier in ("lf","hf") for key in KEYS]
    selected += [f"{key}_pass_{tier}" for tier in ("lf","hf") for key in KEYS]
    failures[selected].to_csv(run/"candidate_failure_taxonomy.csv",index=False)
    summary = failures.groupby(["partition","lf_failure_combination"]).size().rename("n").reset_index()
    summary.to_csv(run/"candidate_failure_summary.csv",index=False)

    derived = []
    for subset, sample in [("all",frame), *list(frame.groupby("partition"))]:
        ref = sample["all_pass_hf"]
        for n in range(4):
            for oracle_keys in combinations(KEYS,n):
                mask = np.logical_and.reduce([sample[f"{key}_pass_{'hf' if key in oracle_keys else 'lf'}"]
                                              for key in KEYS])
                tp = int((mask&ref).sum())
                fn = int((~mask&ref).sum())
                fp = int((mask&~ref).sum())
                derived.append({"scope":subset,"n":len(sample),"perfect_reference_replacement":"+".join(oracle_keys) or "none",
                                "tp":tp,"fp":fp,"fn":fn,"reference_positive":tp+fn,"predicted_positive":tp+fp,
                                "recall_upper_bound":tp/(tp+fn) if tp+fn else None,
                                "interpretation":"perfect replacement counterfactual; not model performance"})
    pd.DataFrame(derived).to_csv(run/"candidate_oracle_ablation.csv",index=False)

    all_groups = frame.groupby(["partition","family"]).agg(
        paired_n=("id","size"),high_fidelity_positives=("all_pass_hf","sum"),groups_n=("group","nunique")).reset_index()
    by_failure = failures.groupby(["partition","family","lf_failure_combination"]).agg(
        failure_n=("id","size"),scaffold_groups=("group","nunique"),
        median_heavy_atoms=("heavy_atoms","median"),median_rotatable_bonds=("rotatable_bonds","median")).reset_index()
    all_groups.merge(by_failure,on=["partition","family"],how="left").to_csv(run/"candidate_chemical_families.csv",index=False)
    print(summary.to_string(index=False),flush=True)


def state_table(run):
    raw = pd.read_csv(RAW["zenodo"],keep_default_na=False).set_index("ID")
    rows = []
    for mol in CORE:
        for method,prefix in METHODS.items():
            rec = raw.loc[mol]
            s1,s2,t1,t2,f1,f2 = (float(rec[prefix+col]) for col in ("E(S1)","E(S2)","E(T1)","E(T2)","f(S1)","f(S2)"))
            data = {"id":mol,"method":method,"s1_ev":s1,"s2_ev":s2,"t1_ev":t1,"t2_ev":t2,"f1":f1,"f2":f2,
                    "signed_gap_ev":s1-t1,"s2_minus_s1_ev":s2-s1,"source":"Zenodo v1 CSV"}
            for key,e,f in (("s1",s1,f1),("s2",s2,f2)):
                data[f"inferred_abs_mu_{key}_debye"] = np.sqrt(3*f*27.211386245988/(2*e))*2.541746473
            rows.append(data)
    pd.DataFrame(rows).to_csv(run/"candidate_state_comparison.csv",index=False)

    parent = pd.read_csv(RAW["liverpool"],keep_default_na=False).set_index("ID")
    img = Draw.MolsToGridImage([Chem.MolFromSmiles(parent.loc[item,"SMILES"]) for item in CORE+PARENT],
                              legends=[f"{item} | audited CSV SMILES" for item in CORE+PARENT],
                              molsPerRow=2,subImgSize=(370,240))
    img.save(run/"candidate_structures.png")
    pd.DataFrame([{"id":item,"raw_doi":parent.loc[item,"doi"],"formula":parent.loc[item,"formula"],
                   "smiles":parent.loc[item,"SMILES"],"s1_ev":parent.loc[item,"E(S1)"],"t1_ev":parent.loc[item,"E(T1)"],
                   "f1":parent.loc[item,"f(S1)"]} for item in CORE+PARENT]).to_csv(run/"case_identifiers.csv",index=False)


if __name__ == "__main__":
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    screen(run)
    state_table(run)
