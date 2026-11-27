"""Recount the published TADF criteria in the verified Zenodo snapshot."""

from pathlib import Path

import pandas as pd

from .experiment import with_gaps


def main():
    paired = with_gaps(pd.read_parquet("data/processed/paired_clean.parquet"))
    original = {0.03: {"lf": 12, "cas": 49, "hf": 106}, 0.05: {"lf": 3, "cas": 34, "hf": 83}}
    rows = []
    for threshold, targets in original.items():
        for method, published in targets.items():
            condition = paired[f"{method}_gap"].gt(0) & paired[f"{method}_gap"].lt(.25)
            condition &= paired[f"{method}_f1"].gt(threshold)
            calculated = int(condition.sum())
            rows.append({"method": method, "n": len(paired), "strict_f1_lower_bound": threshold,
                         "gap_ev_exclusive_bounds": "0 to 0.25", "reported_section_3_4_1": published,
                         "recount_zenodo_v1": calculated, "difference": calculated-published,
                         "article_doi": "10.1039/d6ta04292a"})
    frame = pd.DataFrame(rows)
    frame.to_csv(Path("results")/"publication_screening_recount.csv", index=False)
    print(frame.to_string(index=False))


if __name__ == "__main__":
    main()
