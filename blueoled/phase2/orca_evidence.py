"""Audit published ORCA roots, configuration weights, dipoles, and exported CSV records."""

import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from ..acquire import sha256, write_json
from .common import RAW, capture, run_option
from .candidates import CORE
from .psdi_artifacts import md5

ENERGY_HEAD = {"SA-CASSCF TRANSITION ENERGIES":"SA-CASSCF",
               "NEVPT2 TRANSITION ENERGIES":"SC-NEVPT2 diagonal",
               "QD-NEVPT2 TRANSITION ENERGIES":"QD-NEVPT2"}
SPECTRUM_HEAD = {"CASSCF UV, CD spectra and dipole moments":"SA-CASSCF",
                 "CASSCF (NEVPT2 diagonal energies) UV, CD spectra and dipole moments":"SC-NEVPT2 diagonal",
                 "QD-NEVPT2 UV, CD spectra and dipole moments":"QD-NEVPT2"}
FLOAT = r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"


def read_densities(lines,start,method):
    density = np.zeros((8,8))
    reported = set()
    head = []
    for line in lines[start+1:start+40]:
        text = line.split()
        if not text:
            continue
        if all(x.isdecimal() for x in text):
            head = list(map(int,text))
        elif len(text)==1+len(head) and text[0].isdecimal() and all(re.fullmatch(FLOAT,n) for n in text[1:]):
            row = int(text[0])
            for col,val in zip(head,text[1:]):
                density[row,col] = float(val)
                reported.add((row,col))
        elif line.startswith("Trace of the electron density:"):
            break
    if len(reported)!=64 or abs(density.diagonal().sum()-8)>2.e-4:
        return []
    eigen = np.linalg.eigvalsh(density)[::-1]
    return [{"method":method,"natural_index_descending":i+1,"occupation":v,"line":start+1,
             "scope":"printed active-space 1-RDM; not state-specific NTO"} for i,v in enumerate(eigen)]


def read_orca(path):
    lines = path.read_text(encoding="utf-8",errors="replace").splitlines()
    if not any("ORCA TERMINATED NORMALLY" in line for line in lines[-100:]):
        raise ValueError(f"ORCA did not terminate normally: {path}")
    energy, spectra, active, cas = {}, {}, [], {}
    config = None
    for i,line in enumerate(lines):
        clean = line.strip()
        if clean in ENERGY_HEAD:
            method = ENERGY_HEAD[clean]
            parsed = []
            pattern = re.compile(rf"\s*(\d+):\s+(\d+)\s+(\d+)\s+({FLOAT})\s+({FLOAT})\s+({FLOAT})\s*$")
            for ln,row in enumerate(lines[i+4:i+23], i+5):
                match = pattern.fullmatch(row)
                if match:
                    order,root,mult,eh,ev,cm = match.groups()
                    parsed.append({"method":method,"state_sorted_index":int(order),"orca_root":int(root),
                                   "mult":int(mult),"energy_ev":float(ev),"delta_eh":float(eh),"line":ln})
            if len(parsed) >= 5:
                parsed = parsed[:5]
                energy[method] = parsed
        if clean in SPECTRUM_HEAD:
            config = SPECTRUM_HEAD[clean]
        if config and "ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS" in line and config not in spectra:
            table = []
            for ln,row in enumerate(lines[i+4:i+13],i+5):
                tokens = row.split()
                if len(tokens)==11 and tokens[1]=="->" and tokens[0].endswith("-1A"):
                    e,cm,wavelength,f,d2,dx,dy,dz = map(float,tokens[3:])
                    table.append({"method":config,"transition":tokens[:3],"energy_ev":e,"f":f,
                                  "dipole_squared_au":d2,"dx_au":dx,"dy_au":dy,"dz_au":dz,"line":ln})
            if len(table)==2:
                spectra[config] = table
        mult = re.search(r"^CAS-SCF STATES FOR BLOCK\s+\d+\s+MULT=\s*(\d+)",clean)
        if mult:
            cas[int(mult[1])] = i
        if clean in {"DENSITY MATRIX","DENSITY MATRIX (QD-NEVPT2 CORRECTED)"}:
            active.extend(read_densities(lines,i,"QD-NEVPT2" if "QD-" in clean else "SA-CASSCF"))

    cis = []
    for mult,start in cas.items():
        for i in range(start+2,min(start+230,len(lines))):
            line = lines[i]
            if "CAS-SCF STATES FOR BLOCK" in line or "TRANSITION ENERGIES" in line:
                break
            root = re.match(r"ROOT\s+(\d+):",line.strip())
            if not root:
                continue
            matches = []
            for j,row in enumerate(lines[i+1:i+60],i+2):
                match = re.fullmatch(rf"\s*({FLOAT})\s+\[\s*(\d+)\s*\]:\s+([0-9A-Za-z]+)\s*",row)
                if not match:
                    break
                matches.append((float(match[1]),int(match[2]),match[3],j))
            for weight,number,config_text,j in sorted(matches,reverse=True)[:5]:
                cis.append({"mult":mult,"orca_root":int(root[1]),"configuration":config_text,
                            "weight_printed":weight,"configuration_index":number,"line":j})
    if set(energy)!=set(ENERGY_HEAD.values()) or set(spectra)!=set(SPECTRUM_HEAD.values()):
        raise ValueError(f"Missing energies or spectra: {path}; found {list(energy)}, {list(spectra)}")
    return energy,spectra,active,cis


def main():
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    e = run/"evidence"
    csv = pd.read_csv(RAW["zenodo"]).set_index("ID")
    all_energies,all_spectra,all_no,all_ci,manifest,comparison = [],[],[],[],[],[]
    for name in CORE:
        hit = json.loads((e/f"{name}.json").read_text(encoding="utf-8"))["hits"]["hits"][0]
        log = e/"source_files"/(name+".out")
        expected = hit["files"]["entries"][log.name]
        if log.stat().st_size!=expected["size"] or md5(log)!=expected["checksum"].split(":")[1]:
            raise ValueError(f"PSDI log checksum mismatch: {name}")
        energies,spectra,natural,cis = read_orca(log)
        for category,observations in energies.items():
            ordered = {multiplicity:[r for r in observations if r["mult"]==multiplicity] for multiplicity in (1,3)}
            prefix = {"SA-CASSCF":"SA_CASSCF_","SC-NEVPT2 diagonal":"NEVPT2_"}.get(category)
            for mult,states in ordered.items():
                for ordinal,row in enumerate(states,1):
                    term = ("S" if mult==1 else "T")+str(ordinal)
                    check = prefix is not None and ordinal<=2
                    csv_energy = float(csv.at[name,prefix+f"E({term})"]) if check else None
                    if check and not math.isclose(row["energy_ev"],csv_energy,abs_tol=1.e-8):
                        raise ValueError(f"Energy did not reproduce CSV: {name} {category} {term}")
                    all_energies.append({"id":name,"label":term,"csv_energy_ev":csv_energy,**row})
            for ordinal,item in enumerate(spectra[category],1):
                v = float(csv.at[name,prefix+f"f(S{ordinal})"]) if prefix is not None else None
                if v is not None and not math.isclose(v,item["f"],abs_tol=1.e-9):
                    raise ValueError(f"Oscillator strength did not reproduce CSV: {name} {category} S{ordinal}")
                all_spectra.append({"id":name,"label":f"S{ordinal}","csv_f":v,**item})
        for ordinal,(cas,diagonal,qd) in enumerate(zip(*(spectra[k] for k in
                                        ["SA-CASSCF","SC-NEVPT2 diagonal","QD-NEVPT2"])),1):
            ratio_f = diagonal["f"]/cas["f"]
            ratio_e = diagonal["energy_ev"]/cas["energy_ev"]
            if abs(ratio_f-ratio_e)>5.e-7 or any(diagonal[k]!=cas[k] for k in ("dx_au","dy_au","dz_au","dipole_squared_au")):
                raise ValueError(f"Unexpected difference in diagonal transition dipole: {name} S{ordinal}")
            comparison.append({"id":name,"label":f"S{ordinal}","sa_f":cas["f"],"sc_diagonal_f":diagonal["f"],
                               "qd_f":qd["f"],"same_sa_and_diagonal_dipole":True,
                               "diag_to_sa_f_ratio":ratio_f,"diag_to_sa_energy_ratio":ratio_e,
                               "verdict":"SC diagonal CSV f changes by transition energy at fixed SA dipole"})
        all_no.extend({"id":name,**x} for x in natural)
        all_ci.extend({"id":name,**x} for x in cis)
        manifest.append({"id":name,"status":"PARTIAL","ccdc_ref_code":name,"psdi_record":hit["id"],
                         "local_log":str(log.relative_to(run)),"sha256":sha256(log),"verified_published_md5":expected["checksum"],
                         "available":["Gaussian TD-DFT log and Cartesian geometry","PSDI optimized XYZ",
                                      "ORCA SA-CASSCF and diagonal SC-NEVPT2 roots and dipoles",
                                      "QD-NEVPT2 comparison","active-space configurations and averaged density"],
                         "unresolved":["original deposited CIF","cross-protocol matched NTOs / electron-hole maps",
                                       "same-geometry electronic-structure reruns", "quantified SOC and CT/LE identification"],
                         "geometry_evidence":"quantum_geometry_evidence.json"})
    for filename,rows in [("candidate_orca_energies",all_energies),("candidate_orca_dipoles",all_spectra),
                          ("candidate_casscf_ci_weights",all_ci),("candidate_active_density_eigenvalues",all_no),
                          ("candidate_oscillator_provenance",comparison)]:
        pd.DataFrame(rows).to_csv(run/f"{filename}.csv",index=False)
    write_json(run/"quantum_chemistry_evidence_manifest.json",manifest)
    print("Verified archived ORCA results for",[row["id"] for row in manifest],flush=True)
    print(pd.DataFrame(comparison).to_string(index=False),flush=True)


if __name__ == "__main__":
    main()
