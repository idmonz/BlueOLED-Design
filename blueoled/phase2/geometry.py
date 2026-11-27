"""Compare archived TD-DFT geometries with checksum-verified optimized coordinates."""

from collections import Counter
import json
from pathlib import Path
import re
import shutil

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import rdDetermineBonds

from ..acquire import sha256, write_json
from .common import RAW, capture, run_option
from .candidates import CORE, PARENT
from .psdi_artifacts import md5

PT = Chem.GetPeriodicTable()


def xyz_text(symbols, points, comment):
    lines = [str(len(symbols)),comment]
    lines.extend(f"{atom:3} {x:15.8f} {y:15.8f} {z:15.8f}" for atom,(x,y,z) in zip(symbols,points))
    return "\n".join(lines)+"\n"


def xyz_read(path):
    lines = path.read_text().splitlines()
    points = [line.split() for line in lines[2:] if line.strip()]
    if int(lines[0])!=len(points):
        raise ValueError(f"XYZ atom count mismatch: {path}")
    return [row[0] for row in points], np.asarray([row[1:4] for row in points],float)


def read_gaussian(path):
    lines = path.read_text(errors="replace").splitlines()
    route = next(line.strip() for line in lines if line.strip().startswith("#"))
    header = next(i for i,line in enumerate(lines) if "Standard orientation:" in line)
    atom_lines = []
    for line in lines[header+5:]:
        if line.strip().startswith("---"):
            break
        values = line.split()
        atom_lines.append((PT.GetElementSymbol(int(values[1])),[float(num) for num in values[-3:]]))
    geometry = ([row[0] for row in atom_lines], np.asarray([row[1] for row in atom_lines]))
    d_start = next(i for i,line in enumerate(lines) if "transition electric dipole moments" in line)
    dipoles = {}
    for line in lines[d_start+2:]:
        cols = line.split()
        if len(cols)!=6 or not cols[0].isnumeric():
            break
        dipoles[int(cols[0])] = tuple(map(float,cols[1:4]))
    results = []
    counts = Counter()
    for i,line in enumerate(lines):
        m = re.search(r"Excited State\s+(\d+):\s+(Singlet|Triplet)-\S+\s+([\d.]+)\s+eV.*?f=\s*([\d.]+)",line)
        if m is None:
            continue
        root,spin,e,f = m.groups()
        counts[spin]+=1
        contributions = []
        for block_line in lines[i+1:]:
            amp = re.match(r"\s*(\S+)\s+(->|<-)\s*(\S+)\s+([-\d.]+)\s*$",block_line)
            if amp is None:
                break
            contributions.append((amp[1],amp[2],amp[3],float(amp[4])))
        components = dipoles[int(root)]
        results.append({"spin":spin,"root":counts[spin],"gaussian_state":int(root),"energy_ev":float(e),"f":float(f),
                        "transition_dipole_x_au":components[0],"transition_dipole_y_au":components[1],
                        "transition_dipole_z_au":components[2],"transition_dipole_norm_au":np.linalg.norm(components),
                        "leading_gaussian_amplitudes":json.dumps(sorted(contributions,key=lambda row:-abs(row[-1]))[:4]),
                        "line":i+1})
    if counts!={"Singlet":3,"Triplet":3} or "Normal termination of Gaussian" not in "\n".join(lines[-30:]):
        raise ValueError(f"Unexpected or incomplete archived Gaussian output: {path}")
    return geometry,route,results


def connectivity_query(chemical):
    target = Chem.RWMol()
    for atom in chemical.GetAtoms():
        target.AddAtom(Chem.Atom(atom.GetAtomicNum()))
    for bond in chemical.GetBonds():
        target.AddBond(bond.GetBeginAtomIdx(),bond.GetEndAtomIdx(),Chem.BondType.SINGLE)
    return target.GetMol()


def heavy_maps(chemical, data):
    sym,all_xyz = data
    indices = [i for i,element in enumerate(sym) if element!="H"]
    xyz = all_xyz[indices]
    query = connectivity_query(chemical)
    for factor in (1.30,1.25,1.35,1.20,1.40):
        spec = Chem.MolFromXYZBlock(xyz_text([sym[i] for i in indices],xyz,"heavy atom coordinates"))
        rdDetermineBonds.DetermineConnectivity(spec,useVdw=True,covFactor=factor)
        if spec.GetNumBonds()!=query.GetNumBonds():
            continue
        maps = spec.GetSubstructMatches(query,uniquify=False,maxMatches=4096)
        if maps:
            return xyz,maps,factor,indices
    raise ValueError("No full connectivity isomorphism with audited SMILES")


def rmsd(one,two):
    left,right = one-one.mean(axis=0),two-two.mean(axis=0)
    u,_,vt = np.linalg.svd(left.T@right)
    sign = np.linalg.det(u@vt)
    rot = u@np.diag([1,1,sign])@vt
    delta = left@rot-right
    return float(np.sqrt((delta**2).sum(axis=1).mean()))


def torsion(x):
    left,axis,right = x[0]-x[1],x[2]-x[1],x[3]-x[2]
    axis/=np.linalg.norm(axis)
    v,w = left-left.dot(axis)*axis,right-right.dot(axis)*axis
    return np.degrees(np.arctan2(np.dot(np.cross(axis,v),w),np.dot(v,w)))


def plane(x):
    points = x-x.mean(axis=0)
    _,_,v = np.linalg.svd(points)
    return float(np.sqrt(np.mean((points@v[-1])**2)))


def distance(points,first,second):
    return float(np.linalg.norm(points[first]-points[second]))


def comparisons(name, mol, geometry_lf, geometry_hf):
    l_xyz,l_maps,l_factor,l_indices = heavy_maps(mol,geometry_lf)
    h_xyz,h_maps,h_factor,h_indices = heavy_maps(mol,geometry_hf)
    l_map = l_maps[0]
    left = l_xyz[list(l_map)]
    best = min(h_maps,key=lambda order:rmsd(left,h_xyz[list(order)]))
    right = h_xyz[list(best)]
    details, bond_deltas, torque, bla = [],[],[],[]
    for i,(lf_idx,hf_idx) in enumerate(zip(l_map,best)):
        details.append({"id":name,"metric":"heavy_atom_mapping","atoms":str(i+1),
                        "td_dft_xrd":l_indices[lf_idx]+1,"optimized":h_indices[hf_idx]+1,
                        "difference":None,"units":"1-based archive atom index"})
    for bond in mol.GetBonds():
        a,b = bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
        x,y = distance(left,a,b),distance(right,a,b)
        bond_deltas.append(abs(y-x))
        details.append({"id":name,"metric":"bond_length","atoms":f"{a+1}-{b+1}",
                        "td_dft_xrd":x,"optimized":y,"difference":y-x,"units":"angstrom"})
        ends_l = [e.GetIdx() for e in mol.GetAtomWithIdx(a).GetNeighbors() if e.GetIdx()!=b]
        ends_h = [e.GetIdx() for e in mol.GetAtomWithIdx(b).GetNeighbors() if e.GetIdx()!=a]
        for c in ends_l:
            for d in ends_h:
                path = [c,a,b,d]
                if len(set(path))!=4:
                    continue
                names = "-".join(str(n+1) for n in path)
                x,y = torsion(left[path]),torsion(right[path])
                diff = (y-x+180)%360-180
                torque.append(abs(diff))
                details.append({"id":name,"metric":"torsion","atoms":names,
                                "td_dft_xrd":x,"optimized":y,"difference":diff,"units":"degrees"})
                bonds = [mol.GetBondBetweenAtoms(first,second).GetBondTypeAsDouble()
                         for first,second in zip(path,path[1:])]
                if bonds not in ([1,2,1],[2,1,2]):
                    continue
                def alternation(points):
                    distances = [distance(points,first,second) for first,second in zip(path,path[1:])]
                    return float(np.mean([dij for order,dij in zip(bonds,distances) if order==1])-
                                 np.mean([dij for order,dij in zip(bonds,distances) if order==2]))
                x,y = alternation(left),alternation(right)
                bla.append(abs(y-x))
                details.append({"id":name,"metric":"bond_length_alternation","atoms":names,
                                "td_dft_xrd":x,"optimized":y,"difference":y-x,"units":"angstrom"})
    for ring in mol.GetRingInfo().AtomRings():
        if all(mol.GetAtomWithIdx(a).GetIsAromatic() for a in ring):
            x,y = plane(left[list(ring)]),plane(right[list(ring)])
            details.append({"id":name,"metric":"ring_planarity_rms","atoms":"-".join(str(i+1) for i in ring),
                            "td_dft_xrd":x,"optimized":y,"difference":y-x,"units":"angstrom"})
    return {"id":name,"status":"PASS","heavy_atoms":len(l_map),"rmsd_angstrom":rmsd(left,right),
            "max_abs_bond_delta_angstrom":max(bond_deltas),"max_abs_torsion_delta_degree":max(torque),
            "aromatic_rings_measured":sum(row["metric"]=="ring_planarity_rms" for row in details),
            "bla_paths_measured":len(bla),"max_abs_bla_delta_angstrom":max(bla,default=None),
            "geometry_mapping_cov_factors":[l_factor,h_factor],
            "optimal_alignment_within_symmetry_matches":len(h_maps)},details


def templates(run,name,route,gaussian,opt):
    inputs = run/"quantum_inputs"
    inputs.mkdir(exist_ok=True)
    for paper_label,(symbols,points) in (("xrd_archive",gaussian),("b3lyp_archive",opt)):
        basename = f"{name}_{paper_label}"
        xyz = xyz_text(symbols,points,f"{name} {paper_label} published coordinate snapshot")
        (inputs/(basename+".xyz")).write_text(xyz,encoding="utf-8")
        coordinate_lines = "\n".join(xyz.splitlines()[2:])
        (inputs/(basename+"_tddft.gjf")).write_text(
            f"%chk={basename}_tddft.chk\n{route}\n\n{basename}\n\n0 1\n{coordinate_lines}\n\n",encoding="utf-8")
        block = ("! def2-TZVPP AutoAux LARGEPRINT\n%casscf\n nel 8\n norb 8\n mult 3,1\n nroots 3,3\n"
                 " PTMethod SC_NEVPT2\n trafostep ri\n PTSettings\n NThresh 1e-6\n D4Step Fly\n"
                 " D4Tpre 1e-10\n D3Tpre 1e-14\n EWIN -3,1000\n TSMallDenom 1e-2\n CanonStep 1\n QDType QD_VANVLECK\n end\nend\n")
        (inputs/(basename+"_sa_casscf_nevpt2.inp")).write_text(
            block+f"* xyzfile 0 1 {basename}.xyz\n",encoding="utf-8")


def geometry_audit(run):
    sources = run/"evidence"/"source_files"
    csv = pd.read_csv(RAW["zenodo"],keep_default_na=False).set_index("ID")
    parent = pd.read_csv(RAW["liverpool"],keep_default_na=False).set_index("ID")
    results,detail,states,normalized = [],[],[],[]
    for name in CORE+PARENT:
        log = run/"evidence"/"liverpool_logs"/f"{name}-1.log"
        geometry,route,observed = read_gaussian(log)
        for row in observed:
            states.append({"id":name,"method":"TD-DFT from Gaussian 16 log","route":route,**row})
            if row["root"]<=2:
                raw_label = row["spin"][0]+str(row["root"])
                ref = parent.at[name,f"E({raw_label})"]
                if abs(row["energy_ev"]-ref)>5.01e-5:
                    raise ValueError(f"Archived energy mismatch: {name} {raw_label}")
                if row["spin"]=="Singlet" and abs(row["f"]-parent.at[name,f"f({raw_label})"])>5.01e-5:
                    raise ValueError(f"Archived intensity mismatch: {name} {raw_label}")
        normalized.append({"id":name,"file":str(log.relative_to(run)),"sha256":sha256(log),
                           "route":route,"gaussian_atoms":len(geometry[0]),"status":"PASS"})
        if name not in CORE:
            continue
        xyz_path = sources/f"{name}.xyz"
        record = json.loads((run/"evidence"/f"{name}.json").read_text(encoding="utf-8"))["hits"]["hits"][0]
        published = record["files"]["entries"][xyz_path.name]["checksum"].split(":")[1]
        if md5(xyz_path)!=published:
            raise ValueError(f"Source coordinates did not match PSDI: {name}")
        opt = xyz_read(xyz_path)
        if Counter(opt[0])!=Counter(geometry[0]):
            raise ValueError(f"Different element counts in two archived coordinates: {name}")
        molecule = Chem.MolFromSmiles(csv.at[name,"SMILES"])
        try:
            summary,detail_rows = comparisons(name,molecule,geometry,opt)
            results.append(summary)
            detail.extend(detail_rows)
        except ValueError as err:
            results.append({"id":name,"status":"PARTIAL","reason":str(err)})
        templates(run,name,route,geometry,opt)
    pd.DataFrame(states).to_csv(run/"candidate_td_dft_log_states.csv",index=False)
    pd.DataFrame(results).to_csv(run/"candidate_geometry_comparison.csv",index=False)
    pd.DataFrame(detail).to_csv(run/"candidate_geometry_items.csv",index=False)
    engines = {name:shutil.which(name) for name in ("orca","g16","gaussian","nwchem","psi4")}
    write_json(run/"quantum_geometry_evidence.json",{"original_gaussian":normalized,"geometry":results,"engines_on_path":engines,
                "execution":"Crossed electronic-structure reruns not performed; input templates are prepared",
                "coordinate_sources":"Liverpool archived TD-DFT geometries and PSDI deposited optimized XYZ."})
    print(pd.DataFrame(results).to_string(index=False),flush=True)


if __name__ == "__main__":
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    geometry_audit(run)
