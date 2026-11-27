"""Freeze scaffold groups, evaluate gap calibration, and screen source labels."""

import argparse
from collections import defaultdict
import json
from math import ceil
from pathlib import Path
import random

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import Descriptors, rdFingerprintGenerator

from .acquire import sha256, write_json
from .audit import PROCESSED, RESULTS


CONFIG = Path("config/analysis.json")
LOCK = RESULTS / "analysis_lock.json"


def groups(frame, config):
    """Combine connectivity groups, matching cyclic scaffolds and acyclic components."""
    parent = {key: key for key in frame["connectivity"]}

    def root(key):
        while key != parent[key]:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def connect(left, right):
        a, b = sorted([root(left), root(right)])
        parent[b] = a

    first_scaffold = {}
    acyclic = []
    generator = rdFingerprintGenerator.GetMorganGenerator(
        radius=config["acyclic_radius"], fpSize=config["acyclic_bits"])
    for row in frame.itertuples(index=False):
        if row.scaffold:
            connect(row.connectivity, first_scaffold.setdefault(row.scaffold, row.connectivity))
        else:
            mol = Chem.MolFromSmiles(row.canonical_smiles)
            acyclic.append((row.connectivity, generator.GetFingerprint(mol)))
    acyclic.sort(key=lambda pair: pair[0])
    for index, (key, fp) in enumerate(acyclic):
        similarities = DataStructs.BulkTanimotoSimilarity(fp, [p[1] for p in acyclic[:index]])
        for other, similarity in zip(acyclic[:index], similarities):
            if similarity >= config["acyclic_tanimoto"]:
                connect(key, other[0])
    return frame["connectivity"].map(root)


def verify_disjoint(split):
    for column in ("connectivity", "scaffold", "group"):
        dev = set(split.loc[split["partition"].eq("development"), column]) - {""}
        test = set(split.loc[split["partition"].eq("locked_test"), column]) - {""}
        if dev & test:
            raise ValueError(f"Leakage across partitions: {column}")
    if not split["connectivity"].is_unique or not split["id"].is_unique:
        raise ValueError("Repeated representatives in split")
    if set(split["partition"]) != {"development", "locked_test"}:
        raise ValueError("Empty split partition")


def freeze():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    paths = [PROCESSED / f"{name}.parquet" for name in ("paired_gap", "paired_screening")]
    parent = PROCESSED / "parent_screening.parquet"
    if parent.exists():
        paths.append(parent)
    hashes = {path.as_posix(): sha256(path) for path in [CONFIG, *paths]}
    manifest = json.loads(Path("data/data_manifest.json").read_text(encoding="utf-8"))
    lock_base = {
        "inputs_sha256": hashes,
        "raw_sources_sha256": {name: row["sha256"] for name, row in manifest.items() if row["status"] == "PASS"},
        "settings": config,
        "training": "M0 identity; M1 development mean residual; M2 OLS with intercept in development",
        "eligibility": "signed gaps; paired gap and fully joined screening analyzed separately",
        "claims": "within the preselected paired benchmark; SC-NEVPT2 computational reference",
    }
    if LOCK.exists():
        saved = load_lock()
        saved_base = {key: saved[key] for key in lock_base}
        if saved_base != lock_base:
            raise ValueError("Input or configuration changed after evaluation lock")
        print("Reused evaluation lock", saved["split_sha256"])
        return
    frame = pd.read_parquet(paths[0])
    split = frame[["id", "connectivity", "scaffold"]].copy()
    split["group"] = groups(frame, config)
    sortable = sorted(set(split["group"]))
    if len(sortable) < 2:
        raise ValueError("At least two disjoint structural groups are required")
    random.Random(config["seed"]).shuffle(sortable)
    count = min(ceil(len(sortable)*config["test_group_fraction"]), len(sortable)-1)
    test_groups = set(sortable[:count])
    split["partition"] = np.where(split["group"].isin(test_groups), "locked_test", "development")
    verify_disjoint(split)
    split_path = RESULTS / "split_manifest.csv"
    split.to_csv(split_path, index=False)
    locked = frame.merge(split[["id", "group", "partition"]], on="id", validate="one_to_one")
    locked.loc[locked["partition"].eq("locked_test")].to_parquet(PROCESSED / "locked_test.parquet", index=False)
    write_json(LOCK, dict(lock_base, split_sha256=sha256(split_path),
                         sample_counts={key: len(rows) for key, rows in split.groupby("partition")},
                         group_counts={key: int(rows["group"].nunique()) for key, rows in split.groupby("partition")}))
    print("Evaluation locked", sha256(split_path), split["partition"].value_counts().to_dict())


def load_lock():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    for name, expected in lock["inputs_sha256"].items():
        if sha256(Path(name)) != expected:
            raise ValueError(f"Frozen input changed: {name}")
    if sha256(RESULTS / "split_manifest.csv") != lock["split_sha256"]:
        raise ValueError("Frozen split manifest changed")
    return lock


def interval(value, lower, upper):
    # Avoid losing nominal boundaries such as 3.0 - 2.8 = 0.20000000000000018.
    minimum = lower if lower == 0 else lower-1e-12
    return value.ge(minimum) & value.le(upper+1e-12)


def with_gaps(frame):
    frame = frame.copy()
    for col in ("lf", "hf", "cas"):
        if f"{col}_s1" in frame:
            frame[f"{col}_gap"] = frame[f"{col}_s1"] - frame[f"{col}_t1"]
    return frame


def fit(development):
    x = development["lf_gap"].to_numpy()
    y = development["hf_gap"].to_numpy()
    if np.unique(x).size < 2:
        raise ValueError("OLS slope is undefined with constant development TD-DFT gaps")
    slope, intercept = np.linalg.lstsq(np.column_stack([x, np.ones(len(x))]), y, rcond=None)[0]
    return {"M0": (1., 0.), "M1": (1., float(np.mean(y-x))), "M2": (float(slope), float(intercept))}


def model_metrics(predictions, models, config):
    errors = np.column_stack([predictions[key] - predictions["hf_gap"] for key in models])
    cluster_ids = list(predictions["group"].unique())
    cluster_members = [np.flatnonzero(predictions["group"].eq(key)) for key in cluster_ids]
    sums = np.array([np.abs(errors[indices]).sum(axis=0) for indices in cluster_members])
    sizes = np.array([len(indices) for indices in cluster_members])
    deviations = None
    if len(sizes) >= 2 and config["bootstrap_draws"] > 0:
        rng = np.random.default_rng(config["seed"])
        draws = rng.integers(0, len(sizes), size=(config["bootstrap_draws"], len(sizes)))
        boot_mae = sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)[:, None]
        deviations = np.quantile(boot_mae[:, 0, None] - boot_mae, [0.025, 0.975], axis=0)
    mae = np.abs(errors).mean(axis=0)
    for idx, (name, (slope, intercept)) in enumerate(models.items()):
        yield {
            "model": name, "slope": slope, "intercept_ev": intercept, "locked_n": len(predictions),
            "locked_groups": len(cluster_ids), "mae_ev": float(mae[idx]),
            "rmse_ev": float(np.sqrt(np.mean(errors[:, idx]**2))),
            "bias_ev": float(np.mean(errors[:, idx])), "mae_gain_vs_m0_ev": float(mae[0]-mae[idx]),
            "gain_ci95_lower": None if deviations is None else float(deviations[0, idx]),
            "gain_ci95_upper": None if deviations is None else float(deviations[1, idx]),
        }


def classification(prediction, reference, model, scope):
    tp = int((prediction & reference).sum())
    fp = int((prediction & ~reference).sum())
    fn = int((~prediction & reference).sum())
    tn = int((~prediction & ~reference).sum())
    return {
        "model": model, "analysis": scope, "n": len(reference), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "reference_positives": tp+fn, "predicted_positives": tp+fp,
        "precision": tp/(tp+fp) if tp+fp else None,
        "recall": tp/(tp+fn) if tp+fn else None,
    }


def brightness_mask(frame, method, config):
    return interval(frame[f"{method}_s1"], *config["s1_ev"]) & frame[f"{method}_f1"].ge(config["min_f1"])


def recovery(predictions, models, config):
    outcomes = []
    hf_gap = interval(predictions["hf_gap"], *config["gap_ev"])
    mixed = predictions.dropna(subset=["lf_f1", "hf_f1"])
    hf_multi = (interval(mixed["hf_gap"], *config["gap_ev"]) & brightness_mask(mixed, "hf", config))
    lf_brightness = brightness_mask(mixed, "lf", config)
    for name in models:
        outcomes.append(classification(interval(predictions[name], *config["gap_ev"]), hf_gap, name, "gap_only"))
        pred_multi = interval(mixed[name], *config["gap_ev"]) & lf_brightness
        outcomes.append(classification(pred_multi, hf_multi, name, "hybrid_lf_s1_f1"))
    return outcomes


def descriptive_screen(config):
    source = with_gaps(pd.read_parquet(PROCESSED / "paired_screening.parquet"))
    for method in ("lf", "hf"):
        source[f"{method}_gap_pass"] = interval(source[f"{method}_gap"], *config["gap_ev"])
        source[f"{method}_all_pass"] = source[f"{method}_gap_pass"] & brightness_mask(source, method, config)
        source[f"{method}_negative_gap_invest_flag"] = source[f"{method}_gap"].lt(0)
    source["classification"] = np.select(
        [source["lf_all_pass"] & source["hf_all_pass"], source["lf_all_pass"], source["hf_all_pass"]],
        ["both", "TDDFT_only", "SC_NEVPT2_only"], default="neither")
    source["chemical_lf_minus_hf_gap_ev"] = source["lf_gap"] - source["hf_gap"]
    columns = ["id", "connectivity", "canonical_smiles", "scaffold", "lf_s1", "lf_t1", "lf_f1",
               "hf_s1", "hf_t1", "hf_f1", "lf_gap", "hf_gap", "lf_gap_pass", "hf_gap_pass",
               "lf_all_pass", "hf_all_pass", "lf_negative_gap_invest_flag", "hf_negative_gap_invest_flag",
               "classification", "chemical_lf_minus_hf_gap_ev"]
    source[columns].to_csv(RESULTS / "candidate_screening.csv", index=False)
    source.loc[source["classification"].ne("neither"), columns].to_csv(
        RESULTS / "paired_candidate_shortlist.csv", index=False)
    gap_data = with_gaps(pd.read_parquet(PROCESSED / "paired_gap.parquet"))
    gap_data.loc[gap_data["lf_gap"].lt(0) | gap_data["hf_gap"].lt(0),
                 ["id", "connectivity", "canonical_smiles", "lf_gap", "hf_gap"]].to_csv(
                     RESULTS / "invest_exploratory.csv", index=False)
    comparisons = source[["id", "classification", "scaffold"]].copy()
    descriptors = []
    for smiles in source["canonical_smiles"]:
        mol = Chem.MolFromSmiles(smiles)
        descriptors.append({
            "heavy_atoms": mol.GetNumHeavyAtoms(),
            "hetero_atoms": Descriptors.NumHeteroatoms(mol),
            "aromatic_rings": Descriptors.NumAromaticRings(mol),
            "rotatable_bonds": Descriptors.NumRotatableBonds(mol),
        })
    structure = pd.concat([comparisons, pd.DataFrame(descriptors)], axis=1)
    summary = structure.groupby("classification").agg(
        molecules=("id", "size"), scaffolds=("scaffold", "nunique"),
        median_heavy_atoms=("heavy_atoms", "median"), median_hetero_atoms=("hetero_atoms", "median"),
        median_aromatic_rings=("aromatic_rings", "median"), median_rotatable_bonds=("rotatable_bonds", "median"))
    summary.to_csv(RESULTS / "candidate_structure_summary.csv")
    signals = ["lf_s1", "lf_t1", "lf_gap", "lf_f1", "hf_s1", "hf_t1", "hf_gap", "hf_f1", "chemical_lf_minus_hf_gap_ev"]
    source[signals].describe(percentiles=[.05, .25, .5, .75, .95]).T.to_csv(RESULTS / "paired_distribution.csv")
    parent_results = None
    parent_path = PROCESSED / "parent_screening.parquet"
    if parent_path.exists():
        parent = with_gaps(pd.read_parquet(parent_path))
        parent["lf_all_pass"] = (interval(parent["lf_gap"], *config["gap_ev"])
                                 & brightness_mask(parent, "lf", config))
        parent_cols = ["id", "connectivity", "canonical_smiles", "lf_s1", "lf_t1", "lf_f1",
                       "lf_gap", "known_hf_connectivity", "lf_all_pass"]
        parent.loc[parent["lf_all_pass"], parent_cols].to_csv(RESULTS / "parent_tddft_candidates.csv", index=False)
        profiles = []
        for label, population in (("liverpool_eligible", parent), ("zenodo_jointly_eligible", source)):
            stats = population[["lf_s1", "lf_t1", "lf_f1", "lf_gap"]].describe(
                percentiles=[.05, .25, .5, .75, .95]).T.reset_index(names="property")
            stats["population"] = label
            profiles.append(stats)
        pd.concat(profiles, ignore_index=True).to_csv(RESULTS / "parent_vs_paired_distribution.csv", index=False)
        parent_results = {
            "n": len(parent), "passes": int(parent["lf_all_pass"].sum()),
            "passes_without_audited_hf_overlap": int((parent["lf_all_pass"] & ~parent["known_hf_connectivity"]).sum()),
        }
    return {
        "paired_screening_n": len(source), "paired_gap_n": len(gap_data),
        "candidate_classes": {str(key): int(value) for key, value in source["classification"].value_counts().items()},
        "gap_only": {m: int(source[f"{m}_gap_pass"].sum()) for m in ("lf", "hf")},
        "three_properties": {m: int(source[f"{m}_all_pass"].sum()) for m in ("lf", "hf")},
        "negative_gap_n": {m: int(gap_data[f"{m}_gap"].lt(0).sum()) for m in ("lf", "hf")},
        "parent": parent_results,
    }


def run():
    lock = load_lock()
    config = lock["settings"]
    split = pd.read_csv(RESULTS / "split_manifest.csv", dtype=str, keep_default_na=False)
    verify_disjoint(split)
    frame = with_gaps(pd.read_parquet(PROCESSED / "paired_gap.parquet"))
    joined = frame.merge(split[["id", "group", "partition"]], on="id", validate="one_to_one")
    if len(joined) != len(frame) or len(joined) != len(split):
        raise ValueError("Locked split does not cover the whole paired gap cohort")
    development = joined.loc[joined["partition"].eq("development")]
    models = fit(development)
    test = joined.loc[joined["partition"].eq("locked_test")].copy()
    for label, (slope, intercept) in models.items():
        test[label] = test["lf_gap"]*slope + intercept
    keys = ["id", "connectivity", "scaffold", "group", "lf_gap", "hf_gap", "lf_s1", "hf_s1", "lf_f1", "hf_f1"]
    test[keys + list(models)].to_csv(RESULTS / "locked_predictions.csv", index=False)
    metrics = list(model_metrics(test, models, config))
    classification_results = recovery(test, models, config)
    pd.DataFrame(metrics).to_csv(RESULTS / "model_metrics.csv", index=False)
    pd.DataFrame(classification_results).to_csv(RESULTS / "candidate_recovery.csv", index=False)
    # Descriptive full-cohort screening happens after the one predeclared held-out evaluation.
    screened = descriptive_screen(config)
    write_json(RESULTS / "experiment_summary.json", {
        "split_sha256": lock["split_sha256"], "development_n": len(development), "locked_test_n": len(test),
        "model_metrics": metrics, "candidate_recovery": classification_results, "descriptive_screen": screened,
    })
    print("completed", len(development), len(test), "MAE", {row["model"]: row["mae_ev"] for row in metrics})
    print("screen", screened)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "run"])
    action = parser.parse_args().action
    if action == "freeze":
        freeze()
    else:
        run()


if __name__ == "__main__":
    main()
