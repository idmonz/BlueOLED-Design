"""Independently reconcile public CSVs and stress-test the implied root mapping."""

import argparse
from decimal import Decimal
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

from ..acquire import sha256, write_json
from ..phase2.common import RAW
from .acquire_logs import RUN

NEAR = "swap_only_near_degenerate"
SWAP = "swap_only_clear"
DIRECT = "direct_only"
AMBIGUOUS = "ambiguous_both"
UNMATCHED = "neither"
EXCLUDED = "excluded_low_f_or_nonfinite"


def load_published():
    zenodo = pd.read_csv(RAW["zenodo"]).set_index("ID")
    psdi = pd.read_csv(RAW["psdi_v3"]).set_index("ID")
    if not zenodo.index.is_unique or not psdi.index.is_unique or set(zenodo.index) != set(psdi.index) or len(zenodo) != 1581:
        raise ValueError("Published reference ID reconciliation failed")
    columns = [c for c in zenodo if c.startswith(("SA_CASSCF_", "NEVPT2_"))]
    if len(columns) != 12 or not np.allclose(zenodo[columns], psdi.reindex(zenodo.index)[columns], rtol=0, atol=1e-9):
        raise ValueError("Published SA-CASSCF/SC-NEVPT2 columns differ")
    if not zenodo["InChI"].equals(psdi.reindex(zenodo.index)["InChI"]):
        raise ValueError("Published structure reconciliation failed")
    return zenodo


def screen(s1, t1, strength):
    return s1.between(2.7-1e-12, 3.2+1e-12) & (s1-t1).between(0, .2+1e-12) & (strength >= .05)


def pair(data, prefix, kind):
    return data[[f"{prefix}_{kind}(S1)", f"{prefix}_{kind}(S2)"]].to_numpy(float)


def published_f_fields():
    columns = ["ID", *[f"{prefix}_f(S{rank})" for prefix in ("SA_CASSCF", "NEVPT2") for rank in (1, 2)]]
    data = pd.read_csv(RAW["zenodo"], dtype=str, usecols=columns, keep_default_na=False)
    return data[columns].set_index("ID")


def f_half_step(raw):
    if not raw or "e" not in raw.lower():
        return 5e-10
    return max(5e-10, float(Decimal(5).scaleb(Decimal(raw).as_tuple().exponent-1)))


def classify(eligible, same, swap, separation, gap):
    return np.select([~eligible, same & swap, same, swap & (separation > gap), swap],
                     [EXCLUDED, AMBIGUOUS, DIRECT, SWAP, NEAR], default=UNMATCHED)


def compute(data, lexical):
    sa, sc = pair(data, "SA_CASSCF", "E"), pair(data, "NEVPT2", "E")
    sa_f, sc_f = pair(data, "SA_CASSCF", "f"), pair(data, "NEVPT2", "f")
    strength_floor = np.column_stack([sa_f, sc_f]).min(axis=1)
    finite = np.isfinite(np.column_stack([sa, sc, sa_f, sc_f])).all(axis=1)
    implied = np.full_like(sa, np.nan)
    np.divide(sa * sc_f, sa_f, out=implied, where=sa_f != 0)
    direct = np.max(abs(implied - sc), axis=1)
    crossed = np.max(abs(implied - sc[:, ::-1]), axis=1)
    separation = np.abs(sc[:, 0] - sc[:, 1])
    counts = []
    for floor, tol, near in itertools.product((1e-7, 1e-6, 1e-5, 1e-4), (.002, .005, .01, .02, .05), (.01, .02, .05)):
        state = classify(finite & (strength_floor > floor), direct <= tol, crossed <= tol, separation, near)
        breakdown = pd.Series(state).value_counts()
        counts.append({"method": "fixed_error", "f_floor": floor, "tolerance_ev": tol, "separation_ev": near,
                       **{category: int(breakdown.get(category, 0)) for category in (DIRECT, SWAP, NEAR, AMBIGUOUS, UNMATCHED, EXCLUDED)}})
    # Interval overlap propagates the repository's printed 0.001 eV and 1e-9 f precision.
    # It is a check on the rounding model, not state tracking.
    half_e, half_f = .0005, 5e-10
    widths = lexical.loc[data.index].map(f_half_step).to_numpy(float)
    interval_status = {}
    for name, sa_width, sc_width in (
            ("rounding_interval_fixed_digits", np.full_like(sa, half_f), np.full_like(sc, half_f)),
            ("rounding_interval_reported_notation", widths[:, :2], widths[:, 2:])):
        with np.errstate(divide="ignore", invalid="ignore"):
            low = (sa-half_e) * np.maximum(sc_f-sc_width, 0.) / (sa_f+sa_width)
            high = (sa+half_e) * (sc_f+sc_width) / (sa_f-sa_width)
        valid_interval = finite & (sa_f > sa_width).all(axis=1) & (sc_f > sc_width).all(axis=1)
        same = ((low <= sc+half_e) & (high >= sc-half_e)).all(axis=1)
        crossed_target = sc[:, ::-1]
        swapped = ((low <= crossed_target+half_e) & (high >= crossed_target-half_e)).all(axis=1)
        interval_status[name] = classify(valid_interval, same, swapped, separation, .02)
        breakdown = pd.Series(interval_status[name]).value_counts()
        counts.append({"method": name, "f_floor": None, "tolerance_ev": None, "separation_ev": .02,
                       **{category: int(breakdown.get(category, 0)) for category in (DIRECT, SWAP, NEAR, AMBIGUOUS, UNMATCHED, EXCLUDED)}})
    status = classify(finite & (strength_floor > 1e-5), direct <= .01, crossed <= .01, separation, .02)
    published = screen(data["NEVPT2_E(S1)"], data["NEVPT2_E(T1)"], sc_f[:, 0])
    hypothesis = screen(data["NEVPT2_E(S1)"], data["NEVPT2_E(T1)"], np.where(status == SWAP, sc_f[:, 1], sc_f[:, 0]))
    result = pd.DataFrame({"id": data.index, "status": status,
                           "sa_s1_ev": sa[:, 0], "sa_s2_ev": sa[:, 1], "nevpt2_s1_ev": sc[:, 0], "nevpt2_s2_ev": sc[:, 1],
                           "sa_f1": sa_f[:, 0], "sa_f2": sa_f[:, 1], "nevpt2_f1": sc_f[:, 0], "nevpt2_f2": sc_f[:, 1],
                           "implied_nevpt2_root1_ev": implied[:, 0], "implied_nevpt2_root2_ev": implied[:, 1],
                           "published_label_pass": published.to_numpy(), "diagnostic_swap_only_pass": hypothesis.to_numpy(),
                           "max_direct_residual_ev": direct, "max_crossed_residual_ev": crossed, "minimum_f": strength_floor,
                           "singlet_separation_ev": separation,
                           "rounding_interval_status": interval_status["rounding_interval_fixed_digits"],
                           "rounding_interval_reported_status": interval_status["rounding_interval_reported_notation"]})
    return result, pd.DataFrame(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--independent-csv", type=Path, required=True)
    parser.add_argument("--independent-script", type=Path, required=True)
    args = parser.parse_args()
    RUN.mkdir(parents=True, exist_ok=True)
    source = load_published()
    result, sensitivity = compute(source, published_f_fields())
    audit = pd.read_csv(args.independent_csv).set_index("id")
    if not audit.index.is_unique or len(audit) != len(result) or set(audit.index) != set(result.id):
        raise ValueError("Independent audit and raw reference IDs differ")
    comparable = result.set_index("id").reindex(audit.index)
    mismatches = {}
    for column in audit:
        if pd.api.types.is_float_dtype(audit[column]):
            match = np.isclose(audit[column], comparable[column], rtol=1e-13, atol=1e-13, equal_nan=True)
        else:
            match = audit[column].eq(comparable[column]).to_numpy()
        mismatches[column] = int((~match).sum())
    result.to_csv(RUN / "state_alignment_diagnostic.csv", index=False)
    sensitivity.to_csv(RUN / "state_alignment_sensitivity.csv", index=False)
    write_json(RUN / "diagnostic_reconciliation.json", {
        "id_count": len(result), "matched_published_columns": 12,
        "independent_inputs_sha256": {p.name: sha256(p) for p in (args.independent_csv, args.independent_script)},
        "table_comparison_mismatches": mismatches, "counts": result.status.value_counts().to_dict(),
        "published_candidate_count": int(result.published_label_pass.sum()),
        "counterfactual_candidate_count": int(result.diagnostic_swap_only_pass.sum()),
    })
    print(result.status.value_counts().to_string(), flush=True)
    print("Independent column mismatches:", sum(mismatches.values()), flush=True)
    print("Reported-notation interval counts:", result.rounding_interval_reported_status.value_counts().to_dict(), flush=True)


if __name__ == "__main__":
    main()
