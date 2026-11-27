"""Run group-wise development-only Random Forest and residual learning."""

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import Descriptors, rdFingerprintGenerator
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold

from .acquire import write_json
from .audit import PROCESSED, RESULTS
from .experiment import fit, load_lock, with_gaps


def structure_features(smiles):
    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)
    descriptor_functions = (
        Descriptors.MolWt, Descriptors.MolLogP, Descriptors.TPSA, Descriptors.NumHDonors,
        Descriptors.NumHAcceptors, Descriptors.NumAromaticRings, Descriptors.FractionCSP3,
        Descriptors.NumRotatableBonds, Descriptors.NumHeteroatoms, Chem.Mol.GetNumHeavyAtoms,
    )
    result = []
    for value in smiles:
        mol = Chem.MolFromSmiles(value)
        bits = np.zeros(1024, dtype=np.uint8)
        DataStructs.ConvertToNumpyArray(generator.GetFingerprint(mol), bits)
        descriptors = [method(mol) for method in descriptor_functions]
        result.append(np.concatenate([descriptors, bits]))
    return np.asarray(result)


def cv_metric(name, predictions, labels):
    errors = predictions-labels
    return {"model": name, "n": len(errors), "mae_ev": float(np.abs(errors).mean()),
            "rmse_ev": float(np.sqrt(np.mean(errors**2))), "bias_ev": float(errors.mean())}


def run():
    lock = load_lock()
    split = pd.read_csv(RESULTS/"split_manifest.csv", keep_default_na=False)
    development = split.loc[split["partition"].eq("development"), ["id", "group"]]
    # The advanced models and their validation loop use development groups only.
    frame = pd.read_parquet(PROCESSED/"paired_gap.parquet", filters=[("id", "in", list(development["id"]))])
    frame = with_gaps(frame.merge(development, on="id", validate="one_to_one")).sort_values("id").reset_index(drop=True)
    structure = structure_features(frame["canonical_smiles"])
    lf = frame["lf_gap"].to_numpy()
    hf = frame["hf_gap"].to_numpy()
    informed = np.column_stack([structure, lf])
    seed = lock["settings"]["seed"]
    params = {"n_estimators": 200, "max_features": "sqrt", "min_samples_leaf": 3,
              "random_state": seed, "n_jobs": 3}
    cv = GroupKFold(n_splits=5, shuffle=True, random_state=seed)
    names = ["M0", "M1", "M2", "M3_RF_structure", "M4_RF_delta"]
    outputs = {name: np.full(len(frame), np.nan) for name in names}
    fold_id = np.full(len(frame), -1)
    for fold, (train, validation) in enumerate(cv.split(structure, groups=frame["group"]), 1):
        if set(frame["group"].iloc[train]) & set(frame["group"].iloc[validation]):
            raise ValueError("Group leakage in development CV")
        fold_id[validation] = fold
        for name, (a, b) in fit(frame.iloc[train]).items():
            outputs[name][validation] = a*lf[validation]+b
        rf = RandomForestRegressor(**params).fit(structure[train], hf[train])
        delta = RandomForestRegressor(**params).fit(informed[train], hf[train]-lf[train])
        outputs["M3_RF_structure"][validation] = rf.predict(structure[validation])
        outputs["M4_RF_delta"][validation] = lf[validation]+delta.predict(informed[validation])
    if (fold_id < 1).any() or any(np.isnan(arr).any() for arr in outputs.values()):
        raise ValueError("Incomplete out-of-fold predictions")
    evidence = frame[["id", "group", "lf_gap", "hf_gap"]].assign(fold=fold_id, **outputs)
    evidence.to_csv(RESULTS/"development_rf_predictions.csv", index=False)
    metrics = [cv_metric(name, values, hf) for name, values in outputs.items()]
    pd.DataFrame(metrics).to_csv(RESULTS/"development_rf_metrics.csv", index=False)
    write_json(RESULTS/"development_rf_settings.json", {
        "scope": "exploratory, 5-fold group CV on development only; locked holdout never used",
        "primary_split_sha256": lock["split_sha256"], "forest": params, "validation": "GroupKFold",
        "features": "10 RDKit descriptors plus Morgan radius 2, 1024 bits; M4 also uses original LF gap",
        "fold_samples": {str(fold): int(sum(fold_id == fold)) for fold in np.unique(fold_id)},
        "metrics": metrics,
    })
    print(pd.DataFrame(metrics).to_string(index=False), flush=True)


if __name__ == "__main__":
    run()
