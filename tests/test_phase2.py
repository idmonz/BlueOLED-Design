"""Check the provenance and scientific invariants of the completed Phase 2 run."""

from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import re
import unittest

import numpy as np
import pandas as pd

from blueoled.acquire import sha256
from blueoled.phase2.common import DEFAULT_RUN
from blueoled.phase2.psdi_artifacts import md5


@unittest.skipUnless((DEFAULT_RUN / "model_phase2_execution.json").exists(), "No Phase 2 run")
class Phase2Checks(unittest.TestCase):
    def csv(self, name):
        return pd.read_csv(DEFAULT_RUN / f"{name}.csv")

    def json(self, name):
        return json.loads((DEFAULT_RUN / f"{name}.json").read_text(encoding="utf-8"))

    def test_phase1_checksums_unchanged(self):
        before = self.json("phase1_integrity_before")
        after = self.json("phase1_integrity_after")
        self.assertTrue(after.pop("unchanged"))
        self.assertEqual(before, after)
        for name, expected in before["phase1_sha256"].items():
            self.assertEqual(sha256(Path(name)), expected, name)

    def test_decimal_recount_and_switchers(self):
        counts = self.csv("selection_threshold_recount")
        observed = counts[counts["basis"].eq("original_rows")].groupby("source")["union_true"]
        self.assertEqual(observed.apply(list).to_dict(), {"liverpool": [3057, 2775], "zenodo": [1396, 1256]})
        self.assertEqual(counts["intersection_true"].sum(), 0)
        flips = pd.read_csv(DEFAULT_RUN / "selection_threshold_disagreement_ids.csv", dtype=str)
        self.assertTrue(flips["f2_minus_5f1"].map(lambda value: Decimal(".250") < Decimal(value) <= Decimal(".350")).all())
        self.assertTrue(flips["s2_minus_s1_ev"].map(lambda value: Decimal(value) < Decimal(".250")).all())
        self.assertEqual(len(flips.query("source == 'liverpool' and basis == 'original_rows'")), 282)
        self.assertEqual(len(flips.query("source == 'zenodo' and basis == 'original_rows'")), 140)

    def test_taxonomy_and_oracle(self):
        cases = self.csv("candidate_failure_taxonomy")
        self.assertEqual(len(cases["id"].unique()), 23)
        self.assertEqual(Counter(cases["partition"]), {"development": 21, "locked_test": 2})
        for target, failures in {"gap": 16, "s1": 14, "f1": 22}.items():
            self.assertTrue(cases[f"{target}_pass_hf"].all())
            self.assertEqual((~cases[f"{target}_pass_lf"]).sum(), failures)
        oracle = self.csv("candidate_oracle_ablation").query("scope == 'all'").set_index("perfect_reference_replacement")
        self.assertEqual(oracle.loc[["none", "gap", "f1", "gap+f1", "gap+s1+f1"], "tp"].tolist(), [0, 0, 2, 9, 23])
        self.assertTrue((oracle["tp"] + oracle["fn"] == 23).all())

    def test_group_folds_and_candidate_metrics(self):
        initial = pd.read_csv("results/split_manifest.csv", keep_default_na=False)
        dev = initial.query("partition == 'development'")
        historical = initial.query("partition == 'locked_test'")
        folds = self.csv("development_fold_manifest").fillna("")
        self.assertEqual(set(folds["id"]), set(dev["id"]))
        self.assertEqual(len(folds), 1223)
        for column in ("group", "connectivity", "scaffold"):
            nonempty = folds[folds[column].ne("")]
            self.assertTrue(nonempty.groupby(column)["fold"].nunique().eq(1).all())
            self.assertFalse(set(nonempty[column]) & set(historical[column]))
        predictions = self.csv("development_property_predictions")
        self.assertEqual(len(predictions), 12 * len(folds))
        self.assertTrue(predictions.groupby("model")["id"].agg(set).map(lambda ids: ids == set(dev["id"])).all())
        merged = predictions.merge(folds[["id", "group", "fold"]], on="id", suffixes=("", "_fold"))
        self.assertTrue((merged["fold"] == merged["fold_fold"]).all())
        self.assertTrue((merged["group"] == merged["group_fold"]).all())
        np.testing.assert_allclose(predictions["pred_s1"] - predictions["pred_t1"], predictions["pred_derived_gap"], atol=1e-12)
        self.assertGreaterEqual(predictions["pred_f1"].min(), 0)
        self.assertGreater(predictions["pred_f1"].max(), 1)
        self.assertLess(predictions["ref_gap"].min(), 0)
        recovery = self.csv("model_candidate_recovery").set_index(["model", "gap_mode"])
        for (model, mode), row in recovery.iterrows():
            pred = predictions[predictions["model"].eq(model)]
            gap_col = "pred_gap" if mode == "direct" else "pred_derived_gap"
            ref = pred["ref_gap"].between(0, .2 + 1e-12) & pred["ref_f1"].ge(.05) & pred["ref_s1"].between(2.7-1e-12, 3.2+1e-12)
            call = pred[gap_col].between(0, .2 + 1e-12) & pred["pred_f1"].ge(.05) & pred["pred_s1"].between(2.7-1e-12, 3.2+1e-12)
            self.assertEqual((row["tp"], row["fp"], row["fn"]), ((call & ref).sum(), (call & ~ref).sum(), (~call & ref).sum()))
        self.assertEqual(recovery.loc[("nested_mae_selection", "direct"), "tp"], 0)
        self.assertEqual(recovery.loc[("ols", "direct"), ["tp", "fp"]].tolist(), [9, 93])

    def test_quantum_archive_and_dipole_relation(self):
        cases = self.json("quantum_chemistry_evidence_manifest")
        self.assertEqual({case["id"] for case in cases}, {"ASIHOZ", "QIHFAQ"})
        for row in cases:
            log = DEFAULT_RUN / row["local_log"]
            self.assertEqual(sha256(log), row["sha256"])
            self.assertEqual(md5(log), row["verified_published_md5"].split(":")[1])
        dipoles = self.csv("candidate_orca_dipoles")
        cas = dipoles[dipoles["method"].eq("SA-CASSCF")].set_index(["id", "label"]).sort_index()
        sc = dipoles[dipoles["method"].eq("SC-NEVPT2 diagonal")].set_index(["id", "label"]).sort_index()
        self.assertEqual(len(cas), 4)
        columns = ["dx_au", "dy_au", "dz_au", "dipole_squared_au"]
        np.testing.assert_array_equal(cas[columns], sc[columns])
        np.testing.assert_allclose(sc["f"] / cas["f"], sc["energy_ev"] / cas["energy_ev"], atol=5e-7, rtol=0)
        np.testing.assert_allclose(sc["f"], sc["csv_f"], atol=1e-9, rtol=0)
        geom = self.csv("candidate_geometry_comparison").set_index("id")
        self.assertEqual(geom["heavy_atoms"].to_dict(), {"ASIHOZ": 25, "QIHFAQ": 40})
        self.assertEqual(set(geom["status"]), {"PASS"})

    def test_research_documents_and_slide_numbering(self):
        legacy = Path("presentation/OLED_PPT_design_v1.2.md").read_text(encoding="utf-8")
        latest = (DEFAULT_RUN / "OLED_PPT_design_v1.3.md").read_text(encoding="utf-8")
        numbering = r"^\| (\d+) \|(?:[^|\n]*\|){4}$"
        self.assertEqual(re.findall(numbering, legacy, re.M), re.findall(numbering, latest, re.M))
        self.assertEqual(len(re.findall(numbering, latest, re.M)), 16)
        for name in ("phase2_research_report", "phase2_status", "term_paper_draft_v2", "OLED_PPT_design_v1.3"):
            document = (DEFAULT_RUN / f"{name}.md").read_text(encoding="utf-8")
            for path in re.findall(r"\]\((?!https?://)([^#)]+)", document):
                self.assertTrue((DEFAULT_RUN / path).is_file(), f"{name}: {path}")
