"""Recount the two selection rules in original precision and retain exact IDs."""

from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
from itertools import product
from pathlib import Path

import pandas as pd

from .common import RAW, capture, run_option

A_GAP = Decimal("0.275")
B_SINGLET = Decimal("0.250")
BRIGHTNESS = (Decimal("0.250"), Decimal("0.350"))


def number(text):
    try:
        answer = Decimal(text.strip())
    except (AttributeError, InvalidOperation):
        return None
    return answer if answer.is_finite() else None


def subtract(left, right, factor=1):
    if left is not None and right is not None:
        return left-factor*right
    return None


def combine(left, right, operation):
    # Unknown records are tracked separately from definite failures.
    if operation == "and":
        if left is False or right is False:
            return False
        return None if left is None or right is None else True
    if left is True or right is True:
        return True
    return None if left is None or right is None else False


def parse(path, prefix):
    fields = ("E(S1)", "E(S2)", "E(T1)", "f(S1)", "f(S2)")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            s1, s2, t1, f1, f2 = (number(row.get(prefix + field)) for field in fields)
            st, ss, contrast = subtract(s1, t1), subtract(s2, s1), subtract(f2, f1, 5)
            yield row["ID"], line, st, ss, contrast


def summarize(source, basis, data, disagreement, boundaries):
    rows = []
    for limit in BRIGHTNESS:
        counts = Counter()
        for ccdc, line, st, ss, contrast in data:
            a = None if st is None else st < A_GAP
            b1 = None if ss is None else ss < B_SINGLET
            b2 = None if contrast is None else contrast > limit
            b = combine(b1, b2, "and")
            union = combine(a, b, "or")
            overlap = combine(a, b, "and")
            for label, value in (("a", a), ("b", b), ("intersection", overlap), ("union", union)):
                counts[f"{label}_{'unknown' if value is None else str(value).lower()}"] += 1
            counts["a_only"] += a is True and b is False
            counts["b_only"] += b is True and a is False
            for measure, val, threshold in (("a_gap", st, A_GAP), ("b_singlet", ss, B_SINGLET),
                                            ("b_brightness", contrast, limit)):
                if val is not None and abs(val-threshold) <= Decimal("0.0000001"):
                    boundaries.append({"source": source, "basis": basis, "id": ccdc, "row": line,
                                       "for_b_threshold": str(limit), "measure": measure,
                                       "value": str(val), "threshold": str(threshold),
                                       "exact_equality": val == threshold})
            if limit == BRIGHTNESS[0] and a is False and b1 is True and contrast is not None:
                if BRIGHTNESS[0] < contrast <= BRIGHTNESS[1]:
                    disagreement.append({"source": source, "basis": basis, "id": ccdc, "row": line,
                                         "s1_minus_t1_ev": str(st), "s2_minus_s1_ev": str(ss),
                                         "f2_minus_5f1": str(contrast)})
        fill = {f"{label}_{state}": counts[f"{label}_{state}"]
                for label, state in product(("a", "b", "intersection", "union"), ("true", "false", "unknown"))}
        rows.append({"source": source, "basis": basis, "n": len(data), "strict_brightness_cutoff": str(limit),
                     **fill, "a_only": counts["a_only"], "b_only": counts["b_only"]})
    return rows


def main():
    args = run_option(__doc__).parse_args()
    run, _ = capture(args.run)
    summary, differences, boundaries = [], [], []
    for source, path in RAW.items():
        if source == "psdi_v3":
            continue
        raw = list(parse(path, "TDDFT_" if source == "zenodo" else ""))
        cohorts = {"original_rows": raw}
        cohort = "paired_screening" if source == "zenodo" else "parent_screening"
        clean = set(pd.read_parquet(Path("data/processed")/f"{cohort}.parquet", columns=["id"])["id"])
        cohorts["clean_connectivity_representatives"] = [row for row in raw if row[0] in clean]
        if source == "zenodo":
            split = pd.read_csv("results/split_manifest.csv")
            for part, part_rows in split.groupby("partition"):
                part_ids = set(part_rows["id"])
                cohorts[part] = [row for row in raw if row[0] in part_ids]
        for basis, data in cohorts.items():
            summary.extend(summarize(source, basis, data, differences, boundaries))
    pd.DataFrame(summary).to_csv(run/"selection_threshold_recount.csv", index=False)
    pd.DataFrame(differences).to_csv(run/"selection_threshold_disagreement_ids.csv", index=False)
    pd.DataFrame(boundaries).to_csv(run/"selection_threshold_boundaries.csv", index=False)
    print(pd.DataFrame(summary)[["source", "basis", "strict_brightness_cutoff", "a_true", "b_true",
                                 "intersection_true", "union_true", "union_false", "union_unknown"]].to_string(index=False))


if __name__ == "__main__":
    main()
