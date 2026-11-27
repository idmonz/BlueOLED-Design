"""Score immutable Phase 2 predictions on common published and verified labels."""

from itertools import combinations
import numpy as np
import pandas as pd
from rdkit import Chem

from ..phase2.candidates import family
from .acquire_logs import RUN, PREVIOUS
from .diagnostic import SWAP, NEAR, load_published, screen

PROPERTIES = ("gap", "s1", "f1")
BUDGETS = (10, 25, 50, 100)


def gate(table):
    gap, s1, strength = (table[key] for key in PROPERTIES)
    return pd.DataFrame({"gap": gap.between(0, .2+1e-12), "s1": s1.between(2.7-1e-12, 3.2+1e-12),
                         "f1": strength.ge(.05)}, index=table.index)


def confusion(call, truth):
    tp, fp, fn = (int(mask.sum()) for mask in (call & truth, call & ~truth, ~call & truth))
    return {"n": len(truth), "positive_n": int(truth.sum()), "selected_n": int(call.sum()),
            "tp": tp, "fp": fp, "fn": fn, "precision": tp/(tp+fp) if tp+fp else None,
            "recall": tp/(tp+fn) if tp+fn else None}


def evaluate_cohorts(data, membership, folds):
    combined = data.join(membership[["verified_overlay_f1", "indirect_status", "is_log_verified"]])
    labels = {
        "published": combined["NEVPT2_f(S1)"],
        "verified_overlay": combined.verified_overlay_f1,
    }
    valid = combined.is_log_verified
    masks = {
        "all": pd.Series(True, index=combined.index),
        "verified_common": valid,
        "unverified_cross_signal_excluded": valid | ~combined.indirect_status.isin((SWAP, NEAR)),
    }
    development = pd.read_csv("results/split_manifest.csv").set_index("id")
    chemistry = combined["SMILES"].map(lambda text: family(Chem.MolFromSmiles(text)))
    summaries, oracle, bias, models = [], [], [], []
    for cohort, mask in masks.items():
        eligible = combined.loc[mask]
        for partition, ids in [("all", eligible.index), *[(name, eligible.index.intersection(part.index))
                                         for name, part in development.groupby("partition")]]:
            low = eligible.loc[ids]
            if low.empty:
                continue
            lf = gate(pd.DataFrame({"gap": low["TDDFT_E(S1)"]-low["TDDFT_E(T1)"],
                                    "s1": low["TDDFT_E(S1)"], "f1": low["TDDFT_f(S1)"]}, index=ids))
            for label, f1 in labels.items():
                hf = gate(pd.DataFrame({"gap": low["NEVPT2_E(S1)"]-low["NEVPT2_E(T1)"],
                                        "s1": low["NEVPT2_E(S1)"], "f1": f1.loc[ids]}, index=ids))
                truth = hf.all(axis=1)
                summaries.append({"cohort": cohort, "partition": partition, "source_labels": label, "n": len(ids),
                                  "positive_n": int(truth.sum()), "only_hf": int((truth & ~lf.all(axis=1)).sum()),
                                  **{f"lf_{prop}_fail_among_hf": int((truth & ~lf[prop]).sum()) for prop in PROPERTIES}})
                for k in range(4):
                    for props in combinations(PROPERTIES, k):
                        call = pd.concat([hf[p] if p in props else lf[p] for p in PROPERTIES], axis=1).all(axis=1)
                        oracle.append({"cohort": cohort, "partition": partition, "source_labels": label,
                                       "reference_replacement": "+".join(props) or "none",
                                       **confusion(call, truth)})
                if partition != "development":
                    continue
                selected = folds[folds["id"].isin(ids)]
                for model, predictions in selected.groupby("model"):
                    estimates = predictions.set_index("id")
                    ref = estimates[["ref_s1", "ref_t1", "ref_gap"]].rename(columns=lambda name: name[4:])
                    ref["f1"] = f1.loc[ref.index]
                    for gap_column in ("pred_gap", "pred_derived_gap"):
                        pred = estimates[["pred_s1", "pred_t1", "pred_f1", gap_column]].set_axis(["s1", "t1", "f1", "gap"], axis=1)
                        error = pred-ref
                        models.append({"cohort": cohort, "source_labels": label, "model": model, "gap_prediction": gap_column,
                                       **confusion(gate(pred).all(axis=1), gate(ref).all(axis=1)),
                                       **{f"{prop}_mae": error[prop].abs().mean() for prop in error},
                                       **{f"{prop}_rmse": np.sqrt((error[prop]**2).mean()) for prop in error}})

            mult = development.loc[ids, "group"].nunique()
            for name, count in chemistry.loc[ids].value_counts().items():
                bias.append({"cohort": cohort, "partition": partition, "cohort_n": len(ids), "structure_groups": mult,
                             "chemical_family": name, "family_n": count, "family_share": count/len(ids),
                             "median_public_f1": labels["published"].loc[ids].median()})
    results = {"phase2_candidate_sensitivity": summaries, "phase2_reference_replacement": oracle,
               "phase2_cohort_composition": bias, "phase2_fixed_prediction_sensitivity": models}
    for name, rows in results.items():
        pd.DataFrame(rows).to_csv(RUN / f"{name}.csv", index=False)


def prioritize(frame, score, diversify=False):
    order = frame.assign(score=score).sort_values(["score", "id"], kind="stable")
    if diversify:
        unique = ~order["group"].duplicated()
        order = pd.concat([order[unique], order[~unique]])
    return order


def distance(frame, gap):
    s1, f1 = frame.pred_s1, frame.pred_f1
    return (np.maximum.reduce([np.zeros(len(frame)), -gap, gap-.2])/.2
            + np.maximum.reduce([np.zeros(len(frame)), 2.7-s1, s1-3.2])/.5
            + np.maximum(.05-f1, 0)/.05)


def rank_summary(order, ref, budget):
    selected = order.iloc[:min(budget, len(order))]
    truth = ref.reindex(order["id"])
    n = len(selected)
    ref_n = int(truth.sum())
    tp = int(truth.iloc[:n].sum())
    result = {"n": len(order), "reference_positives": ref_n, "selected_n": n, "tp": tp,
              "fp": n-tp, "fn": ref_n-tp, "precision_at_k": tp/n if n else None,
              "recall_at_k": tp/ref_n if ref_n else None,
              "enrichment_factor": (tp/n)/(ref_n/len(order)) if n and ref_n else None,
              "selected_groups": selected["group"].nunique(), "relative_reference_cost": n}
    return result


def rank_existing(data, membership, folds):
    rows = []
    score_scales = []
    composition = folds[folds.model.eq("raw_td_dft")][["id", "group", "fold"]]
    intervals = pd.read_csv(PREVIOUS / "uncertainty_intervals.csv").merge(composition, on=["id", "group", "fold"], validate="one_to_one")
    # Fraction of the three marginal interval widths in each target window, discounted by
    # Morgan proximity. This is an interval-overlap score, not a joint probability.
    margin = np.ones(len(intervals))
    for target, lower, upper, scale in (("gap", 0, .2, .2), ("s1", 2.7, 3.2, .5), ("f1", .05, np.inf, .05)):
        lo, hi = intervals[f"lo_{target}"], intervals[f"hi_{target}"]
        overlap = np.maximum(np.minimum(hi, upper)-np.maximum(lo, lower), 0)
        width = np.maximum(hi-lo, 1e-12)
        distance_to_window = np.maximum(np.maximum(lo-upper, lower-hi), 0)
        margin *= overlap/width + .001/(1+distance_to_window/scale)
    intervals["fixed_interval_score"] = -(margin * intervals["max_train_tanimoto"].clip(lower=.01))
    jobs = {"raw_tddft_distance": "raw_td_dft", "phase2_ols_distance": "ols",
            "phase2_nested_rf_distance": "nested_mae_selection",
            "phase2_nested_rf_scaffold_diversity": "nested_mae_selection"}
    published = data["NEVPT2_f(S1)"]
    ref = {"published": screen(data["NEVPT2_E(S1)"], data["NEVPT2_E(T1)"], published),
           "verified_overlay": screen(data["NEVPT2_E(S1)"], data["NEVPT2_E(T1)"], membership.verified_overlay_f1)}
    for fold in ("pooled", *sorted(composition.fold.unique())):
        subset = folds if fold == "pooled" else folds[folds.fold.eq(fold)]
        ordering = {}
        for name, model in jobs.items():
            frame = subset[subset.model.eq(model)]
            gap = frame.pred_gap if name == "phase2_ols_distance" else frame.pred_derived_gap
            ordering[name] = [prioritize(frame, distance(frame, gap), name.endswith("diversity"))]
        pool = intervals if fold == "pooled" else intervals[intervals.fold.eq(fold)]
        ordering["phase2_interval_overlap_with_similarity"] = [prioritize(pool, pool.fixed_interval_score)]
        ordering["random"] = [pool.sample(frac=1, random_state=42+replicate) for replicate in range(100)]
        for name, ranked in ordering.items():
            if name != "random":
                first = ranked[0]
                score_scales.append({"external_fold": fold, "strategy": name, "n": len(first),
                    "score_q10": first.score.quantile(.10), "score_median": first.score.median(),
                    "score_q90": first.score.quantile(.90),
                    "published_positives": int(ref["published"].reindex(first.id).sum())})
        for label, truth in ref.items():
            for name, rankings in ordering.items():
                for budget in BUDGETS:
                    observed = pd.DataFrame([rank_summary(order, truth, budget) for order in rankings])
                    stats = observed.mean(numeric_only=True).to_dict()
                    rows.append({"external_fold": fold, "source_labels": label, "strategy": name, "budget": budget,
                                 "replicates": len(rankings), **stats})
    pd.DataFrame(rows).to_csv(RUN / "candidate_budget_fixed_rankings.csv", index=False)
    pd.DataFrame(score_scales).to_csv(RUN / "candidate_rank_score_scales.csv", index=False)


def main():
    data = load_published()
    membership = pd.read_csv(RUN / "candidate_membership_changes.csv").set_index("id")
    folds = pd.read_csv(PREVIOUS / "development_property_predictions.csv")
    original = pd.read_csv("results/split_manifest.csv")
    if set(folds["id"]) != set(original.loc[original.partition.eq("development"), "id"]):
        raise ValueError("Expected only original development forecasts")
    evaluate_cohorts(data, membership, folds)
    rank_existing(data, membership, folds)
    print("Fixed predictions rescored on common IDs. No training or selection on the historical holdout.", flush=True)


if __name__ == "__main__":
    main()
