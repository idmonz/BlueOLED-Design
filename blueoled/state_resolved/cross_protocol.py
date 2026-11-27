"""Compare rank-one states on geometries verified against the original archives."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ..acquire import sha256
from ..phase2.geometry import read_gaussian, xyz_read
from .acquisition import RUN
from .state_resolved_parser import SC, portable_path


PHASE2 = Path("phase2/20261127-p2-01")
GAUSSIAN = "TD-DFT (Gaussian)"


def orca_coordinates(path):
    with path.open(encoding="utf-8",errors="replace") as stream:
        for line in stream:
            if line.strip() == "CARTESIAN COORDINATES (ANGSTROEM)":
                next(stream)
                rows = []
                for line in stream:
                    if not line.strip():
                        break
                    rows.append(line.split())
                return [row[0] for row in rows], np.array([row[1:] for row in rows], dtype=float)
    raise ValueError(f"No Cartesian coordinates in {path}")


def main():
    states = pd.read_parquet(RUN/"state_resolved_transitions.parquet")
    sources = json.loads((RUN/"quantum_log_acquisition_manifest.json").read_bytes())
    orca = {row["id"]:row for row in sources if row["status"] == "ACQUIRED"}
    liverpool = json.loads((PHASE2/"evidence/liverpool_log_inventory.json").read_bytes())
    comparison = []
    for result_path in sorted((RUN/"pyscf_pilot").glob("*.pbe-pilot.json")):
        pilot = json.loads(result_path.read_bytes())
        excited = pilot.get("excited_states",{})
        singlet_convergence = excited.get("singlet",{}).get("converged",[])
        if pilot["case"] == "water" or not singlet_convergence or not singlet_convergence[0]:
            continue
        molecule, geometry, _ = pilot["case"].split("_")
        source_xyz = portable_path(pilot["geometry"]["file"])
        if sha256(source_xyz) != pilot["geometry"]["sha256"]:
            raise ValueError(f"Pilot geometry hash changed: {molecule} {geometry}")
        if geometry == "xrd":
            record, = liverpool["requested_members"][molecule]
            source_log = PHASE2/"evidence/liverpool_logs"/record["file"]
            coordinates, protocol, _ = read_gaussian(source_log)
            archive_method = GAUSSIAN
        else:
            record = orca[molecule]
            source_log = portable_path(record["local_log"])
            coordinates = orca_coordinates(source_log)
            archive_method = SC
            protocol = "ORCA diagonal SC-NEVPT2/def2-TZVPP"
        if sha256(source_log) != record["sha256"]:
            raise ValueError(f"Archived log hash changed: {molecule} {geometry}")
        atoms, xyz = xyz_read(source_xyz)
        archived_atoms, archived_xyz = coordinates
        if atoms != archived_atoms:
            raise ValueError(f"Archived atom order differs: {molecule} {geometry}")
        coordinate_difference = float(np.max(np.abs(archived_xyz-xyz)))
        if coordinate_difference > 5.1e-7:
            raise ValueError(f"Archived coordinates differ at printed precision: {molecule} {geometry}")
        archived = states[(states.molecule_id==molecule)&(states.calculation_method==archive_method)&
                          (states.energy_rank==1)&(states.source_file_sha256==record["sha256"])].set_index("multiplicity")
        singlet, triplet = archived.loc[1], archived.loc[3]
        pilot_s1 = excited["singlet"]["excitation_ev"][0]
        pilot_f1 = excited["singlet"]["oscillator_strength"][0]
        t1 = excited.get("triplet",{})
        triplet_convergence = t1.get("converged",[])
        pilot_t1 = t1["excitation_ev"][0] if triplet_convergence and triplet_convergence[0] else None
        comparison.append({
            "id":molecule,"geometry":geometry,"n_atoms":len(atoms),"max_abs_coordinate_difference_angstrom":coordinate_difference,
            "geometry_sha256":pilot["geometry"]["sha256"],"archive_method":archive_method,"archive_protocol":protocol,
            "archive_sha256":record["sha256"],"archive_s1_root":singlet.root_id,"archive_s1_line":singlet.evidence_line_start,
            "archive_s1_ev":singlet.excitation_energy_ev,"archive_t1_ev":triplet.excitation_energy_ev,
            "archive_f1":singlet.oscillator_strength,"pyscf_method":pilot["method"],"pyscf_s1_ev":pilot_s1,
            "pyscf_t1_ev":pilot_t1,"pyscf_f1":pilot_f1,"pyscf_minus_archive_s1_ev":pilot_s1-singlet.excitation_energy_ev,
            "pyscf_minus_archive_t1_ev":pilot_t1-triplet.excitation_energy_ev if pilot_t1 is not None else None,
            "pyscf_minus_archive_f1":pilot_f1-singlet.oscillator_strength,
        })
    if comparison:
        pd.DataFrame(comparison).to_csv(RUN/"pyscf_cross_protocol_comparison.csv",index=False)
    print(f"Verified identical-coordinate archive pairs: {len(comparison)}",flush=True)


if __name__ == "__main__":
    main()
