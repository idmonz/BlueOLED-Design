"""Additional energy-only models on the frozen Phase 2 development folds."""

from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import json

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor

from ..acquire import sha256, write_json
from ..phase2.models import read_development, features, groups_cv
from ..state_alignment.acquire_logs import PREVIOUS
from .acquisition import RUN

BASELINES = ("mean_residual","ols","rf","extra_trees","catboost")
FORMATS = ("independent_st","joint_cg")
SEED = 42


def encode(st, representation):
    if representation=="independent_st":
        return st.copy()
    s,t = st.T
    return np.column_stack(((s+t)/2,s-t))


def decode(cg, representation):
    if representation=="independent_st":
        return cg.copy()
    c,g = cg.T
    result = np.column_stack((c+g/2,c-g/2))
    np.testing.assert_allclose(result[:,0]-result[:,1],g,rtol=0,atol=5e-14)
    return result


def expanded(st):
    s,t = st.T
    return np.column_stack((s,t,s-t,(s+t)/2))


def paired_mae_differences(predictions):
    """Descriptive group bootstrap of fixed out-of-fold error differences."""
    metrics = []
    for prop in ("s1","t1","gap"):
        errors = predictions.assign(error=(predictions[f"pred_{prop}"]-predictions[f"ref_{prop}"]).abs())
        wide = errors.pivot(index=["id","group"],columns="model",values="error")
        groups = wide.groupby(level="group",sort=True)
        sizes = groups.size().to_numpy()
        delta = groups.sum()
        draws = np.random.default_rng(SEED).integers(0,len(sizes),size=(1000,len(sizes)))
        for baseline in ("raw_td_dft","ols_joint_cg"):
            difference = (delta["nested_energy_choice"]-delta[baseline]).to_numpy()
            values = difference[draws].sum(axis=1)/sizes[draws].sum(axis=1)
            low,high = np.quantile(values,[.025,.975])
            metrics.append({"property":prop,"baseline":baseline,"n":len(wide),"groups":len(sizes),
                            "delta_mae":difference.sum()/sizes.sum(),"lo_95":low,"hi_95":high,
                            "scope":"paired bootstrap of frozen development OOF predictions"})
    pd.DataFrame(metrics).to_csv(RUN/"energy_model_paired_uncertainty.csv",index=False)


def fit_predict(name, representation, tr, va, X, lf, hf, seed):
    low, high = encode(lf,representation), encode(hf,representation)
    current, truth = low[tr], high[tr]
    if name=="mean_residual":
        pred = low[va] + (truth-current).mean(axis=0)
    elif name=="ols":
        train_x = np.column_stack((np.ones(len(tr)),current))
        model,*_ = np.linalg.lstsq(train_x,truth,rcond=None)
        pred = np.column_stack((np.ones(len(va)),low[va]))@model
    else:
        residual = truth-current
        joint = representation=="joint_cg"
        target_list = [residual] if joint else [residual[:,0],residual[:,1]]
        forecasts = []
        for target in target_list:
            if name=="catboost":
                model = CatBoostRegressor(iterations=130,depth=5,learning_rate=.055,
                    loss_function="MultiRMSE" if joint else "RMSE",verbose=False,thread_count=1,
                    random_seed=seed,allow_writing_files=False)
            else:
                kind = RandomForestRegressor if name=="rf" else ExtraTreesRegressor
                model = kind(n_estimators=48,max_depth=13,min_samples_leaf=3,max_features=.8,
                             random_state=seed,n_jobs=1)
            model.fit(X[tr],target)
            forecasts.append(model.predict(X[va]))
        pred = low[va]+(forecasts[0] if joint else np.column_stack(forecasts))
    return decode(pred,representation)


def fold(index, table, X, lf, hf):
    validation = np.flatnonzero(table.fold.eq(index))
    train = np.flatnonzero(~table.fold.eq(index))
    group = table.group.to_numpy()
    if set(group[validation])&set(group[train]):
        raise ValueError("Outer scaffold leakage")
    arrays = {"raw_td_dft": lf[validation]}
    loss, internal = [], {}
    splits = list(groups_cv(group[train],3,SEED+index))
    for representation in FORMATS:
        for name in BASELINES:
            key = f"{name}_{representation}"
            predictions = np.zeros((len(train),2))
            for local_train,local_val in splits:
                outer_tr,outer_va = train[local_train],train[local_val]
                if set(group[outer_tr])&set(group[outer_va]):
                    raise ValueError("Inner scaffold leakage")
                predictions[local_val] = fit_predict(name,representation,outer_tr,outer_va,X,lf,hf,SEED+index)
            errors = abs(expanded(predictions)[:,:3]-expanded(hf[train])[:,:3])
            objective = float(errors.mean())
            loss.append({"fold":index,"model":key,"inner_mean_mae_s1_t1_gap":objective})
            internal[key] = predictions
            arrays[key] = fit_predict(name,representation,train,validation,X,lf,hf,SEED+index)
    winner = min(loss,key=lambda row:row["inner_mean_mae_s1_t1_gap"])["model"]
    arrays["nested_energy_choice"] = arrays[winner]
    # This empirical joint-energy gate uses paired inner-held residuals. It conditions
    # on whatever fixed f-screen the caller uses; it does not estimate joint f uncertainty.
    residuals = hf[train]-internal[winner]
    proxy_draws = arrays[winner][:,None,:]+residuals[None,:,:]
    proxy_s = proxy_draws[:,:,0]
    proxy_gap = proxy_s-proxy_draws[:,:,1]
    hit_energy = ((proxy_s>=2.7)&(proxy_s<=3.2)&(proxy_gap>=0)&(proxy_gap<=.20)).mean(axis=1)
    rows = []
    for name, outputs in arrays.items():
        pred = expanded(outputs)
        ref = expanded(hf[validation])
        for j,n in enumerate(validation):
            rows.append({"id":table.id.iloc[n],"group":group[n],"fold":index,"model":name,
                         **{f"pred_{p}":float(pred[j,k]) for k,p in enumerate(("s1","t1","gap","center"))},
                         **{f"ref_{p}":float(ref[j,k]) for k,p in enumerate(("s1","t1","gap","center"))},
                         "energy_gate_frequency":hit_energy[j] if name=="nested_energy_choice" else None})
    for row in loss:
        row["selected"] = row["model"]==winner
    print("Energy fold",index,"winner",winner,"n",len(validation),flush=True)
    return rows,loss


def main():
    source = json.loads((RUN/"reference_version_manifest.json").read_text(encoding="utf-8"))
    if source["phase25_reproduced"]!=19:
        raise ValueError("Archive energy extraction prerequisite failed")
    confidence = pd.read_csv(RUN/"reference_label_confidence.csv")
    if (confidence.property.str.startswith("E")&confidence.v0_status.eq("INVALID")).any():
        raise ValueError("Investigate archived energy inconsistencies before modelling")
    base, original_length = read_development()
    old_path = PREVIOUS/"development_fold_manifest.csv"
    frozen = pd.read_csv(old_path)[["id","group","fold"]]
    table = base.merge(frozen,on=["id","group"],validate="one_to_one").sort_values("id",ignore_index=True)
    if len(table)!=1223 or len(table)!=original_length or set(frozen.id)!=set(table.id):
        raise ValueError("Original development support differs")
    lf = table[["lf_s1","lf_t1"]].to_numpy(float)
    hf = table[["hf_s1","hf_t1"]].to_numpy(float)
    X = features(table,lf)[0]["descriptor_lf"]
    with ThreadPoolExecutor(3) as pool:
        runs = list(pool.map(lambda i:fold(int(i),table,X,lf,hf),sorted(table.fold.unique())))
    predictions = pd.DataFrame([row for result,_ in runs for row in result]).sort_values(["model","id"])
    settings = pd.DataFrame([row for _,result in runs for row in result])
    predictions.to_csv(RUN/"energy_model_oof.csv",index=False)
    settings.to_csv(RUN/"energy_model_inner_selection.csv",index=False)
    metrics = []
    for name,frame in predictions.groupby("model"):
        for evaluation,sub in [("all_oof",frame),*[(str(i),g) for i,g in frame.groupby("fold")]]:
            for prop in ("s1","t1","gap","center"):
                error = sub[f"pred_{prop}"]-sub[f"ref_{prop}"]
                metrics.append({"model":name,"fold":evaluation,"property":prop,"n":len(error),
                                "mae":error.abs().mean(),"rmse":np.sqrt((error**2).mean()),"bias":error.mean()})
    pd.DataFrame(metrics).to_csv(RUN/"energy_model_metrics.csv",index=False)
    paired_mae_differences(predictions)
    write_json(RUN/"energy_model_settings.json",{
        "n":len(table),"holdout_used":False,"source":"published SC-NEVPT2 energy, archive extraction checked on acquired subset",
        "outer_folds_sha256":sha256(old_path),"inner_group_folds":3,"seed":SEED,
        "features":"RDKit descriptors and two TD-DFT energies; no f features",
        "objective":"average of S1, T1 and signed gap absolute errors on inner group predictions",
        "versions":{name:version(name) for name in ("catboost","scikit-learn","numpy","pandas","rdkit")},
        "energy_uncertainty":"empirical paired residual frequency; no external or joint-f calibration",
    })


if __name__=="__main__":
    main()
