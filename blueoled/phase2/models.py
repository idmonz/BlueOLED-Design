"""Development-only multi-property experiments with nested grouped selection."""

from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from math import ceil

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import Descriptors, rdFingerprintGenerator
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.model_selection import GroupKFold, GroupShuffleSplit

from ..acquire import sha256, write_json
from ..audit import PROCESSED
from .common import capture, run_option

TARGETS = ("s1", "t1", "f1", "gap")
DESCRIPTORS = (Descriptors.MolWt, Descriptors.MolLogP, Descriptors.TPSA, Descriptors.NumHDonors,
               Descriptors.NumHAcceptors, Descriptors.NumAromaticRings, Descriptors.FractionCSP3,
               Descriptors.NumRotatableBonds, Descriptors.NumHeteroatoms, Chem.Mol.GetNumHeavyAtoms)
CONFIG = {
    "seed": 42, "outer_folds": 5, "inner_folds": 3, "trees": 48, "min_samples_leaf": 3,
    "max_depth": 16, "fp_radius": 2, "fp_bits": 1024, "candidate_s1_ev": [2.7, 3.2],
    "candidate_gap_ev": [0., .2], "candidate_f1_lower": .05, "budgets": [10,25,50],
    "ood_similarity": [.4,.6], "bootstrap_draws": 1000, "conformal_coverage": .90,
}
# Structure-only fits predict the target. Resolved LF inputs use residual learning.
FORESTS = {
    "rf_descriptor": ("rf", "descriptor", False),
    "rf_morgan": ("rf", "morgan", False),
    "rf_combined": ("rf", "combined", False),
    "rf_delta_lf": ("rf", "lf", True),
    "rf_delta_descriptor_lf": ("rf", "descriptor_lf", True),
    "rf_delta_morgan_lf": ("rf", "morgan_lf", True),
    "rf_delta_combined_lf": ("rf", "combined_lf", True),
    "extra_delta_combined_lf": ("extra", "combined_lf", True),
}
BASELINES = ("raw_td_dft", "mean_residual", "ols")
SELECTION = ("ols", "rf_delta_combined_lf", "extra_delta_combined_lf")
METHODS = BASELINES + tuple(FORESTS) + ("nested_mae_selection",)


def read_development():
    split = pd.read_csv("results/split_manifest.csv", dtype=str, keep_default_na=False)
    subset = split.loc[split["partition"].eq("development"), ["id", "group"]]
    ids = list(subset["id"])
    gap = pd.read_parquet(PROCESSED/"paired_gap.parquet", filters=[("id", "in", ids)])
    rows = gap.merge(subset, on="id", validate="one_to_one").sort_values("id", ignore_index=True)
    if set(rows["id"]) != set(ids) or len(rows) != len(subset):
        raise ValueError("Development cohort changed or lost records")
    for tier in ("lf", "hf"):
        rows[f"{tier}_gap"] = rows[f"{tier}_s1"] - rows[f"{tier}_t1"]
    # M0–M2 and all multi-property alternatives share the same complete cohort.
    eligible = [f"{tier}_{target}" for tier, target in product(("lf", "hf"), TARGETS)]
    filtered = rows.dropna(subset=eligible).reset_index(drop=True)
    return filtered, len(rows)


def features(rows, lf):
    bits, simple, fps = [], [], []
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=CONFIG["fp_radius"],fpSize=CONFIG["fp_bits"])
    for string in rows["canonical_smiles"]:
        mol = Chem.MolFromSmiles(string)
        fp = gen.GetFingerprint(mol)
        vec = np.zeros(CONFIG["fp_bits"],dtype=np.uint8)
        DataStructs.ConvertToNumpyArray(fp, vec)
        fps.append(fp)
        bits.append(vec)
        simple.append([func(mol) for func in DESCRIPTORS])
    desc = np.asarray(simple)
    bits = np.asarray(bits)
    combined = np.column_stack([desc,bits])
    return {"descriptor":desc, "morgan":bits, "combined":combined, "lf":lf,
            "descriptor_lf":np.column_stack([desc,lf]), "morgan_lf":np.column_stack([bits,lf]),
            "combined_lf":np.column_stack([desc,bits,lf])}, fps


def groups_cv(group, n, seed):
    return GroupKFold(n_splits=n,shuffle=True,random_state=seed).split(group,groups=group)


def fit_predict(name, target, train, val, x, lf, hf, seed):
    current, truth = lf[train,target], hf[train,target]
    if name == "raw_td_dft":
        pred = lf[val,target]
    elif name == "mean_residual":
        pred = lf[val,target] + (truth-current).mean()
    elif name == "ols":
        coef, *_ = np.linalg.lstsq(np.column_stack([current,np.ones(len(train))]),truth,rcond=None)
        pred = lf[val,target]*coef[0]+coef[1]
    else:
        family, source, residual = FORESTS[name]
        model_type = RandomForestRegressor if family == "rf" else ExtraTreesRegressor
        model = model_type(n_estimators=CONFIG["trees"], max_depth=CONFIG["max_depth"],
                           min_samples_leaf=CONFIG["min_samples_leaf"], max_features="sqrt",
                           random_state=seed,n_jobs=1)
        # Log-ratio residual for nonnegative oscillator strength avoids a ceiling
        # and limits sensitivity to the upper tail. The linear baselines use f directly.
        if target == 2 and residual:
            y = np.log1p(truth/.05)-np.log1p(current/.05)
        else:
            y = truth-current if residual else truth
        model.fit(x[source][train],y)
        pred = model.predict(x[source][val])
        if target == 2 and residual:
            pred = .05*np.expm1(np.log1p(lf[val,target]/.05)+pred)
        elif residual:
            pred += lf[val,target]
    return np.maximum(pred,0.) if target == 2 else pred


def fold(task, group, lf, hf, x, fps):
    index, (train, val) = task
    seed = CONFIG["seed"] + index
    if set(group[train]) & set(group[val]):
        raise ValueError("Outer group leakage")
    predicted = {name:np.zeros((len(val),len(TARGETS))) for name in METHODS}
    chosen = []
    inner = list(groups_cv(group[train],CONFIG["inner_folds"],seed))
    for i,target in enumerate(TARGETS):
        for name in METHODS[:-1]:
            predicted[name][:,i] = fit_predict(name,i,train,val,x,lf,hf,seed)
        losses = {}
        for name in SELECTION:
            error = []
            for subset, validation in inner:
                keep, compare = train[subset],train[validation]
                if set(group[keep]) & set(group[compare]):
                    raise ValueError("Inner group leakage")
                outcome = fit_predict(name,i,keep,compare,x,lf,hf,seed)
                error.extend(abs(outcome-hf[compare,i]))
            losses[name] = float(np.mean(error))
        winner = min(SELECTION,key=lambda name:losses[name])
        predicted["nested_mae_selection"][:,i] = predicted[winner][:,i]
        chosen.extend({"fold":index,"property":target,"setting":name,
                       "inner_mae":value,"chosen":name==winner} for name,value in losses.items())

    # This fixed model uses a fresh group-calibration subset of outer training.
    proper_local, cal_local = next(GroupShuffleSplit(
        n_splits=1,test_size=.2,random_state=seed).split(train,groups=group[train]))
    proper, cal = train[proper_local],train[cal_local]
    if set(group[proper]) & set(group[cal]):
        raise ValueError("Calibration group leakage")
    uncalibrated = np.column_stack([fit_predict("extra_delta_combined_lf",i,proper,cal,x,lf,hf,seed)
                                  for i in range(len(TARGETS))])
    final = np.column_stack([fit_predict("extra_delta_combined_lf",i,proper,val,x,lf,hf,seed)
                            for i in range(len(TARGETS))])
    grouped_scores = pd.DataFrame(np.abs(uncalibrated-hf[cal])).groupby(group[cal]).max().to_numpy()
    quantile_position = ceil(CONFIG["conformal_coverage"]*(len(grouped_scores)+1))
    if quantile_position > len(grouped_scores):
        raise ValueError("Insufficient calibration groups")
    widths = np.sort(grouped_scores,axis=0)[quantile_position-1]
    lower = final-widths
    lower[:,2] = np.maximum(0,lower[:,2])
    fp_ref = [fps[i] for i in train]
    maximum_similarity = [max(DataStructs.BulkTanimotoSimilarity(fps[i],fp_ref)) for i in val]
    return val, predicted, chosen, (lower,final+widths), maximum_similarity, len(grouped_scores)


def score_binary(pred, ref):
    tp = int((pred&ref).sum())
    fp = int((pred&~ref).sum())
    fn = int((~pred&ref).sum())
    return {"n":len(ref),"tp":tp,"fp":fp,"fn":fn,"reference_positives":tp+fn,
            "predicted_positives":tp+fp,"precision":tp/(tp+fp) if tp+fp else None,
            "recall":tp/(tp+fn) if tp+fn else None}


def acceptable(matrix, gap_index):
    s1, f1 = matrix[:,0],matrix[:,2]
    gap = matrix[:,gap_index] if gap_index is not None else matrix[:,0]-matrix[:,1]
    return (s1>=2.7-1.e-12)&(s1<=3.2+1.e-12)&(f1>=.05)&(gap>=0)&(gap<=.2+1.e-12)


def pareto(s1, gap, f1):
    """Minimum nonnegative gap and maximum f1 inside a fixed S1 window."""
    mask = np.zeros(len(f1),dtype=bool)
    ids = np.flatnonzero((s1>=2.7-1.e-12)&(s1<=3.2+1.e-12)&(gap>=0))
    for i in ids:
        dominated = (gap[ids]<=gap[i]) & (f1[ids]>=f1[i]) & ((gap[ids]<gap[i]) | (f1[ids]>f1[i]))
        if not dominated.any():
            mask[i] = True
    return mask


def score_candidates(rows, predictions, hf):
    ref = acceptable(hf,3)
    ref_pareto = pareto(hf[:,0],hf[:,3],hf[:,2])
    summaries, ranked, pareto_rows, by_fold = [],[],[],[]
    groups = pd.factorize(rows["group"])[0]
    rng = np.random.default_rng(CONFIG["seed"])
    draws = rng.integers(0,groups.max()+1,size=(CONFIG["bootstrap_draws"],groups.max()+1))
    positive = np.bincount(groups,weights=ref)
    for name,array in predictions.items():
        for gap_mode, gap_index in (("direct",3),("derived_s1_minus_t1",None)):
            estimate = array[:,3] if gap_index is not None else array[:,0]-array[:,1]
            calls = acceptable(array,gap_index)
            scores = score_binary(calls,ref)
            estimates = {"model":name,"gap_mode":gap_mode,**scores}
            recovered = np.bincount(groups,weights=calls&ref)
            proposed = np.bincount(groups,weights=calls)
            out = []
            for arr in (positive,proposed):
                denom = arr[draws].sum(axis=1)
                num = recovered[draws].sum(axis=1)
                valid = denom>0
                out.append(np.quantile(num[valid]/denom[valid],[.025,.975]).tolist() if valid.any() else [None,None])
            estimates.update(recall_lwr=out[0][0],recall_upr=out[0][1],precision_lwr=out[1][0],precision_upr=out[1][1])
            summaries.append(estimates)
            for fold_id in rows["fold"].unique():
                sel = rows["fold"].eq(fold_id).to_numpy()
                by_fold.append({"model":name,"gap_mode":gap_mode,"fold":int(fold_id),**score_binary(calls[sel],ref[sel])})
            penalty = (np.maximum.reduce([np.zeros(len(estimate)),-estimate,estimate-.20])/.20
                       + np.maximum.reduce([np.zeros(len(estimate)),2.70-array[:,0],array[:,0]-3.20])/.50
                       + np.maximum(.05-array[:,2],0)/.05)
            order = np.lexsort((rows["id"].to_numpy(),-array[:,2],penalty))
            ranked.extend({"model":name,"gap_mode":gap_mode,"id":rows["id"].iloc[j],"rank":i+1,
                           "penalty":penalty[j],"reference_positive":ref[j],"predicted_positive":calls[j]}
                          for i,j in enumerate(order))
            front = pareto(array[:,0],estimate,array[:,2])
            shared = int((front&ref_pareto).sum())
            pareto_rows.append({"model":name,"gap_mode":gap_mode,"predicted_front_n":int(front.sum()),
                                "reference_front_n":int(ref_pareto.sum()),"overlap":shared,
                                "reference_front_recall":shared/int(ref_pareto.sum()) if ref_pareto.any() else None})
            for budget in CONFIG["budgets"]:
                top = order[:budget]
                count = int(ref[top].sum())
                estimates.update({f"precision_at_{budget}":count/len(top),
                                  f"recall_at_{budget}":count/int(ref.sum()) if ref.any() else None,
                                  f"tp_at_{budget}":count})
    return summaries,ranked,pareto_rows,by_fold


def main():
    args = run_option(__doc__).parse_args()
    run, snapshot = capture(args.run)
    rows, before = read_development()
    group = rows["group"].to_numpy()
    lf,hf = (rows[[f"{tier}_{target}" for target in TARGETS]].to_numpy() for tier in ("lf","hf"))
    x,fps = features(rows,lf)
    tasks = list(enumerate(groups_cv(group,CONFIG["outer_folds"],CONFIG["seed"]),1))
    folds = np.zeros(len(rows),dtype=int)
    matrices = {name:np.full_like(hf,np.nan) for name in METHODS}
    choices = []
    conformal_lo,conformal_hi = np.full_like(hf,np.nan),np.full_like(hf,np.nan)
    sim = np.zeros(len(rows))
    calibration_groups = {}
    write_json(run/"model_phase2_settings.json", {"config":CONFIG,"models":FORESTS,"nested_candidates":SELECTION,
                "primary_split_sha256":snapshot["phase1_split_sha256"],"before_complete_cases":before,
                "development_n":len(rows),"development_groups":len(set(group)),
                "scope":"Phase 1 development partition only; outer GroupKFold and inner grouped MAE selection",
                "residual_f1":"log1p(f1/0.05) for nonlinear residuals; no upper clipping",
                "features":"Ten RDKit descriptors, 1024-bit Morgan, or LF S1/T1/f1/signed gap.",
                "uncertainty":"Fixed ExtraTrees residual model, independent group calibration, one max error per group per property."})
    with ThreadPoolExecutor(3) as pool:
        for i,result in enumerate(pool.map(lambda task:fold(task,group,lf,hf,x,fps),tasks),1):
            val,pred,selected,(lo,hi),maximum,counts = result
            folds[val] = i
            for name,values in pred.items():
                matrices[name][val] = values
            conformal_lo[val],conformal_hi[val] = lo,hi
            sim[val] = maximum
            choices.extend(selected)
            calibration_groups[i] = counts
            print(f"Outer fold {i}: {len(val)} validation molecules, {counts} calibration groups",flush=True)
    if not folds.all() or any(not np.isfinite(v).all() for v in matrices.values()):
        raise ValueError("Missing outer-fold predictions")
    rows["fold"],rows["max_train_tanimoto"] = folds,sim
    ood = np.select([sim<.4,sim<.6],["<0.4","0.4 to <0.6"],default=">=0.6")
    rows[["id","connectivity","scaffold","group","fold","max_train_tanimoto"]].to_csv(run/"development_fold_manifest.csv",index=False)
    pd.DataFrame(choices).to_csv(run/"nested_model_selection.csv",index=False)
    output, scores, quality, groups_stats, applicability, f1_metrics = [],[],[],[],[],[]
    for name,array in matrices.items():
        frame = rows[["id","group","fold","max_train_tanimoto"]].assign(model=name)
        derived = array[:,0]-array[:,1]
        consistency = np.abs(derived-array[:,3])
        quality.append({"model":name,"n":len(rows),"mean_abs_inconsistency_ev":consistency.mean(),
                        "p95_abs_inconsistency_ev":np.quantile(consistency,.95),
                        "sign_disagreements":int(((derived<0)!=(array[:,3]<0)).sum())})
        for i,target in enumerate(TARGETS+("derived_gap",)):
            pred = array[:,i] if i<len(TARGETS) else derived
            ref = hf[:,min(i,3)]
            error = pred-ref
            scores.append({"model":name,"property":target,"n":len(rows),"mae":abs(error).mean(),
                           "rmse":np.sqrt((error**2).mean()),"bias":error.mean()})
            frame[f"pred_{target}"],frame[f"ref_{target}"] = pred,ref
            for label in np.unique(ood):
                sel = ood==label
                applicability.append({"model":name,"property":target,"similarity_band":label,
                                      "n":int(sel.sum()),"mae":abs(error[sel]).mean()})
            grouped = pd.DataFrame({"group":group,"absolute":abs(error),"signed":error}).groupby("group")
            summary = grouped.agg(n=("signed","size"),mae=("absolute","mean"),bias=("signed","mean")).reset_index()
            summary["model"],summary["property"] = name,target
            groups_stats.append(summary)
        for band, mask in (("all",np.ones(len(rows),bool)),("reference 0.025–0.075",np.abs(hf[:,2]-.05)<=.025)):
            f1_metrics.append({"model":name,"scope":band,**score_binary(array[mask,2]>=.05,hf[mask,2]>=.05)})
        output.append(frame)
    pd.concat(output).to_csv(run/"development_property_predictions.csv",index=False)
    pd.DataFrame(scores).to_csv(run/"property_metrics.csv",index=False)
    pd.DataFrame(quality).to_csv(run/"physical_consistency.csv",index=False)
    pd.concat(groups_stats).to_csv(run/"scaffold_property_metrics.csv",index=False)
    pd.DataFrame(applicability).to_csv(run/"applicability_metrics.csv",index=False)
    pd.DataFrame(f1_metrics).to_csv(run/"f1_threshold_metrics.csv",index=False)
    candidate,ranked,pareto_rows,by_fold = score_candidates(rows,matrices,hf)
    for filename,value in [("model_candidate_recovery",candidate),("candidate_rankings",ranked),("pareto_metrics",pareto_rows),
                           ("candidate_recovery_by_fold",by_fold)]:
        pd.DataFrame(value).to_csv(run/f"{filename}.csv",index=False)
    coverage = []
    intervals = rows[["id","group","fold","max_train_tanimoto"]].copy()
    for i,target in enumerate(TARGETS):
        covered = (hf[:,i]>=conformal_lo[:,i])&(hf[:,i]<=conformal_hi[:,i])
        intervals[f"lo_{target}"],intervals[f"hi_{target}"],intervals[f"ref_{target}"] = conformal_lo[:,i],conformal_hi[:,i],hf[:,i]
        for label in ["all",*np.unique(ood)]:
            sel = np.ones(len(rows),bool) if label=="all" else ood==label
            grouped = pd.Series(covered[sel]).groupby(group[sel])
            coverage.append({"property":target,"similarity_band":label,"n":int(sel.sum()),
                             "molecule_coverage":covered[sel].mean(),"group_simultaneous_coverage":grouped.all().mean(),
                             "groups":grouped.ngroups,"mean_interval_width":(conformal_hi[sel,i]-conformal_lo[sel,i]).mean()})
    intervals.to_csv(run/"uncertainty_intervals.csv",index=False)
    pd.DataFrame(coverage).to_csv(run/"uncertainty_coverage.csv",index=False)
    write_json(run/"model_phase2_execution.json",{
        "settings_sha256":sha256(run/"model_phase2_settings.json"),
        "outer_folds":{i:int((folds==i).sum()) for i in range(1,len(tasks)+1)},
        "group_calibration_counts":calibration_groups,"test_scope":"No 358 evaluation IDs, outcomes or model selection inputs",
        "outer_fold_sha256":sha256(run/"development_fold_manifest.csv"),"models":list(matrices)})
    print(pd.DataFrame(scores).pivot(index="model",columns="property",values="mae").to_string(),flush=True)


if __name__ == "__main__":
    main()
