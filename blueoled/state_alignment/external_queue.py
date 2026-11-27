"""Enrol non-overlapping Liverpool structures for a prospective reference study."""

import json
from shutil import which

import numpy as np
import pandas as pd

from ..acquire import write_json
from ..audit import PROCESSED
from .acquire_logs import RUN, PREVIOUS
from .diagnostic import screen


def main():
    parents = pd.read_parquet(PROCESSED / "parent_screening.parquet")
    existing = pd.read_parquet(PROCESSED / "paired_clean.parquet", columns=["id", "connectivity", "scaffold"])
    pool = parents.loc[~parents["id"].isin(existing.id) & ~parents["connectivity"].isin(existing.connectivity)].copy()
    if not pool["connectivity"].is_unique or pool["connectivity"].isna().any():
        raise ValueError("Prospective cohort must consist of unique known connectivities")
    gap = pool.lf_s1-pool.lf_t1
    pool["lf_gap"] = gap
    pool["lf_threshold_pass"] = screen(pool.lf_s1, pool.lf_t1, pool.lf_f1)
    pool["lf_constraint_distance"] = (
        np.maximum.reduce([np.zeros(len(pool)), -gap, gap-.2])/.2
        + np.maximum.reduce([np.zeros(len(pool)), 2.7-pool.lf_s1, pool.lf_s1-3.2])/.5
        + np.maximum(.05-pool.lf_f1, 0)/.05
    )
    pool["novel_scaffold"] = pool["scaffold"].ne("") & ~pool["scaffold"].isin(existing.scaffold)
    ordered = pool.sort_values(["lf_constraint_distance", "id"], ignore_index=True)
    raw = ordered.head(5).assign(arm="tddft_best")
    novel = ordered.loc[ordered.novel_scaffold & ~ordered.id.isin(raw.id)].drop_duplicates("scaffold").head(5).assign(arm="novel_scaffold")
    random_pool = pool.loc[~pool.id.isin([*raw.id, *novel.id])].sort_values("id")
    random = random_pool.sample(n=5, random_state=42).assign(arm="random")
    registration = pd.concat([raw, novel, random], ignore_index=True)
    registration["prospective_reference_available"] = False
    registration["registration_scope"] = "out-of-paired-connectivity; prior low-fidelity values known"
    registration["candidate_status"] = "QUEUED"
    registration.to_csv(RUN / "external_reference_queue.csv", index=False,
        columns=["arm", "id", "connectivity", "scaffold", "raw_doi", "canonical_smiles",
                 "lf_s1", "lf_t1", "lf_gap", "lf_f1", "lf_threshold_pass", "lf_constraint_distance",
                 "novel_scaffold", "prospective_reference_available", "registration_scope", "candidate_status"])
    gate = json.loads((RUN/"reference_dataset_manifest.json").read_text(encoding="utf-8"))
    labels = pd.read_csv(RUN/"candidate_membership_changes.csv")
    assignment = pd.read_csv(PREVIOUS/"development_fold_manifest.csv")
    audited = assignment.merge(labels[labels.is_log_verified], on="id", validate="one_to_one")
    breakdown = {}
    for fold, available in assignment.groupby("fold"):
        sample = audited[audited.fold.eq(fold)]
        positives = sample[sample.verified_overlay_pass]
        breakdown[str(fold)] = {"development_fold_n": len(available), "verified_n": len(sample),
                                "verified_groups": sample.group.nunique(), "verified_positives": len(positives),
                                "positive_groups": positives.group.nunique()}
    write_json(RUN/"phase3_gate.json", {
        "training_status": "BLOCKED_BY_REFERENCE_READINESS",
        "reason": "Small purposive archive-verified cohort is unsuitable for ranking and oscillator/dipole model selection.",
        "development_n": len(assignment), "verified_development_n": len(audited),
        "verified_development_positives": int(audited.verified_overlay_pass.sum()),
        "verified_development_folds": breakdown,
        "phase3b_retrospective_fixed_rankings": "EXECUTED",
        "phase3b_new_model_objective_selection": "NOT_STARTED",
        "phase3c_independent_reference_calculations": "BLOCKED_NO_VERIFIED_ENGINE",
    })
    write_json(RUN/"external_reference_protocol.json", {
        "parent_source": "data/processed/parent_screening.parquet",
        "paired_exclusion_source": "data/processed/paired_clean.parquet",
        "parent_pool_n": len(parents), "excluded_by_prior_paired_id_or_connectivity": len(parents)-len(pool),
        "eligible_parent_pool_n": len(pool), "enrolled_without_hf_n": len(registration),
        "enrollment_order": ["tddft_best", "novel_scaffold", "random"],
        "initial_budget": {"tddft_best": 5, "novel_scaffold": 5, "random": 5,
                           "ai_best": 5, "predictive_uncertainty": 5, "blue_tadf_literature": 5},
        "fixed_policies": {
            "tddft_best": "lowest normalized distance from all three screening windows, tie by refcode",
            "novel_scaffold": "same ranking with disjoint registered IDs, unique unseen non-empty Bemis-Murcko",
            "random": "uniform within sorted remaining eligible pool, seed 42",
            "ai_best": "enrol only after alignment gate opens, pre-registered candidate ranking and no duplicate connectivity",
            "predictive_uncertainty": "enrol only after alignment gate opens, broad calibrated candidate scores and no duplicate connectivity",
            "blue_tadf_literature": "check DOI and exact structure, harmonize solid/solution and computed targets, exclude prior paired connectivity",
        },
        "later_retrieval_budgets": [10, 25, 50, 100],
        "engines_path": {name: which(name) for name in ("orca", "g16", "g09", "gaussian", "nwchem", "psi4")},
        "crossed_case_inputs": "phase2/20261127-p2-01/quantum_inputs",
        "calculation_status": "BLOCKED_NO_VERIFIED_ENGINE",
        "current_archive_verified_n": gate["versions"]["state_aligned_verified"],
    })
    print("Prospectively queued", len(registration), "unique connectivities from", len(pool), "eligible parents", flush=True)


if __name__ == "__main__":
    main()
