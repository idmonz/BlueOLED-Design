"""Validate the public, derived Phase 2.6 release tables."""

from pathlib import Path
import json
import re
import unittest

import numpy as np
import pandas as pd

RUN = Path("phase2_6/20261127-p26-01")


@unittest.skipUnless((RUN/"reference_version_manifest.json").exists(), "No Phase 2.6 output")
class Phase26Checks(unittest.TestCase):
    def test_archived_reproduction_and_candidate_ranges(self):
        reproduction = pd.read_csv(RUN/"phase25_independent_reproduction.csv")
        self.assertEqual(len(reproduction),19)
        self.assertTrue(reproduction.same_as_phase25.all())
        self.assertEqual((reproduction.new_status=="VERIFIED_CORRECTED").sum(),13)
        p0 = pd.read_csv(RUN/"candidate_verification_status.csv")
        self.assertEqual(len(p0),123)
        self.assertTrue(p0.id.is_unique)
        self.assertTrue(p0.energy_eligible.all())
        meta = json.loads((RUN/"reference_version_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["V0"]["candidates"],23)
        self.assertEqual(meta["V1"]["candidates"],24)
        self.assertEqual(meta["V2"]["prior_phase25_candidates"],25)
        positives = p0.status.eq("VERIFIED_CANDIDATE").sum()
        remaining = p0.status.str.startswith("UNRESOLVED").sum()
        self.assertEqual(meta["strict_candidate_range_given_published_energy_gate"],
                         [int(positives),int(positives+remaining)])
        self.assertEqual(p0.set_index("id").at["QIBKER","status"],"VERIFIED_CANDIDATE")
        if not remaining:
            v4 = pd.read_csv(RUN/"candidate_verified_v4.csv")
            self.assertEqual(meta["V4"]["status"],"AVAILABLE")
            self.assertEqual(meta["V4"]["candidates"],len(v4))
            self.assertEqual(set(v4.id),set(p0.loc[p0.v3_candidate.eq(True),"id"]))

    def test_energy_forecasts_and_original_fold_assignments(self):
        initial = pd.read_csv("phase2/20261127-p2-01/development_fold_manifest.csv")
        forecasts = pd.read_csv(RUN/"energy_model_oof.csv")
        nested = forecasts[forecasts.model.eq("nested_energy_choice")]
        self.assertEqual(len(nested),1223)
        self.assertEqual(set(nested.id),set(initial.id))
        joined = nested.merge(initial[["id","fold","group"]],on="id",suffixes=("","_initial"))
        self.assertTrue((joined.fold==joined.fold_initial).all())
        self.assertTrue((joined.group==joined.group_initial).all())
        np.testing.assert_allclose(nested.pred_s1-nested.pred_t1,nested.pred_gap,atol=5e-14,rtol=0)
        self.assertTrue(nested.energy_gate_frequency.between(0,1).all())
        self.assertTrue((forecasts.pred_gap<0).any())

    def test_presentation_design_keeps_all_16_slides(self):
        p = (RUN/"OLED_PPT_design_v1.5.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (\d+) \|(?:[^|\n]*\|){4}$",p,re.M)
        self.assertEqual([int(i) for i in rows],list(range(1,17)))
