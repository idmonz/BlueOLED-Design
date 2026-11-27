from pathlib import Path
import tempfile
import unittest

from blueoled.state_resolved.state_resolved_parser import (
    SC, QD, SA, TD, ENERGY, OPTICS, ELECTRIC, HARTREE_EV, parse, portable_path,
)


def block(method, first=3.15, second=3.0, d1=.3, d2=1., missing_second=False):
    ehead = next(h for h,m in ENERGY.items() if m==method)
    ohead = next(h for h,m in OPTICS.items() if m==method)
    transitions = []
    for root, e, dipole2 in ((1, first, d1), (2, second, d2)):
        if root==2 and missing_second:
            continue
        f = (2/3)*e/HARTREE_EV*dipole2
        transitions.append(f"0-1A  ->  {root}-1A    {e:.6f} 0.0 400.0 {f:.9f} {dipole2:.10f} 0.10 0.0 0.0")
    return "\n".join([ehead,"----","LOWEST ROOT (ROOT 0, MULT 1) = 0.0 eV",
        "STATE ROOT MULT DE/a.u. DE/eV DE/cm**-1",
        "1: 0 3 0.100000 2.900 23389.0",
        f"2: 2 1 .11 {second:.3f} 25000.0", f"3: 1 1 .11 {first:.3f} 26000.0",
        "",ohead,ELECTRIC,*transitions,"CD SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS",""])


GAUSSIAN = """Ground to excited state transition electric dipole moments (Au):
       state       X           Y           Z        Dip. S.      Osc.
          7      .1000      .0000      .0000      .0100      .0007
 Excited State   7: Singlet-A  3.0000 eV 413.00 nm f=0.0007
 Normal termination of Gaussian 16
"""


class StateParserTests(unittest.TestCase):
    def parse_text(self, text, terminated=True):
        finish = "\nTHE CAS-SCF GRADIENT HAS CONVERGED\nORCA TERMINATED NORMALLY\n" if terminated else "\n"
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/"test.out"
            f.write_text(text+finish,encoding="utf-8")
            states,evidence = parse(f,"REF")
            self.assertTrue(all(row["source_file_sha256"]==evidence["sha256"] for row in states))
            return states

    def singlets(self, states, method=SC):
        return sorted((row for row in states if row["calculation_method"]==method and row["multiplicity"]==1),
                      key=lambda row:row["energy_rank"])

    def test_original_energy_rank(self):
        states = self.singlets(self.parse_text(block(SC,3.0,3.15)))
        self.assertEqual([r["root_id"] for r in states],[1,2])
        self.assertTrue(all(r["label_integrity"]=="MATCHED" for r in states))

    def test_crossed_energy_rank_keeps_transition(self):
        states = self.singlets(self.parse_text(block(SC)))
        self.assertEqual([r["root_id"] for r in states],[2,1])
        self.assertEqual(states[0]["final_state"],"2-1A")
        self.assertEqual(states[0]["dipole_squared_au"],1.)
        self.assertGreater(states[0]["evidence_line_end"],states[0]["evidence_line_start"])

    def test_near_degenerate_uses_precise_transition(self):
        rows = self.singlets(self.parse_text(block(SC,3.1004,3.1002)))
        self.assertEqual(rows[0]["excitation_energy_table_ev"],rows[1]["excitation_energy_table_ev"])
        self.assertEqual(rows[0]["root_id"],2)
        self.assertEqual(rows[0]["label_integrity"],"MATCHED")
        tie = self.singlets(self.parse_text(block(SC,3.1002,3.1002)))
        self.assertEqual({r["label_integrity"] for r in tie},{"AMBIGUOUS_RANK"})

    def test_zero_strength_still_verified(self):
        state = self.singlets(self.parse_text(block(SC,d2=0.)))[0]
        self.assertEqual(state["oscillator_strength"],0.)
        self.assertEqual(state["label_integrity"],"MATCHED")

    def test_very_small_strength_and_rounding(self):
        state = self.singlets(self.parse_text(block(SC,d2=.00000011)))[0]
        self.assertGreater(state["oscillator_strength"],0)
        self.assertLess(state["oscillator_strength"],1e-7)
        self.assertTrue(state["oscillator_physical_match"])

    def test_missing_identity_is_not_assigned_by_position(self):
        state = self.singlets(self.parse_text(block(SC,missing_second=True)))[0]
        self.assertEqual(state["label_integrity"],"MISSING_TRANSITION")
        self.assertIsNone(state["oscillator_strength"])

    def test_nonconverged_state(self):
        rows = self.singlets(self.parse_text(block(SC),terminated=False))
        self.assertTrue(all(row["label_integrity"]=="NONCONVERGED" for row in rows))

    def test_blocks_are_kept_separate(self):
        rows = self.parse_text(block(SA,3.,3.8)+block(SC)+block(QD,3.4,3.9)+GAUSSIAN)
        self.assertEqual(self.singlets(rows)[0]["root_id"],2)
        self.assertEqual(self.singlets(rows,QD)[0]["root_id"],1)
        self.assertEqual(self.singlets(rows,SA)[0]["root_id"],1)
        gaussian = self.singlets(rows,TD)[0]
        self.assertEqual(gaussian["state_id"],7)
        self.assertIsNone(gaussian["root_id"])
        duplicate = self.singlets(self.parse_text(block(SC)+block(SC)))
        self.assertEqual({r["label_integrity"] for r in duplicate},{"AMBIGUOUS_BLOCKS"})

    def test_state_and_root_not_the_same_number(self):
        states = self.singlets(self.parse_text(block(SC,3.,3.2)))
        self.assertEqual(states[0]["state_id"],3)
        self.assertEqual(states[0]["root_id"],1)

    def test_windows_and_linux_relative_path(self):
        self.assertEqual(portable_path(r"evidence\logs\a.out"),portable_path("evidence/logs/a.out"))
        self.assertEqual(portable_path(r"evidence\logs\a.out").as_posix(),"evidence/logs/a.out")
        with self.assertRaises(ValueError):
            portable_path(r"C:\private\file.out")
