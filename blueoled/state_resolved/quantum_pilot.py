"""Run a local PySCF M06-2X pilot on the archived geometries."""

import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np

from ..acquire import sha256, write_json
from .acquisition import RUN

INPUTS = Path("phase2/20261127-p2-01/quantum_inputs")
MOLECULES = ("water","ASIHOZ_xrd_archive","ASIHOZ_b3lyp_archive",
             "QIHFAQ_xrd_archive","QIHFAQ_b3lyp_archive")


def run(case, threads):
    import pyscf
    from pyscf import dft, gto, lib

    lib.num_threads(threads)
    out = RUN/"pyscf_pilot"
    out.mkdir(exist_ok=True)
    target = out/f"{case}.json"
    start = time.perf_counter()
    source = INPUTS/f"{case}.xyz"
    if case=="water":
        geometry = "O 0 0 0; H 0 .757 .586; H 0 -.757 .586"
        input_source = {"geometry_water_angstrom":geometry}
    else:
        coords = source.read_text(encoding="utf-8").splitlines()
        if int(coords[0])!=len(coords[2:]):
            raise ValueError("Archive XYZ atom count invalid")
        geometry = "\n".join(coords[2:])
        input_source = {"file":source.as_posix(),"sha256":sha256(source)}
    result = {"case":case,"engine":"PySCF","pyscf_version":pyscf.__version__,"threads":threads,
              "method":"closed-shell RKS/linear-response TDDFT M06-2X/def2-SVP",
              "aux_basis":"def2-universal-jkfit density fitting","grid_level":3,"charge":0,"spin_2S":0,
              "implementation_scope":"geometry sensitivity pilot; PySCF quadrature/density fitting differ from archived Gaussian",
              "geometry":input_source,"started":True,"status":"RUNNING"}
    write_json(target,result)
    try:
        mol = gto.M(atom=geometry,basis="def2-svp",unit="Angstrom",charge=0,spin=0,
                    max_memory=3700,verbose=4)
        mean = dft.RKS(mol).density_fit(auxbasis="def2-universal-jkfit")
        mean.xc = "M06-2X"
        mean.grids.level = 3
        mean.max_cycle = 60
        mean.conv_tol = 1e-8
        mean.chkfile = str(out/f"{case}.chk")
        energy = mean.kernel()
        result.update(scf_converged=bool(mean.converged),scf_energy_hartree=float(energy),
                      n_basis=mol.nao_nr(),scf_wall_seconds=time.perf_counter()-start)
        write_json(target,result)
        if not mean.converged:
            raise RuntimeError("SCF did not converge")
        excited = {}
        for singlet in (True,False):
            td = mean.TDDFT()
            td.singlet = singlet
            td.nstates = 2 if case=="water" else 3
            td.conv_tol = 1e-6
            roots,_ = td.kernel()
            converged = np.atleast_1d(td.converged).astype(bool).tolist()
            key = "singlet" if singlet else "triplet"
            excited[key] = {"excitation_ev":(np.asarray(roots)*27.211386245988).tolist(),"converged":converged}
            if singlet:
                excited[key]["oscillator_strength"] = td.oscillator_strength(gauge="length").tolist()
                excited[key]["dipole_au"] = td.transition_dipole().tolist()
            result["excited_states"] = excited
            write_json(target,result)
        result["status"] = "PASS" if all(all(arm["converged"]) for arm in excited.values()) else "PARTIAL"
    except Exception as exc:
        result.update(status="FAIL",error=str(exc))
        raise
    finally:
        result["wall_seconds"] = time.perf_counter()-start
        write_json(target,result)
    print(json.dumps(result,indent=2))


def main():
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case",choices=MOLECULES)
    p.add_argument("--threads",type=int,default=4)
    args = p.parse_args()
    run(args.case,args.threads)


if __name__=="__main__":
    main()
