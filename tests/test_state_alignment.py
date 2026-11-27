"""Check exact state mappings, evidence portability and prospective split isolation."""

import json
from pathlib import Path
import re
import unittest

import numpy as np
import pandas as pd

from blueoled.acquire import sha256
from blueoled.state_alignment.acquire_logs import PREVIOUS, RUN
from blueoled.state_alignment.log_audit import portable_path
from blueoled.state_alignment.reevaluate import confusion
from blueoled.state_alignment.verify_run import verify_previous


@unittest.skipUnless((RUN/"reference_dataset_manifest.json").exists(), "No state-alignment run")
class StateAlignmentChecks(unittest.TestCase):
    def test_old_and_new_path_metadata(self):
        self.assertEqual(portable_path(r"evidence\source_files\ASIHOZ.out"), Path("evidence/source_files/ASIHOZ.out"))
        self.assertEqual(portable_path("evidence/source_files/ASIHOZ.out").as_posix(), "evidence/source_files/ASIHOZ.out")
        with self.assertRaises(ValueError):
            portable_path(r"evidence\..\result.out")
        historical = json.loads((PREVIOUS/"quantum_chemistry_evidence_manifest.json").read_text(encoding="utf-8"))
        for row in historical:
            self.assertEqual(sha256(PREVIOUS/portable_path(row["local_log"])), row["sha256"])
        self.assertTrue(verify_previous()["unchanged"])

    def test_indirect_table_reconciliation_and_scope(self):
        reconciliation = json.loads((RUN/"diagnostic_reconciliation.json").read_text(encoding="utf-8"))
        self.assertTrue(all(value == 0 for value in reconciliation["table_comparison_mismatches"].values()))
        self.assertEqual(reconciliation["counts"]["swap_only_clear"], 311)
        self.assertEqual(reconciliation["published_candidate_count"], 23)
        self.assertEqual(reconciliation["counterfactual_candidate_count"], 24)
        diagnostic = pd.read_csv(RUN/"state_alignment_diagnostic.csv")
        self.assertEqual(len(diagnostic), 1581)
        self.assertEqual(diagnostic.published_label_pass.sum(), 23)

    def test_corrections_use_log_energy_rank_and_transition(self):
        repairs = pd.read_csv(RUN/"reference_label_corrections.csv")
        mapped = pd.read_csv(RUN/"state_root_mapping.csv")
        evidence = json.loads((RUN/"quantum_log_evidence_manifest.json").read_text(encoding="utf-8"))
        previous_s1 = repairs.query("property == 'NEVPT2_f(S1)'").set_index("id")
        self.assertAlmostEqual(previous_s1.loc["SAJQUP", "verified"], .474124522)
        self.assertEqual(previous_s1.loc["SAJQUP", "aligned_root"], 2)
        self.assertTrue(all("\\" not in row["local_log"] for row in evidence if row["status"] == "PASS"))
        for row in repairs.itertuples(index=False):
            match = mapped[(mapped.id == row.id) & (mapped.method == row.method) &
                           (mapped.transition_line == row.transition_line)]
            self.assertEqual(len(match), 1)
            self.assertEqual(match.orca_root.iloc[0], row.aligned_root)
            self.assertEqual(match.energy_row_line.iloc[0], row.energy_row_line)
            self.assertAlmostEqual(match.f.iloc[0], row.verified, places=12)
            self.assertEqual(match.energy_rank_label.iloc[0], row.property.split("(")[-1][:-1])
        membership = pd.read_csv(RUN/"candidate_membership_changes.csv")
        aligned = membership.is_log_verified
        np.testing.assert_array_equal(membership.loc[~aligned, "verified_overlay_f1"],
                                      membership.loc[~aligned, "published_f1"])
        self.assertTrue(membership.loc[~aligned, "verified_candidate_change"].eq(0).all())
        changes = membership.set_index("id")
        self.assertEqual(changes.loc["QIBKER", "verified_candidate_change"], 1)
        self.assertFalse(changes.loc["QIBKER", "diagnostic_swap_only_pass"])
        rounding = pd.read_csv(RUN/"published_f_rounding_evidence.csv")
        self.assertEqual(len(rounding[rounding.id.eq("BOPFUI")]), 2)

    def test_metrics_and_prospective_selection(self):
        empty = confusion(pd.Series([False]), pd.Series([False]))
        self.assertIsNone(empty["precision"])
        self.assertIsNone(empty["recall"])
        metrics = pd.read_csv(RUN/"phase2_fixed_prediction_sensitivity.csv")
        comparison = metrics.pivot(index=["cohort", "model", "gap_prediction"], columns="source_labels", values="n")
        self.assertTrue(comparison.published.eq(comparison.verified_overlay).all())
        queue = pd.read_csv(RUN/"external_reference_queue.csv")
        paired = pd.read_parquet("data/processed/paired_clean.parquet", columns=["id", "connectivity"])
        self.assertTrue(queue.connectivity.is_unique)
        self.assertFalse(set(queue.id)&set(paired.id))
        self.assertFalse(set(queue.connectivity)&set(paired.connectivity))
        self.assertEqual(queue.groupby("arm").size().to_dict(), {"novel_scaffold": 5, "random": 5, "tddft_best": 5})

    def test_document_links_and_ppt_16_rows(self):
        for name in ("state_alignment_audit_report", "term_paper_draft_v3", "OLED_PPT_design_v1.4"):
            source = (RUN/f"{name}.md").read_text(encoding="utf-8")
            for link in re.findall(r"\]\((?!https?://)([^#)]+)", source):
                self.assertTrue((RUN/link).is_file(), f"{name}: {link}")
            if name.startswith("OLED_"):
                self.assertEqual(len(re.findall(r"^\| \d+ \|(?:[^|\n]*\|){4}$", source, re.M)), 16)
