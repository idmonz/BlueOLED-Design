"""Audit chemical structure, measured grain, and joins before modeling."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.Scaffolds import MurckoScaffold

from .acquire import sha256, write_json


PROCESSED = Path("data/processed")
RESULTS = Path("results")
PROPS = {"s1": "E(S1)", "s2": "E(S2)", "t1": "E(T1)", "t2": "E(T2)",
         "f1": "f(S1)", "f2": "f(S2)"}
METHODS = {"zenodo": {"lf": "TDDFT_", "cas": "SA_CASSCF_", "hf": "NEVPT2_"},
           "liverpool": {"lf": ""},
           "psdi_v3": {"cas": "SA_CASSCF_", "hf": "NEVPT2_"}}
GAP_COLUMNS = ["lf_s1", "lf_t1", "hf_s1", "hf_t1"]
SCREEN_COLUMNS = GAP_COLUMNS + ["lf_f1", "hf_f1"]
PARENT_COLUMNS = ["lf_s1", "lf_t1", "lf_f1"]


@lru_cache(maxsize=60000)
def normalize(smiles):
    if not smiles:
        return ("", "", "", "missing_structure")
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return ("", "", "", "invalid_smiles")
    if len(Chem.GetMolFrags(mol)) != 1:
        return ("", "", "", "multiple_fragments")
    try:
        canonical = Chem.MolToSmiles(mol, isomericSmiles=True)
        key = Chem.MolToInchiKey(mol)
        scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
    except (Chem.rdchem.MolSanitizeException, RuntimeError):
        return ("", "", "", "structure_tool_failure")
    if not key:
        return (canonical, "", "", "no_inchi_connectivity")
    # A scaffold is a group key. Ignore stereo in the scaffold, preserve it in the molecule.
    return (canonical, key.partition("-")[0], scaffold, "")


def load_source(name, entry):
    path = Path(entry["file"])
    if sha256(path) != entry["sha256"]:
        raise ValueError(f"{name}: original hash changed")
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    if len(raw) != entry["rows"] or list(raw.columns) != entry["columns"]:
        raise ValueError(f"{name}: table shape differs from manifest")
    frame = pd.DataFrame({
        "source": name, "raw_row": np.arange(2, len(raw)+2),
        "id": raw["ID"].str.strip().str.upper(), "raw_smiles": raw["SMILES"],
        "raw_doi": raw["doi"],
    })
    normalized = [normalize(smiles.strip()) for smiles in raw["SMILES"]]
    frame[["canonical_smiles", "connectivity", "scaffold", "structure_issue"]] = pd.DataFrame(normalized)
    frame["id_issue"] = np.where(frame["id"].eq(""), "missing_ccdc_id",
                                 np.where(frame["id"].duplicated(keep=False), "duplicate_ccdc_id", ""))
    if "InChI" in raw:
        known_keys = raw["InChI"].map(
            lambda value: Chem.InchiToInchiKey(value).partition("-")[0] if value else "")
        conflict = known_keys.ne("") & frame["connectivity"].ne("") & known_keys.ne(frame["connectivity"])
        frame.loc[conflict, "structure_issue"] = "smiles_inchi_connectivity_conflict"
    counts = Counter()
    for method, prefix in METHODS[name].items():
        for label, suffix in PROPS.items():
            column = f"{method}_{label}"
            original = raw[prefix + suffix].str.strip()
            values = pd.to_numeric(original, errors="coerce")
            valid = np.isfinite(values) & values.ge(0)
            frame[column] = values.where(valid)
            counts[f"{column}_invalid_or_missing"] = int((~valid).sum())
            counts[f"{column}_blank"] = int(original.eq("").sum())
            if label.startswith("f"):
                counts[f"{column}_greater_than_one"] = int(values.gt(1).sum())
        counts[f"{method}_s2_below_s1"] = int(frame[f"{method}_s2"].lt(frame[f"{method}_s1"]).sum())
        counts[f"{method}_t2_below_t1"] = int(frame[f"{method}_t2"].lt(frame[f"{method}_t1"]).sum())
    eligible = usable(frame)
    info = {
        "source": name, "rows": len(raw), "columns": len(raw.columns),
        "missing_by_original_column": {col: int(raw[col].str.strip().eq("").sum()) for col in raw},
        "exact_duplicate_rows": int(raw.duplicated().sum()),
        "missing_doi": int(raw["doi"].str.strip().eq("").sum()),
        "repeated_ccdc_rows": int(frame["id"].duplicated(keep=False).sum()),
        "structure_issues": dict(Counter(frame.loc[frame["structure_issue"].ne(""), "structure_issue"])),
        "valid_rows": len(eligible),
        "valid_unique_connectivities": int(eligible["connectivity"].nunique()),
        "extra_valid_rows_per_molecule": len(eligible) - int(eligible["connectivity"].nunique()),
        "eligible_acyclic_unique_connectivities": int(eligible.loc[eligible["scaffold"].eq(""), "connectivity"].nunique()),
        "distinct_nonempty_scaffolds": int(eligible.loc[eligible["scaffold"].ne(""), "scaffold"].nunique()),
        "numeric_checks": dict(counts),
    }
    return frame, info


def usable(frame):
    return frame.loc[frame["structure_issue"].eq("") & frame["id_issue"].eq("")]


def cohort(frame, required):
    eligible = usable(frame).dropna(subset=required).sort_values(["connectivity", "id", "raw_row"])
    # Keep every structure in the audit table. The lexicographically first eligible
    # CCDC identifier gives a common representative without inspecting property values.
    return eligible.drop_duplicates("connectivity").reset_index(drop=True)


def normalize_doi(value):
    return str(value).strip().lower().removeprefix("https://doi.org/").removeprefix("http://doi.org/")


def compare(left, right, name, columns, tolerance):
    l_index = {key: rows for key, rows in left.groupby("id", sort=False)}
    r_index = {key: rows for key, rows in right.groupby("id", sort=False)}
    raw_overlap = set(l_index).intersection(r_index) - {""}
    left_only = set(l_index).difference(r_index) - {""}
    right_only = set(r_index).difference(l_index) - {""}
    rows = []
    differences = Counter()
    maximum = dict.fromkeys(columns, 0.0)
    for ccdc in sorted(raw_overlap):
        one, two = l_index[ccdc], r_index[ccdc]
        item = {"comparison": name, "id": ccdc,
                "left_records": len(one), "right_records": len(two)}
        if len(one) != 1 or len(two) != 1:
            rows.append(dict(item, status="ambiguous_cardinality"))
            continue
        origin, dest = one.iloc[0], two.iloc[0]
        if origin["structure_issue"] or dest["structure_issue"]:
            rows.append(dict(item, status="unresolved_structure"))
            continue
        if origin["connectivity"] != dest["connectivity"]:
            rows.append(dict(item, status="connectivity_mismatch"))
            continue
        item["status"] = "matched"
        item["canonical_smiles_equal"] = bool(origin["canonical_smiles"] == dest["canonical_smiles"])
        item["doi_equal_after_normalization"] = normalize_doi(origin["raw_doi"]) == normalize_doi(dest["raw_doi"])
        for col in columns:
            delta = abs(float(origin[col]) - float(dest[col]))
            item[f"abs_delta_{col}"] = delta
            if not np.isfinite(delta):
                differences[f"{col}_missing_either"] += 1
            elif delta > tolerance:
                differences[f"{col}_different"] += 1
                maximum[col] = max(maximum[col], delta)
        rows.append(item)
    summary = {
        "id_overlap": len(raw_overlap), "left_only_ids": len(left_only), "right_only_ids": len(right_only),
        "connectivity_overlap": len(set(usable(left)["connectivity"]) & set(usable(right)["connectivity"])),
        "outcomes": dict(Counter(row["status"] for row in rows)),
        "normalized_doi_mismatches_on_matches": sum(row.get("doi_equal_after_normalization") is False for row in rows),
        "canonical_smiles_mismatches_on_matches": sum(row.get("canonical_smiles_equal") is False for row in rows),
        "absolute_difference_tolerance": tolerance, "column_comparisons": list(columns),
        "numeric_disagreements": dict(differences), "max_abs_difference_above_tolerance": maximum,
    }
    if name != "zenodo_liverpool" and name != "psdi_liverpool":
        rows.extend({"comparison": name, "id": ccdc, "status": status}
                    for status, ids in [("left_only", left_only), ("right_only", right_only)]
                    for ccdc in sorted(ids))
    else:
        # Parent-only IDs are expected and can be recovered from the original IDs.
        rows.extend({"comparison": name, "id": ccdc, "status": "left_only"} for ccdc in sorted(left_only))
    return rows, summary


def main():
    RDLogger.DisableLog("rdApp.warning")
    RDLogger.DisableLog("rdApp.error")
    RESULTS.mkdir(exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(Path("data/data_manifest.json").read_text(encoding="utf-8"))
    frames, profiles, joins, join_profiles = {}, {}, [], {}
    for name, entry in manifest.items():
        if entry["status"] != "PASS":
            continue
        frame, info = load_source(name, entry)
        frames[name], profiles[name] = frame, info
        frame.to_parquet(PROCESSED / f"{name}_rows.parquet", index=False)
        print(name, info["rows"], info["valid_rows"], info["valid_unique_connectivities"], flush=True)

    cases = [
        ("zenodo", "psdi_v3", [f"{m}_{k}" for m in ("cas", "hf") for k in PROPS], 1.e-9),
        ("zenodo", "liverpool", [f"lf_{k}" for k in PROPS], 1.e-7),
        ("psdi_v3", "liverpool", [], 1.e-7),
    ]
    for one, two, cols, tolerance in cases:
        if one in frames and two in frames:
            pair = "zenodo_psdi" if two == "psdi_v3" else ("psdi_liverpool" if one == "psdi_v3" else "zenodo_liverpool")
            rows, info = compare(frames[one], frames[two], pair, cols, tolerance)
            joins.extend(rows)
            join_profiles[pair] = info
    ambiguous = [frame.loc[frame["structure_issue"].ne("") | frame["id_issue"].ne(""),
                           ["source", "raw_row", "id", "raw_smiles", "structure_issue", "id_issue"]]
                 for frame in frames.values()]
    if ambiguous:
        flagged = pd.concat(ambiguous, ignore_index=True)
        flagged.to_csv(RESULTS / "ambiguous_records.csv", index=False)
    if joins:
        pairs = pd.DataFrame(joins)
        pairs.to_csv(RESULTS / "cross_source_audit.csv", index=False)
        pairs.loc[pairs["status"].isin(["ambiguous_cardinality", "unresolved_structure", "connectivity_mismatch"])] \
            .to_csv(RESULTS / "ambiguous_joins.csv", index=False)
    if profiles:
        pd.json_normalize(list(profiles.values()), sep=".").to_csv(RESULTS / "data_audit.csv", index=False)

    counts = {}
    if "zenodo" in frames:
        data = frames["zenodo"]
        data.to_parquet(PROCESSED / "paired_clean.parquet", index=False)
        for name, required in (("paired_gap", GAP_COLUMNS), ("paired_screening", SCREEN_COLUMNS)):
            sample = cohort(data, required)
            sample.to_parquet(PROCESSED / f"{name}.parquet", index=False)
            counts[name] = {"raw_rows": len(data), "eligible_rows": len(usable(data).dropna(subset=required)),
                            "unique_representatives": len(sample)}
    if "liverpool" in frames:
        data = frames["liverpool"]
        sample = cohort(data, PARENT_COLUMNS)
        hf_connectivity = set()
        for source_name in ("zenodo", "psdi_v3"):
            if source_name in frames:
                hf_connectivity.update(usable(frames[source_name])["connectivity"])
        sample["known_hf_connectivity"] = sample["connectivity"].isin(hf_connectivity)
        sample.to_parquet(PROCESSED / "parent_screening.parquet", index=False)
        counts["parent_screening"] = {"raw_rows": len(data),
                                     "eligible_rows": len(usable(data).dropna(subset=PARENT_COLUMNS)),
                                     "unique_representatives": len(sample),
                                     "high_fidelity_connectivity_overlap": int(sample["known_hf_connectivity"].sum())}

    output = {
        "sources": profiles, "joins": join_profiles, "cohorts": counts,
        "full_cross_audit": len(join_profiles) == 3,
        "representative_rule": "lexicographically smallest eligible CCDC ID per InChIKey connectivity",
        "structure_rule": "RDKit sanitize, one fragment, canonical isomeric SMILES; supplied InChI connectivity cross-check",
        "model_reference": "Zenodo v1 paired snapshot; PSDI high-fidelity values compared by CCDC ID and connectivity",
    }
    write_json(RESULTS / "data_audit.json", output)
    print("cohorts", counts, flush=True)
    print("joins", {pair: info["outcomes"] for pair, info in join_profiles.items()}, flush=True)
    return 0 if profiles else 1


if __name__ == "__main__":
    raise SystemExit(main())
