"""Independent checks for the locally acquired sources and reported outputs."""

import csv
from decimal import Decimal
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import fmean
import unittest

from blueoled.acquire import sha256
from blueoled.audit import normalize
from blueoled.experiment import interval, load_lock
import pandas as pd


def rows(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class ResearchChecks(unittest.TestCase):
    def test_raw_snapshot_and_paired_reference(self):
        manifest = json.loads(Path("data/data_manifest.json").read_text(encoding="utf-8"))
        for entry in manifest.values():
            self.assertEqual(entry["sha256"], sha256(Path(entry["file"])))
        raw = {row["ID"]: row for row in rows(manifest["zenodo"]["file"])}
        ref = {row["ID"]: row for row in rows(manifest["psdi_v3"]["file"])}
        self.assertEqual(set(raw), set(ref))
        columns = [col for col in next(iter(ref.values())) if col.startswith(("SA_CASSCF_", "NEVPT2_"))]
        self.assertEqual(len(columns), 12)
        tolerance = Decimal("1e-9")
        self.assertTrue(all(abs(Decimal(raw[key][col]) - Decimal(ref[key][col])) <= tolerance
                            for key in raw for col in columns))

    def test_structure_grain(self):
        self.assertEqual(normalize("C(C)O")[1], normalize("OCC")[1])
        self.assertEqual(normalize("CC.O")[3], "multiple_fragments")

    def test_frozen_groups_and_reproduced_metrics(self):
        load_lock()
        split = rows("results/split_manifest.csv")
        dev = [row for row in split if row["partition"] == "development"]
        test = [row for row in split if row["partition"] == "locked_test"]
        for col in ("connectivity", "scaffold", "group"):
            self.assertFalse((set(x[col] for x in dev)&set(x[col] for x in test))-{""})
        predictions = rows("results/locked_predictions.csv")
        self.assertEqual({row["id"] for row in test}, {row["id"] for row in predictions})
        summary = rows("results/model_metrics.csv")
        for metric in summary:
            errs = [float(p[metric["model"]])-float(p["hf_gap"]) for p in predictions]
            self.assertTrue(isclose(fmean(abs(e) for e in errs), float(metric["mae_ev"]), abs_tol=1e-12))
            self.assertTrue(isclose(sqrt(fmean(e*e for e in errs)), float(metric["rmse_ev"]), abs_tol=1e-12))
            self.assertTrue(isclose(fmean(errs), float(metric["bias_ev"]), abs_tol=1e-12))
        raw = {row["ID"]: row for row in rows("data/raw/zenodo/Excited_states_energy.csv")}
        x = [float(raw[r["id"]]["TDDFT_E(S1)"])-float(raw[r["id"]]["TDDFT_E(T1)"]) for r in dev]
        y = [float(raw[r["id"]]["NEVPT2_E(S1)"])-float(raw[r["id"]]["NEVPT2_E(T1)"]) for r in dev]
        x_mean, y_mean = fmean(x), fmean(y)
        slope = sum((p-x_mean)*(q-y_mean) for p,q in zip(x,y))/sum((p-x_mean)**2 for p in x)
        self.assertTrue(isclose(slope, float(summary[2]["slope"]), abs_tol=1e-12))

    def test_screen_reconciliation(self):
        self.assertEqual(interval(pd.Series([-1.e-14, 0., 0.20000000000000018]), 0, .2).tolist(),
                         [False, True, True])
        screen = pd.read_csv("results/candidate_screening.csv")
        self.assertFalse((screen["hf_gap"].lt(0)&screen["hf_all_pass"]).any())
        self.assertFalse((screen["lf_gap"].lt(0)&screen["lf_all_pass"]).any())
        scored = rows("results/candidate_recovery.csv")
        for row in scored:
            self.assertEqual(sum(int(row[key]) for key in ("tp", "fp", "tn", "fn")), int(row["n"]))
            self.assertEqual(sum(int(row[key]) for key in ("tp", "fn")), int(row["reference_positives"]))
            self.assertEqual(sum(int(row[key]) for key in ("tp", "fp")), int(row["predicted_positives"]))

    def test_structure_exploration_excludes_holdout(self):
        split = rows("results/split_manifest.csv")
        development = {row["id"] for row in split if row["partition"] == "development"}
        oof = rows("results/development_rf_predictions.csv")
        self.assertEqual(development, {row["id"] for row in oof})
        self.assertEqual(len(development), len(oof))
        folds_by_group = {}
        for row in oof:
            self.assertEqual(folds_by_group.setdefault(row["group"], row["fold"]), row["fold"])


if __name__ == "__main__":
    unittest.main()
