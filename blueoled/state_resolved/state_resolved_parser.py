"""Stream ORCA or Gaussian outputs and rank transitions after joining state identities."""

import argparse
from collections import defaultdict
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re

HARTREE_EV = 27.211386245988
SA = "SA-CASSCF"
SC = "SC-NEVPT2 diagonal"
QD = "QD-NEVPT2"
TD = "TD-DFT (Gaussian)"
ENERGY = {"SA-CASSCF TRANSITION ENERGIES": SA, "NEVPT2 TRANSITION ENERGIES": SC,
          "QD-NEVPT2 TRANSITION ENERGIES": QD}
OPTICS = {"CASSCF UV, CD spectra and dipole moments": SA,
          "CASSCF (NEVPT2 diagonal energies) UV, CD spectra and dipole moments": SC,
          "QD-NEVPT2 UV, CD spectra and dipole moments": QD}
ELECTRIC = "ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS"
GAUSSIAN_DIPOLE = "Ground to excited state transition electric dipole moments (Au):"
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[EeDd][-+]?\d+)?"
STATE_LINE = re.compile(rf"^(\d+):\s+(\d+)\s+(\d+)\s+({NUMBER})\s+({NUMBER})\s+({NUMBER})$")
GROUND = re.compile(r"LOWEST ROOT \(ROOT\s*(\d+)\s*,\s*MULT\s*(\d+)\)")
TRANSITION = re.compile(r"^(\d+)-(\d+)(\S+)\s*->\s*(\d+)-(\d+)(\S+)\s+(.+)$")
GAUSSIAN_STATE = re.compile(rf"^Excited State\s+(\d+):\s+(Singlet|Triplet)-(\S+)\s+({NUMBER})\s+eV.*?\bf=\s*({NUMBER})")
GAUSSIAN_ROW = re.compile(rf"^(\d+)\s+({NUMBER})\s+({NUMBER})\s+({NUMBER})\s+({NUMBER})\s+({NUMBER})$")
SECTION_MARKERS = re.compile(
    rb"TRANSITION ENERGIES|UV, CD spectra and dipole moments|ABSORPTION SPECTRUM VIA|"
    rb"CD SPECTRUM|EMISSION SPECTRUM|Ground to excited state transition electric dipole moments|"
    rb"Excited State|ORCA TERMINATED NORMALLY|THE CAS-SCF|Normal termination of Gaussian|"
    rb"Error termination|ORCA finished by error termination"
)


def portable_path(path):
    normalized = PureWindowsPath(path)
    if normalized.anchor or ".." in normalized.parts:
        raise ValueError("Source manifest requires a project-relative evidence path")
    return Path(*normalized.parts)


def number(token):
    return float(token.replace("D", "E").replace("d", "e"))


def half_step(raw):
    return float(Decimal(5).scaleb(Decimal(raw.upper().replace("D","E")).as_tuple().exponent-1))


def optical_validation(e, dipole2, strength):
    """Compare the printed rounding intervals after conversion to atomic units."""
    energy, squared, f = map(number,(e,dipole2,strength))
    he, hd, hf = map(half_step,(e,dipole2,strength))
    factor = (2/3)/HARTREE_EV
    low = factor*max(0,energy-he)*max(0,squared-hd)
    high = factor*(energy+he)*(squared+hd)
    # ORCA/Gaussian unit constants vary at the last reported digits.
    slack = max(1e-10, abs(f)*2e-7)
    return energy>=0 and squared>=0 and f>=0 and low<=f+hf+slack and high>=f-hf-slack


def _optical_row(match,line):
    initial_root, initial_mult, initial_sym, final_root, final_mult, final_sym, fields = match.groups()
    parts = fields.split()
    if len(parts)!=8:
        raise ValueError(f"Unexpected electric transition column count at line {line}")
    e,_,_,f,d2,x,y,z = parts
    return (int(initial_mult),int(initial_root),int(final_mult),int(final_root)), {
        "initial_state":f"{initial_root}-{initial_mult}{initial_sym}",
        "final_state":f"{final_root}-{final_mult}{final_sym}",
        "symmetry_label":final_sym, "transition_energy_ev":number(e), "transition_dipole_x":number(x),
        "transition_dipole_y":number(y), "transition_dipole_z":number(z), "dipole_squared_au":number(d2),
        "oscillator_strength":number(f), "transition_line":line, "oscillator_printed":f,
        "oscillator_physical_match":optical_validation(e,d2,f)}


def _scan(path):
    energy, spectra = defaultdict(dict), defaultdict(dict)
    grounds, markers, occurrences = {}, {}, defaultdict(int)
    gaussian, gaussian_dipoles = {}, {}
    energy_block = method_block = None
    inside_energy = inside_electric = inside_gaussian = False
    seen_gaussian_rows = False
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for line, raw in enumerate(handle,1):
            digest.update(raw)
            if not (energy_block or inside_electric or inside_gaussian) and not SECTION_MARKERS.search(raw):
                continue
            word = raw.decode("utf-8", errors="replace").strip()
            if word in ENERGY:
                energy_block = ENERGY[word]
                occurrences[energy_block,"energy"] += 1
                inside_energy = False
                continue
            if word.startswith("STATE") and "ROOT" in word and "DE/eV" in word and energy_block:
                inside_energy = True
                continue
            if energy_block:
                ground = GROUND.search(word)
                if ground:
                    root, mult = map(int,ground.groups())
                    grounds[energy_block] = (mult,root)
                if inside_energy:
                    row = STATE_LINE.fullmatch(word)
                    if row:
                        state, root, mult = map(int,row.groups()[:3])
                        key = (mult,root)
                        if key in energy[energy_block]:
                            occurrences[energy_block,"duplicate_state"] += 1
                        energy[energy_block][key] = {"state_id":state,"excitation_energy_table_ev":number(row[5]),
                            "excitation_energy_au":number(row[4]),"energy_printed":row[5],"energy_line":line}
                    elif not word or not all(c in "- " for c in word):
                        inside_energy = False
                        energy_block = None
            if word in OPTICS:
                method_block = OPTICS[word]
                inside_electric = False
                continue
            if "UV, CD spectra and dipole moments" in word or word.startswith(("CD SPECTRUM", "EMISSION SPECTRUM")):
                method_block = None
                inside_electric = False
            if word == ELECTRIC and method_block:
                inside_electric = True
                occurrences[method_block,"optics"] += 1
                continue
            transition = TRANSITION.fullmatch(word) if inside_electric else None
            if transition:
                identity, fields = _optical_row(transition,line)
                if identity in spectra[method_block]:
                    occurrences[method_block,"duplicate_transition"] += 1
                spectra[method_block][identity] = fields
            if word == GAUSSIAN_DIPOLE:
                inside_gaussian, seen_gaussian_rows = True, False
                gaussian_dipoles.clear()
            elif inside_gaussian:
                row = GAUSSIAN_ROW.fullmatch(word)
                if row:
                    gaussian_dipoles[int(row[1])] = (*row.groups()[1:],line)
                    seen_gaussian_rows = True
                elif seen_gaussian_rows:
                    inside_gaussian = False
            state = GAUSSIAN_STATE.match(word)
            if state:
                key = int(state[1])
                gaussian[key] = (*state.groups()[1:],line)
            if "ORCA TERMINATED NORMALLY" in word:
                markers["orca_normal_termination"] = line
            if "THE CAS-SCF" in word and "HAS CONVERGED" in word:
                markers["casscf_convergence"] = line
            if "Normal termination of Gaussian" in word:
                markers["gaussian_normal_termination"] = line
            if "Error termination" in word or "ORCA finished by error termination" in word:
                markers["error_termination"] = line
    return digest.hexdigest(),energy,spectra,grounds,markers,occurrences,gaussian,gaussian_dipoles


def _rank(records):
    groups = defaultdict(list)
    for row in records:
        groups[row["multiplicity"]].append(row)
    ranked = []
    for rows in groups.values():
        rows.sort(key=lambda x:(x["excitation_energy_table_ev"],x["excitation_energy_ev"],x["state_id"]))
        for rank,row in enumerate(rows,1):
            row["energy_rank"] = rank
            if row["multiplicity"]==1 and any(i!=rank-1 and other["excitation_energy_ev"]==row["excitation_energy_ev"]
                                              for i,other in enumerate(rows)):
                row["label_integrity"] = "AMBIGUOUS_RANK"
            ranked.append(row)
    return ranked


def _orca_rows(molecule, digest, energy, spectra, grounds, markers, occurrences):
    converged = "orca_normal_termination" in markers and "casscf_convergence" in markers and "error_termination" not in markers
    rows = []
    for method,states in energy.items():
        origin = grounds.get(method)
        conflict = any(occurrences[method, kind] > limit for kind,limit in
                       (("energy",1),("optics",1),("duplicate_state",0),("duplicate_transition",0)))
        block = next(header for header, value in OPTICS.items() if value==method)
        joined = []
        for (mult,root), state in states.items():
            transition = spectra[method].get((*origin,mult,root), {}) if origin else {}
            e = transition.get("transition_energy_ev",state["excitation_energy_table_ev"])
            energy_joins = abs(e-state["excitation_energy_table_ev"]) <= (
                half_step(state["energy_printed"])+.00000051)
            status = "MATCHED" if transition and energy_joins and transition["oscillator_physical_match"] else "INVALID_TRANSITION"
            if not transition:
                status = "MISSING_TRANSITION" if mult==1 else "ENERGY_ONLY"
            if conflict or not converged:
                status = "AMBIGUOUS_BLOCKS" if conflict else "NONCONVERGED"
            end = transition.get("transition_line",state["energy_line"])
            transition_id = transition.get("final_state")
            joined.append({"molecule_id":molecule,"calculation_method":method,"source_file_sha256":digest,
                "spectrum_block":block,"root_id":root,"multiplicity":mult,"symmetry_label":None,
                "initial_state":None,"final_state":transition_id,"excitation_energy_ev":e,
                "transition_dipole_x":None,"transition_dipole_y":None,"transition_dipole_z":None,
                "dipole_squared_au":None,"oscillator_strength":None,"convergence_status":"CONVERGED" if converged else "INVALID",
                "evidence_line_start":min(end,state["energy_line"]),"evidence_line_end":max(end,state["energy_line"]),
                "label_integrity":status,**state,**transition})
        rows.extend(_rank(joined))
    return rows


def _gaussian_rows(molecule,digest,states,dipoles,markers):
    converged = "gaussian_normal_termination" in markers and "error_termination" not in markers
    rows = []
    for state_id,(multiplicity,sym,e,f,state_line) in states.items():
        x,y,z,d2,printed,opt_line = dipoles.get(state_id,(None,None,None,None,None,state_line))
        mult = 1 if multiplicity=="Singlet" else 3
        physics = optical_validation(e,d2,printed) if d2 is not None else None
        valid_f = printed is not None and abs(number(printed)-number(f))<=half_step(printed)+half_step(f)+1e-12
        status = "MATCHED" if physics and valid_f else "INVALID_TRANSITION" if d2 is not None else "MISSING_TRANSITION"
        rows.append({"molecule_id":molecule,"calculation_method":TD,"source_file_sha256":digest,
            "spectrum_block":GAUSSIAN_DIPOLE,"state_id":state_id,"root_id":None,"multiplicity":mult,
            "symmetry_label":sym,"initial_state":"ground","final_state":str(state_id),"excitation_energy_ev":number(e),
            "excitation_energy_table_ev":number(e),"transition_dipole_x":number(x) if x else None,
            "transition_dipole_y":number(y) if y else None,"transition_dipole_z":number(z) if z else None,
            "dipole_squared_au":number(d2) if d2 else None,"oscillator_strength":number(f),
            "oscillator_physical_match":physics,"evidence_line_start":min(state_line,opt_line),
            "evidence_line_end":max(state_line,opt_line),"energy_line":state_line,"transition_line":opt_line,
            "convergence_status":"CONVERGED" if converged else "INVALID",
            "label_integrity":status if converged else "NONCONVERGED"})
    return _rank(rows)


def parse(path, molecule):
    digest,energy,spectra,grounds,markers,occurrences,gaussian,dipoles = _scan(path)
    rows = _orca_rows(molecule,digest,energy,spectra,grounds,markers,occurrences)
    rows.extend(_gaussian_rows(molecule,digest,gaussian,dipoles,markers))
    return rows,{"sha256":digest,"markers":markers,"energy_tables":sorted(energy)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("--molecule")
    args = parser.parse_args()
    try:
        rows,evidence = parse(args.file,args.molecule or args.file.stem)
    except (OSError,ValueError,InvalidOperation) as exc:
        parser.exit(1,str(exc)+"\n")
    print(json.dumps({"evidence":evidence,"states":rows},indent=2))


if __name__ == "__main__":
    main()
