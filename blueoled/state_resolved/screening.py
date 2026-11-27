"""Compare candidate budgets using OOF energy models and unchanged f forecasts."""

import json
from pathlib import Path
from shutil import which

import numpy as np
import pandas as pd

from ..acquire import sha256, write_json
from ..state_alignment.reevaluate import confusion, rank_summary, prioritize, distance
from .acquisition import RUN, EARLIER

PHASE2 = Path("phase2/20261127-p2-01")
BUDGETS = (10,25,50,100)


def within(frame):
    return frame.pred_s1.between(2.7-1e-12,3.2+1e-12)&frame.assessment_gap.between(0,.2+1e-12)&frame.pred_f1.ge(.05)


def score_order(frame, by_distance=True, diversify=False):
    penalty = distance(frame,frame.assessment_gap)
    if not by_distance:
        frequency = frame.energy_gate_frequency.to_numpy()*frame.pred_f1.ge(.05).to_numpy()
        horizon = np.lexsort((frame.id.to_numpy(),penalty,-frequency))
        penalty = np.argsort(horizon)
    return prioritize(frame,penalty,diversify)


def compare(membership, oof, earlier):
    selected = earlier[["id","group","fold","model","pred_s1","pred_t1","pred_gap","pred_derived_gap","pred_f1"]]
    previous = {name: selected[selected.model.eq(name)].drop(columns="model").copy()
                for name in ("raw_td_dft","ols","nested_mae_selection")}
    ours = oof[oof.model.eq("nested_energy_choice")].drop(columns="model").copy()
    old_f = previous["ols"][["id","pred_f1"]]
    ours = ours.merge(old_f,on="id",validate="one_to_one")
    ours["assessment_gap"] = ours.pred_gap
    strategies = {"raw_tddft_distance":previous["raw_td_dft"],
                  "prior_ols_distance":previous["ols"],
                  "prior_rf_derived_distance":previous["nested_mae_selection"]}
    for name,table in strategies.items():
        table["assessment_gap"] = table["pred_derived_gap" if name=="prior_rf_derived_distance" else "pred_gap"]
    strategies.update({"new_energy_with_fixed_ols_f_distance":ours,
                       "new_energy_with_fixed_ols_f_diversity":ours,
                       "new_energy_frequency_conditioned_on_fixed_f":ours})
    scores, hard, scales = [], [], []
    dev_all = set(ours.id)
    verified = set(membership.index[membership.status.isin(("VERIFIED_CANDIDATE","VERIFIED_NONCANDIDATE"))])&dev_all
    scopes = {"development":dev_all, "verified_p0_development_common":verified}
    truths = {"V0":membership.v0_candidate, "V2":membership.v2_candidate}
    if membership.loc[membership.energy_eligible,"v3_candidate"].notna().all():
        truths["V4"] = membership.v3_candidate.eq(True)
    for scope,ids in scopes.items():
        if not ids:
            continue
        for fold in ("pooled",*sorted(ours.fold.unique())):
            sets = {}
            for name,table in strategies.items():
                frame = table[table.id.isin(ids)&(True if fold=="pooled" else table.fold.eq(fold))]
                if frame.empty:
                    continue
                sets[name] = [score_order(frame,by_distance=not name.endswith("conditioned_on_fixed_f"),
                                          diversify=name.endswith("diversity"))]
                indexed = frame.set_index("id")
                for label,truth in truths.items():
                    hard.append({"cohort":scope,"fold":fold,"reference_version":label,"strategy":name,
                                 **confusion(within(indexed),truth.reindex(indexed.index))})
                if "energy_gate_frequency" in frame:
                    scales.append({"cohort":scope,"fold":fold,"strategy":name,"n":len(frame),
                                   "energy_frequency_median":frame.energy_gate_frequency.median(),
                                   "candidate_distance_median":float(np.median(distance(frame,frame.assessment_gap)))})
            if not sets:
                continue
            pool = sets["raw_tddft_distance"][0]
            sets["random"] = [pool.sample(frac=1,random_state=42+rep) for rep in range(100)]
            for name,ordered in sets.items():
                for label,truth in truths.items():
                    for budget in BUDGETS:
                        rows = pd.DataFrame([rank_summary(order,truth,budget) for order in ordered])
                        scores.append({"cohort":scope,"fold":fold,"reference_version":label,"strategy":name,
                                       "requested_budget":budget,"replicates":len(ordered),**rows.mean(numeric_only=True).to_dict()})
    pd.DataFrame(scores).to_csv(RUN/"budgeted_candidate_recovery.csv",index=False)
    pd.DataFrame(hard).to_csv(RUN/"hard_threshold_candidate_recovery.csv",index=False)
    pd.DataFrame(scales).to_csv(RUN/"energy_rank_score_scale.csv",index=False)
    frequency = ours.energy_gate_frequency
    event = ours.ref_s1.between(2.7-1e-12,3.2+1e-12)&ours.ref_gap.between(0,.2+1e-12)
    calibration = pd.DataFrame({"fold":ours.fold,"frequency":frequency,"event":event,
        "brier":(frequency-event.astype(float))**2,
        "bin":pd.cut(frequency,[-1e-12,.02,.05,.1,.2,1.],include_lowest=True).astype(str)})
    calibration.groupby(["fold","bin"],observed=True).agg(
        n=("event","size"), observed_fraction=("event","mean"), mean_frequency=("frequency","mean"),
        brier=("brier","mean")).reset_index().to_csv(RUN/"energy_gate_calibration.csv",index=False)


def gates(membership):
    group = pd.read_csv(PHASE2/"development_fold_manifest.csv").set_index("id")
    confidence = pd.read_csv(RUN/"reference_label_confidence.csv")
    checked = confidence[(confidence.property=="f(S1)")&confidence.v3_value.notna()].set_index("id")
    population = pd.read_csv(RUN/"audit_population.csv").set_index("id")
    after = checked.join(group[["group","fold"]],how="inner").join(
        membership[["v2_candidate","energy_eligible"]]).join(population[["scaffold","s1_ev","gap_ev"]])
    write_json(RUN/"oscillator_model_gate.json",{
        "status":"BLOCKED_INSUFFICIENT_REPRESENTATIVE_VERIFIED_F1",
        "verified_f1_total":len(checked),"verified_f1_development":len(after),"development_total":len(group),
        "verified_development_groups":after.group.nunique(),"near_f1_0.05_in_development":int(after.v3_value.between(.025,.075).sum()),
        "verified_development_ring_scaffolds":after.scaffold.nunique(),
        "verified_development_acyclic_or_blank":int(after.scaffold.isna().sum()),
        "verified_development_energy_gate_fraction":after.energy_eligible.mean(),
        "overall_development_energy_gate_fraction":membership.reindex(group.index).energy_eligible.mean(),
        "verified_candidate_positive_groups":after.loc[after.v2_candidate,"group"].nunique(),
        "by_fold":{str(f):{"verified":len(s),"positive":int(s.v2_candidate.sum())} for f,s in after.groupby("fold")},
        "verified_f1_quantiles_development":{str(q):float(v) for q,v in after.v3_value.quantile([.1,.25,.5,.75,.9]).items()},
        "sampling":"Priority acquisition over-represents published energy-eligible structures and carrier strength switches.",
        "training":"No new oscillator/dipole model trained. Existing OOF f forecasts are reused unchanged.",
    })
    artifacts = [EARLIER/n for n in ("external_reference_queue.csv","external_reference_protocol.json")]
    engines = {name:which(name) for name in ("orca","g16","g09","gaussian","nwchem","psi4")}
    pilots = {p.stem:json.loads(p.read_text(encoding="utf-8")) for p in sorted((RUN/"pyscf_pilot").glob("*.json"))}
    complete = [key for key,row in pilots.items() if row["case"]!="water" and row.get("status")=="PASS"]
    completed_scf = [key for key,row in pilots.items() if row["case"]!="water" and row.get("scf_converged")]
    first_pair = ("ASIHOZ","QIHFAQ")
    forms = ("xrd","b3lyp")
    protocols = {"m062x":"", "pbe-pilot":".pbe-pilot"}
    expected = [f"{molecule}_{form}_archive{suffix}" for molecule in first_pair
                for form in forms for suffix in protocols.values()]
    completed_pairs = []
    for protocol,suffix in protocols.items():
        for molecule in first_pair:
            xrd,optimized = (pilots.get(f"{molecule}_{form}_archive{suffix}",{}) for form in forms)
            paired = (xrd.get("excited_states",{}),optimized.get("excited_states",{}))
            if not all(row.get("singlet",{}).get("converged") and all(row["singlet"]["converged"]) for row in paired):
                continue
            settings = ("method","grid_level","aux_basis","pyscf_version","charge","spin_2S")
            if any(xrd[key] != optimized[key] for key in settings):
                raise ValueError(f"Inconsistent paired-geometry settings for {molecule}: {protocol}")
            triplets = all(row.get("triplet",{}).get("converged") and all(row["triplet"]["converged"]) for row in paired)
            case = {"id":molecule,"engine":f"PySCF {xrd['pyscf_version']}","protocol":protocol,
                    "method":xrd["method"],"grid_level":xrd["grid_level"],
                    "scope":"ranked states at identical TDDFT protocol",
                    "singlets_converged":True,"triplets_converged":triplets}
            for name,row in zip(("xrd","optimized"),paired):
                singlet = row["singlet"]
                s1 = singlet["excitation_ev"][0]
                t1 = row["triplet"]["excitation_ev"][0] if triplets else None
                case.update({f"{name}_s1_ev":s1,f"{name}_t1_ev":t1,f"{name}_gap_ev":s1-t1 if triplets else None,
                             f"{name}_f1":singlet["oscillator_strength"][0]})
            for field in ("s1_ev","f1",*(("t1_ev","gap_ev") if triplets else ())):
                case[f"optimized_minus_xrd_{field}"] = case[f"optimized_{field}"]-case[f"xrd_{field}"]
            completed_pairs.append(case)
    if completed_pairs:
        pd.DataFrame(completed_pairs).to_csv(RUN/"pyscf_geometry_comparison.csv",index=False)
    smoke = pilots.get("water",{}).get("status")
    if completed_pairs:
        engine_status = "PYSCF_GEOMETRY_PILOT_EXECUTED"
    elif completed_scf:
        engine_status = "PYSCF_SCF_CONVERGED_TDDFT_PAIR_INCOMPLETE"
    elif smoke=="PASS":
        engine_status = "PYSCF_SMOKE_TEST_PASS_GEOMETRY_PENDING"
    elif smoke=="FAIL":
        engine_status = "PYSCF_EXECUTION_FAILED"
    else:
        engine_status = "ENGINE_FOUND_UNVERIFIED" if any(engines.values()) else "BLOCKED_NO_VERIFIED_EXECUTION_ENGINE"
    write_json(RUN/"independent_reference_calculation_manifest.json",{
        "status":engine_status,
        "paths_detected":engines,"pilot_n":len(pd.read_csv(artifacts[0])),
        "frozen_artifacts_sha256":{file.as_posix():sha256(file) for file in artifacts},
        "planned_first_pair":first_pair,"geometry_inputs":(PHASE2/"quantum_inputs").as_posix(),
        "method_order":["licensed engine smoke test","same TD-DFT method on original and optimized geometry",
                        "method comparison at matched geometry and explicit state mapping"],
        "pyscf_smoke_status":smoke,"pyscf_completed_geometry_jobs":complete,
        "pyscf_scf_converged_geometry_jobs":completed_scf,
        "pyscf_interrupted_geometry_jobs":[case for case,row in pilots.items() if row["status"].startswith("INTERRUPTED")],
        "pyscf_unstarted_geometry_jobs":[case for case in expected if case not in pilots],
        "pyscf_completed_pairs":sorted({x["id"] for x in completed_pairs}),
        "pyscf_full_singlet_triplet_pairs":sorted({x["id"] for x in completed_pairs if x["triplets_converged"]}),
        "pyscf_run_artifacts":{key:{"status":row["status"],"protocol":row.get("protocol","m062x"),
                                   "path":f"pyscf_pilot/{key}.json" if row["status"]!="RUNNING" else None,
                                   "elapsed_seconds":row.get("wall_seconds",row.get("observed_wall_seconds"))}
                              for key,row in pilots.items()},
        "pyscf_scope":"same-functional and basis geometry pilot; distinct from archived Gaussian and higher-fidelity references",
        "reference_level":"new independent high-fidelity candidate labels",
        "new_reference_calculations_executed":0,
    })


def main():
    membership = pd.read_csv(RUN/"candidate_membership_changes.csv").set_index("id")
    oof = pd.read_csv(RUN/"energy_model_oof.csv")
    previous = pd.read_csv(PHASE2/"development_property_predictions.csv")
    if set(oof.id)!=set(previous.id) or len(set(oof.id))!=1223:
        raise ValueError("Development cohorts differ")
    compare(membership,oof,previous)
    gates(membership)
    print("Budgeted candidate recovery and gates saved; prior f forecasts were held fixed.",flush=True)


if __name__=="__main__":
    main()
