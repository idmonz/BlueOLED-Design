"""Run local PySCF geometry pilots using frozen input structures and protocols."""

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
PROTOCOLS = {
    "m062x": ("M06-2X", 3, 3),
    "pbe-pilot": ("PBE", 1, 1),
}


def run(case, threads, resume=False, protocol="m062x"):
    import pyscf
    from pyscf import dft, gto, lib

    lib.num_threads(threads)
    out = RUN/"pyscf_pilot"
    out.mkdir(exist_ok=True)
    label = case if protocol == "m062x" else f"{case}.{protocol}"
    functional, grid_level, nstates = PROTOCOLS[protocol]
    target = out/f"{label}.json"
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
    result = {"case":case,"protocol":protocol,"engine":"PySCF","pyscf_version":pyscf.__version__,"threads":threads,
              "method":f"closed-shell RKS/linear-response TDDFT {functional}/def2-SVP",
              "aux_basis":"def2-universal-jkfit density fitting","grid_level":grid_level,"charge":0,"spin_2S":0,
              "implementation_scope":"geometry sensitivity pilot; PySCF quadrature/density fitting differ from archived Gaussian",
              "geometry":input_source,"started":True,"status":"RUNNING"}
    checkpoint = out/f"{label}.chk"
    if resume:
        earlier = json.loads(target.read_text(encoding="utf-8"))
        keys = ("geometry","engine","pyscf_version","method","aux_basis","grid_level","charge","spin_2S")
        if not checkpoint.is_file() or any(result[key]!=earlier.get(key) for key in keys):
            raise ValueError("Cannot resume a calculation with a different geometry or protocol")
        result["resumed_from_checkpoint_sha256"] = sha256(checkpoint)
    write_json(target,result)
    try:
        mol = gto.M(atom=geometry,basis="def2-svp",unit="Angstrom",charge=0,spin=0,
                    max_memory=3700,verbose=4)
        mean = dft.RKS(mol).density_fit(auxbasis="def2-universal-jkfit")
        mean.xc = functional
        mean.grids.level = grid_level
        mean.max_cycle = 60
        mean.conv_tol = 1e-8
        mean.chkfile = str(checkpoint)
        dm0 = mean.init_guess_by_chkfile(str(checkpoint)) if resume else None
        energy = mean.kernel(dm0=dm0)
        result.update(scf_converged=bool(mean.converged),scf_energy_hartree=float(energy),
                      n_basis=mol.nao_nr(),scf_wall_seconds=time.perf_counter()-start)
        write_json(target,result)
        if not mean.converged:
            raise RuntimeError("SCF did not converge")
        excited = {}
        for singlet in (True,False):
            td = mean.TDDFT()
            td.singlet = singlet
            td.nstates = 2 if case == "water" and protocol == "m062x" else nstates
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
        result["status"] = "PASS" if all(arm["converged"] and all(arm["converged"]) for arm in excited.values()) else "PARTIAL"
    except KeyboardInterrupt:
        result["status"] = "INTERRUPTED_BEFORE_COMPLETE_TDDFT"
        raise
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
    p.add_argument("--resume",action="store_true")
    p.add_argument("--protocol",choices=PROTOCOLS,default="m062x")
    args = p.parse_args()
    run(args.case,args.threads,args.resume,args.protocol)


if __name__=="__main__":
    main()
