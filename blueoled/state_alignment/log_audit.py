"""Map ORCA energy ranks to printed transitions by multiplicity and root."""

from collections import defaultdict
import json
from math import isclose
from pathlib import Path, PureWindowsPath
import re

import pandas as pd

from ..acquire import sha256, write_json
from ..phase2.common import RAW
from ..phase2.orca_evidence import ENERGY_HEAD, SPECTRUM_HEAD
from ..phase2.psdi_artifacts import md5
from .acquire_logs import RUN, TIERS, REPRESENTATIVES
from .diagnostic import SWAP, NEAR, load_published, published_f_fields, f_half_step, screen

SA, SC, QD = "SA-CASSCF", "SC-NEVPT2 diagonal", "QD-NEVPT2"
ENERGY_ROW = re.compile(r"^\s*(\d+):\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$")
DIPOLE_ROW = re.compile(r"^\s*(\d+)-1A\s+->\s+(\d+)-1A\s+(.*)$")
CI_ROW = re.compile(r"^\s*([\d.]+)\s+\[\s*(\d+)\s*\]:\s+([\da-zA-Z]+)\s*$")
GROUND = re.compile(r"LOWEST ROOT \(ROOT\s+(\d+)\s*,\s*MULT\s+(\d+)\)")
QD_HEADERS = re.compile(r"^MULT\s+(\d+)$")
QD_ROOT = re.compile(r"^ROOT\s*=\s*(\d+)$")
CORRECTION_COLS = ["id", "property", "published", "verified", "published_root", "aligned_root",
                   "aligned_transition_id", "energy_row_line", "transition_line", "published_transition_line",
                   "method", "protocol", "local_log", "record_url", "reason"]


def portable_path(value):
    # Read historical Windows relative paths while serializing all new ones with /.
    original = PureWindowsPath(value)
    if original.anchor or ".." in original.parts:
        raise ValueError(f"Evidence must be relative to the project: {value}")
    return Path(*original.parts)


def parse(path):
    energy = defaultdict(dict)
    dipoles = defaultdict(dict)
    qd_ci = defaultdict(list)
    marks = {}
    bounds = {}
    energy_active = None
    spectrum_method = None
    dipole_active = False
    qd_block = False
    qd_mult = qd_root = None
    with path.open(encoding="utf-8", errors="replace") as log:
        for line_no, line in enumerate(log, 1):
            word = line.strip()
            if line_no < 550:
                version = re.search(r"Program Version\s+([\d.]+)", word)
                if version:
                    bounds["orca_version"] = version[1]
                    bounds["orca_version_line"] = line_no
                command = re.match(r"^\|\s*\d+>\s*(!.*|(?:nel|norb|PTMethod|QDType)\s+[^#]+)", word, re.I)
                if command:
                    bounds.setdefault("protocol_input_lines", []).append({"line": line_no, "input": command[1].strip()})
            if word in ENERGY_HEAD:
                energy_active = ENERGY_HEAD[word]
                energy[energy_active].clear()
                bounds[f"{energy_active}_energy_line"] = line_no
            elif energy_active:
                match = GROUND.search(word)
                if match:
                    root, mult = map(int, match.groups())
                    bounds[f"{energy_active}_ground"] = [mult, root]
                row = ENERGY_ROW.fullmatch(word)
                if row:
                    position, root, mult = map(int, row.groups()[:3])
                    eh, ev, cm = map(float, row.groups()[3:])
                    energy[energy_active][mult, root] = {
                        "table_position_all_multiplicities": position, "energy_ev": ev,
                        "energy_eh": eh, "energy_wavenumber": cm, "energy_row_line": line_no,
                    }
                    if len(energy[energy_active]) == 5:
                        energy_active = None
            if word in SPECTRUM_HEAD:
                spectrum_method = SPECTRUM_HEAD[word]
                dipole_active = False
            elif spectrum_method and word == "ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS":
                dipoles[spectrum_method].clear()
                dipole_active = True
            elif dipole_active:
                row = DIPOLE_ROW.fullmatch(word)
                if row:
                    from_root, to_root = map(int, row.groups()[:2])
                    ev, cm, _, strength, d2, dx, dy, dz = map(float, row[3].split())
                    dipoles[spectrum_method][1, to_root] = {
                        "transition_id": f"{from_root}-1A->{to_root}-1A", "initial_root": from_root,
                        "transition_energy_ev": ev, "transition_wavenumber": cm,
                        "f": strength, "dipole_squared_au": d2, "dx_au": dx, "dy_au": dy, "dz_au": dz,
                        "transition_line": line_no,
                    }
                    if len(dipoles[spectrum_method]) == 2:
                        dipole_active = False

            if word == "QD-NEVPT2 Results":
                qd_block = True
            elif qd_block and word == "QD-NEVPT2 TOTAL ENERGIES":
                qd_block = False
            elif qd_block:
                mult_match = QD_HEADERS.fullmatch(word)
                root_match = QD_ROOT.fullmatch(word)
                ci_match = CI_ROW.fullmatch(word)
                if mult_match:
                    qd_mult = int(mult_match[1])
                    qd_root = None
                elif root_match:
                    qd_root = int(root_match[1])
                elif ci_match and qd_root is not None:
                    qd_ci[qd_mult, qd_root].append({"weight_printed": float(ci_match[1]),
                        "configuration_index": int(ci_match[2]), "configuration": ci_match[3], "line": line_no})
            for marker, condition in (
                ("casscf_energy_convergence", "THE CAS-SCF ENERGY" in word and "HAS CONVERGED" in word),
                ("casscf_gradient_convergence", "THE CAS-SCF GRADIENT HAS CONVERGED" in word),
                ("orca_normal_termination", "ORCA TERMINATED NORMALLY" in word),
            ):
                if condition:
                    marks[marker] = line_no

    if "orca_normal_termination" not in marks or not any(key.startswith("casscf_") for key in marks):
        raise ValueError(f"Missing ORCA convergence or termination marker, found {marks}")
    for method in (SA, SC, QD):
        if set(energy[method]) != {(1, 1), (1, 2), (3, 0), (3, 1), (3, 2)} or set(dipoles[method]) != {(1, 1), (1, 2)}:
            raise ValueError(f"Missing or unexpected {method} root/transition IDs")
        if bounds[f"{method}_ground"] != [1, 0]:
            raise ValueError(f"Unexpected {method} ground root")
        for key, transition in dipoles[method].items():
            if transition["initial_root"] != 0 or abs(transition["transition_energy_ev"] - energy[method][key]["energy_ev"]) > .00051:
                raise ValueError(f"{method} transition energy differs from its printed root energy: {key}")
            expected = (2/3) * transition["transition_energy_ev"]/27.211386245988 * transition["dipole_squared_au"]
            if not isclose(expected, transition["f"], abs_tol=4e-6):
                raise ValueError(f"{method} oscillator relation failed for root {key}")
    return energy, dipoles, qd_ci, marks, bounds


def confirm(row, work, source, published_text):
    name = row["id"]
    path = portable_path(row["local_log"])
    if path.stat().st_size != row["bytes"] or md5(path) != row["published_md5"] or sha256(path) != row["sha256"]:
        raise ValueError("Evidence checksum or size changed")
    energy, dipoles, qd_ci, marks, bounds = parse(path)
    mapping, corrections, configurations, precision = [], [], [], []
    protocol = "ORCA " + bounds.get("orca_version", "unparsed") + " | " + " / ".join(
        item["input"] for item in bounds.get("protocol_input_lines", []))
    identity = {"id": name, "tier": row["tier"], "record_url": row["record_url"],
                "local_log": path.as_posix(), "protocol": protocol}
    verified = identity.copy()
    for method in (SA, SC, QD):
        prefix = {SA: "SA_CASSCF_", SC: "NEVPT2_"}.get(method)
        for mult in (1, 3):
            # At a printed tie, use the higher-resolution optical energy for singlets and the
            # original ORCA ordering for triplets. Rank ambiguity is preserved below.
            roots = sorted((key for key in energy[method] if key[0] == mult),
                           key=lambda key: (energy[method][key]["energy_ev"],
                               dipoles[method].get(key, {}).get("transition_energy_ev", 0),
                               energy[method][key]["table_position_all_multiplicities"]))
            for rank, key in enumerate(roots, 1):
                label = ("S" if mult == 1 else "T") + str(rank)
                state = energy[method][key]
                transition = dipoles[method].get(key, {})
                if prefix and rank <= 2 and not isclose(state["energy_ev"], source[f"{prefix}E({label})"], rel_tol=0, abs_tol=1e-9):
                    raise ValueError(f"{method} {label} sorted energy did not reproduce the published row")
                mapping.append({**identity, "method": method, "multiplicity": mult,
                    "energy_rank_label": label, "orca_root": key[1], **state, **transition})
                if mult != 1:
                    if method == SC and rank <= 2:
                        verified[f"sc_t{rank}_ev"] = state["energy_ev"]
                    continue
                if prefix:
                    legacy = dipoles[method][1, rank]
                    column = f"{prefix}f({label})"
                    published = source[column]
                    half_step = f_half_step(published_text[column])
                    difference = abs(legacy["f"]-published)
                    if difference > half_step+1e-12:
                        raise ValueError(f"{method} {label} fixed-root f did not reproduce the published row")
                    if difference > 5.1e-10:
                        precision.append({**identity, "property": column, "published_text": published_text[column],
                                          "published": published, "logged_fixed_root_f": legacy["f"],
                                          "published_half_step": half_step, "difference": difference,
                                          "printed_root": rank, "log_line": legacy["transition_line"]})
                if method != SC:
                    continue
                verified[f"sc_s{rank}_root"] = key[1]
                verified[f"published_f{rank}"] = published
                verified[f"verified_f{rank}"] = transition["f"]
                verified[f"sc_s{rank}_ev"] = state["energy_ev"]
                verified[f"sc_s{rank}_transition_ev"] = transition["transition_energy_ev"]
                verified[f"sc_s{rank}_dipole_squared_au"] = transition["dipole_squared_au"]
                verified[f"sc_s{rank}_transition_line"] = transition["transition_line"]
                # A tied published energy still has a rank if the independent electric
                # dipole spectrum resolves the spacing at its printed precision.
                if key[1] != rank and transition["transition_energy_ev"] != legacy["transition_energy_ev"]:
                    corrections.append({
                        **identity, "property": f"NEVPT2_f({label})", "published": published,
                        "verified": transition["f"], "published_root": rank, "aligned_root": key[1],
                        "aligned_transition_id": transition["transition_id"], "energy_row_line": state["energy_row_line"],
                        "transition_line": transition["transition_line"], "published_transition_line": legacy["transition_line"],
                        "method": SC, "reason": "ranked energy and printed transition match by multiplicity and root",
                    })
    for key in dipoles[SC]:
        axes = ("dipole_squared_au", "dx_au", "dy_au", "dz_au")
        if any(dipoles[SC][key][axis] != dipoles[SA][key][axis] for axis in axes):
            raise ValueError(f"SA and diagonal dipoles differ at matching root: {key}")
    for (mult, root), ci in qd_ci.items():
        for entry in sorted(ci, key=lambda entry: -entry["weight_printed"])[:5]:
            configurations.append({"id": name, "multiplicity": mult, "qd_root": root, **entry, "local_log": path.as_posix()})
    if verified["sc_s1_transition_ev"] == verified["sc_s2_transition_ev"]:
        raise ValueError("Diagonal singlet rank unresolved even at the printed optical precision")
    verified["sc_signed_gap_ev"] = verified["sc_s1_ev"]-verified["sc_t1_ev"]
    verified["status"] = "VERIFIED_CROSS" if corrections else "VERIFIED_DIRECT"
    verified["indirect_status"] = work.status
    return verified, mapping, corrections, configurations, precision, {**row, **marks, **bounds,
                                                            "status": "PASS", "alignment": verified["status"]}


def main():
    data = load_published()
    published_text = published_f_fields()
    diagnostic = pd.read_csv(RUN / "state_alignment_diagnostic.csv").set_index("id")
    metadata = {}
    for file in sorted((RUN / "evidence").glob("*.acquisition.json")):
        row = json.loads(file.read_text(encoding="utf-8"))
        metadata[row["id"]] = row
    tier_manifest = {ref: tier for tier, refs in (TIERS | {5: REPRESENTATIVES}).items() for ref in refs}
    checked, mapped, repairs, cis, evidence, rounding = [], [], [], [], [], []
    for name in dict.fromkeys([*tier_manifest, *metadata]):
        row = metadata.get(name, {"id": name, "tier": tier_manifest.get(name), "status": "NOT_ACQUIRED"})
        if row["status"] != "PASS":
            evidence.append(row)
            continue
        try:
            verified, mapping, corrections, configurations, precision, record = confirm(
                row, diagnostic.loc[name], data.loc[name], published_text.loc[name])
            checked.append(verified)
            mapped.extend(mapping)
            repairs.extend(corrections)
            cis.extend(configurations)
            rounding.extend(precision)
            evidence.append(record)
            print(name, verified["status"], verified["sc_s1_root"], verified["verified_f1"], flush=True)
        except (OSError, ValueError, KeyError) as exc:
            evidence.append({**row, "status": "PARSER_UNRESOLVED", "error": str(exc)})
            print(name, "PARSER_UNRESOLVED", str(exc), flush=True)
    verified = pd.DataFrame(checked).set_index("id")
    verified.to_csv(RUN / "state_alignment_verified.csv")
    pd.DataFrame(mapped).to_csv(RUN / "state_root_mapping.csv", index=False)
    pd.DataFrame(cis).to_csv(RUN / "qd_dominant_configurations.csv", index=False)
    pd.DataFrame(repairs, columns=CORRECTION_COLS).to_csv(RUN / "reference_label_corrections.csv", index=False)
    pd.DataFrame(rounding, columns=["id", "tier", "record_url", "local_log", "property", "published_text",
        "published", "logged_fixed_root_f", "published_half_step", "difference", "printed_root",
        "log_line"]).to_csv(RUN / "published_f_rounding_evidence.csv", index=False)
    write_json(RUN / "quantum_log_evidence_manifest.json", evidence)

    membership = diagnostic[["status", "published_label_pass", "diagnostic_swap_only_pass"]].rename(columns={"status": "indirect_status"})
    membership = membership.join(verified[["status", "verified_f1", "verified_f2"]].rename(columns={"status": "log_alignment"}))
    membership["published_f1"] = data["NEVPT2_f(S1)"]
    membership["published_f2"] = data["NEVPT2_f(S2)"]
    changed_root = membership.log_alignment.eq("VERIFIED_CROSS")
    membership["verified_overlay_f1"] = membership.published_f1.where(~changed_root, membership.verified_f1)
    membership["verified_overlay_f2"] = membership.published_f2.where(~changed_root, membership.verified_f2)
    membership["is_log_verified"] = membership.log_alignment.notna()
    membership["verified_overlay_pass"] = screen(data["NEVPT2_E(S1)"], data["NEVPT2_E(T1)"], membership.verified_overlay_f1)
    membership["verified_candidate_change"] = membership.verified_overlay_pass.astype(int)-membership.published_label_pass.astype(int)
    membership.to_csv(RUN / "candidate_membership_changes.csv")
    categories = membership.join(diagnostic[["max_direct_residual_ev", "max_crossed_residual_ev",
                                            "rounding_interval_status", "rounding_interval_reported_status"]])
    categories["default_cross_signal"] = categories.indirect_status.isin((SWAP, NEAR))
    categories["reported_notation_cross_signal"] = categories.rounding_interval_reported_status.isin((SWAP, NEAR))
    suspected = (categories.default_cross_signal | categories.reported_notation_cross_signal) & ~categories.is_log_verified
    categories.loc[suspected].to_csv(RUN / "suspected_alignment_mismatch.csv")
    categories.loc[~categories.is_log_verified].to_csv(RUN / "unresolved_state_labels.csv")

    products = ("state_alignment_verified.csv", "reference_label_corrections.csv", "candidate_membership_changes.csv",
                "suspected_alignment_mismatch.csv", "unresolved_state_labels.csv")
    write_json(RUN / "reference_dataset_manifest.json", {
        "published": {key: {"path": RAW[key].as_posix(), "sha256": sha256(RAW[key]), "rows": len(data)}
                      for key in ("zenodo", "psdi_v3")},
        "versions": {"published": len(data), "state_aligned_verified": len(verified),
                     "suspected_unresolved_swap_only_default": int((categories.default_cross_signal & ~categories.is_log_verified).sum()),
                     "suspected_unresolved_swap_either_precision_model": int(suspected.sum()),
                     "unresolved_all": int((~categories.is_log_verified).sum())},
        "products": {name: sha256(RUN / name) for name in products},
        "candidate_counts": {c: int(membership[c].sum())
                             for c in ("published_label_pass", "diagnostic_swap_only_pass", "verified_overlay_pass")},
        "changed_candidates": membership.loc[membership.verified_candidate_change.ne(0), "verified_candidate_change"].to_dict(),
        "overlay_semantics": "Only verified energy-rank root changes replace published f. Display rounding is audited separately.",
    })


if __name__ == "__main__":
    main()
