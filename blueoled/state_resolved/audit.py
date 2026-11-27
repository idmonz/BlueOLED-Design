"""Audit archive evidence and construct separate state-confidence reference versions."""

import ast
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen

import pandas as pd

from ..acquire import write_json, sha256
from ..phase2.common import RAW
from ..state_alignment.diagnostic import DIRECT, SWAP, NEAR, f_half_step, load_published, published_f_fields
from .acquisition import RUN, EARLIER, manifest, previous_logs
from .state_resolved_parser import SC, SA, parse, portable_path

PIN = "fb0ece43a3420306250f60330b0accab21cecc84"
AUTHOR_RAW = f"https://raw.githubusercontent.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500/{PIN}/4_cclib.py"
AUTHOR_REPO = Path("phase2/20261127-p2-01/evidence/author_repo")
PROPERTIES = ("E(S1)", "E(S2)", "E(T1)", "E(T2)", "f(S1)", "f(S2)")


def author_functions():
    if (AUTHOR_REPO/".git").exists():
        code = subprocess.run(["git","-C",str(AUTHOR_REPO),"show",PIN+":4_cclib.py"],
                              check=True,capture_output=True).stdout
    else:
        with urlopen(AUTHOR_RAW,timeout=30) as stream:
            code = stream.read()
    definitions = {"extract_energies","extract_oscillator_strengths"}
    pure = [node for node in ast.parse(code).body if isinstance(node,ast.FunctionDef) and node.name in definitions]
    if len(pure)!=2:
        raise ValueError("Pinned source no longer contains the expected extractors")
    functions = {"re":re,"__builtins__":{"float":float,"int":int,"Exception":Exception}}
    exec(compile(ast.Module(body=pure,type_ignores=[]),AUTHOR_RAW,"exec"),functions)
    return functions,hashlib.sha256(code).hexdigest()


def replay_original(file, code, reference, lexical, functions):
    content = file.read_text(encoding="utf-8",errors="replace")
    results = {}
    for prefix, first, end, optical in (
        ("SA_CASSCF", "SA-CASSCF TRANSITION ENERGIES","DENSITY MATRIX","CASSCF UV, CD spectra"),
        ("NEVPT2", "NEVPT2 TRANSITION ENERGIES","NEVPT2 CORRECTION TO THE TRANSITION ENERGY",
         "CASSCF (NEVPT2 diagonal energies) UV, CD spectra"),
    ):
        energies = functions["extract_energies"](content,first,end)
        strengths = functions["extract_oscillator_strengths"](content,optical)
        for property_name,value in energies.items():
            key = f"{prefix}_{property_name}"
            results[key] = value
            if value is None or abs(value-reference[key])>1e-9:
                raise ValueError(f"Pinned extractor differs from published energies for {code} {key}")
        for rank in (1,2):
            key = f"{prefix}_f(S{rank})"
            value = strengths[f"fosc_0-1A->{rank}-1A"]
            if value is None or abs(value-reference[key])>f_half_step(lexical[key])+1e-12:
                raise ValueError(f"Pinned extractor differs from published oscillator strength for {code} {key}")
            results[key] = value
    return {"id":code,**results}


def check_reference(state_rows, published, lexical):
    ranked = {(r["multiplicity"],r["energy_rank"]):r for r in state_rows if r["calculation_method"]==SC}
    result = {}
    for label in ("S1","S2","T1","T2"):
        prop = f"E({label})"
        mult = 1 if label[0]=="S" else 3
        row = ranked.get((mult,int(label[1])))
        value = row["excitation_energy_table_ev"] if row else None
        valid = row and row["convergence_status"]=="CONVERGED" and row["label_integrity"]!="AMBIGUOUS_BLOCKS"
        classification = ("VERIFIED_ORIGINAL" if valid and abs(value-published[f"NEVPT2_{prop}"])<=1e-9
                          else "INVALID" if row else "UNVERIFIED")
        result[prop] = (classification,value,row)
    fixed = {r["root_id"]:r for r in ranked.values() if r["multiplicity"]==1}
    for rank in (1,2):
        prop = f"f(S{rank})"
        key = f"NEVPT2_{prop}"
        row = ranked.get((1,rank))
        original = fixed.get(rank,{}).get("oscillator_strength")
        reproduce = original is not None and abs(original-published[key])<=f_half_step(lexical[key])+1e-12
        valid = row and row["label_integrity"]=="MATCHED" and reproduce and result[f"E(S{rank})"][0]=="VERIFIED_ORIGINAL"
        if valid:
            result[prop] = ("VERIFIED_ORIGINAL",row["oscillator_strength"],row) if row["root_id"]==rank else (
                "VERIFIED_CORRECTED",row["oscillator_strength"],row)
        else:
            reason = row["label_integrity"] if row else "MISSING_TRANSITION"
            status = "AMBIGUOUS" if reason=="AMBIGUOUS_RANK" else "UNVERIFIED" if reason=="MISSING_TRANSITION" else "INVALID"
            result[prop] = (status,None,row)
    return result


def scan_acquired(row):
    path = portable_path(row["local_log"])
    states, evidence = parse(path,row["id"])
    if path.stat().st_size!=row["bytes"] or evidence["sha256"]!=row["sha256"]:
        raise ValueError("Archived size/SHA-256 failed")
    return row, states, evidence


def confidence_and_membership(raw, population, verified):
    old = pd.read_csv(EARLIER/"candidate_membership_changes.csv").set_index("id")
    rows, members = [], []
    for code, reference in raw.iterrows():
        is_energy_eligible = bool(population.at[code,"energy_eligible"])
        indirect = population.at[code,"diagnostic"]
        inferred = {DIRECT:"INDIRECT_CONSISTENT",SWAP:"SUSPECTED_MISMATCH",NEAR:"AMBIGUOUS",
                    "ambiguous_both":"AMBIGUOUS","neither":"AMBIGUOUS"}.get(indirect,"UNVERIFIED")
        resolved = verified.get(code,{})
        for prop in PROPERTIES:
            value = reference[f"NEVPT2_{prop}"]
            original_status = inferred if prop.startswith("f") else "UNVERIFIED"
            status, parsed, state = resolved.get(prop,(original_status,None,None))
            if status=="VERIFIED_ORIGINAL":
                original_status = status
            elif status=="VERIFIED_CORRECTED":
                original_status = "SUSPECTED_MISMATCH"
            elif status=="INVALID":
                original_status = status
            v1 = reference[f"NEVPT2_f(S{3-int(prop[3])})"] if indirect==SWAP and prop.startswith("f") else value
            rows.append({"id":code,"property":prop,"v0_value":value,"v0_status":original_status,
                "v1_value":v1,"v1_status":"SUSPECTED_MISMATCH" if indirect==SWAP and prop.startswith("f") else original_status,
                "v2_value":parsed if status=="VERIFIED_CORRECTED" else value,"v2_status":status,
                "v3_value":parsed if status.startswith("VERIFIED") else None,"v3_status":status if status.startswith("VERIFIED") else None,
                "archive_root":state["root_id"] if state else None,"evidence_line_start":state["evidence_line_start"] if state else None,
                "evidence_line_end":state["evidence_line_end"] if state else None,
                "source_sha256":state["source_file_sha256"] if state else None})
        first_status, log_f1, state = resolved.get("f(S1)",(inferred,None,None))
        energy_status = [resolved.get(prop,("UNVERIFIED",None,None))[0] for prop in ("E(S1)","E(T1)")]
        confirmed = is_energy_eligible and first_status.startswith("VERIFIED") and all(
            s=="VERIFIED_ORIGINAL" for s in energy_status)
        f1, f2 = (reference[f"NEVPT2_f(S{rank})"] for rank in (1,2))
        active_f1 = log_f1 if first_status=="VERIFIED_CORRECTED" else f1
        old_pass = bool(old.at[code,"published_label_pass"])
        status = ("VERIFIED_CANDIDATE" if confirmed and log_f1>=.05 else
                  "VERIFIED_NONCANDIDATE" if confirmed else
                  "UNRESOLVED_PUBLISHED_CANDIDATE" if is_energy_eligible and old_pass else
                  "UNRESOLVED_POSSIBLE_GAIN" if is_energy_eligible and f2>=.05 else
                  "UNRESOLVED_BOTH_PUBLISHED_F_BELOW" if is_energy_eligible else "OUTSIDE_PUBLISHED_ENERGY_GATE")
        members.append({"id":code,"energy_eligible":is_energy_eligible,"f1_confidence":first_status,
            "energy_s1_confidence":energy_status[0],"energy_t1_confidence":energy_status[1],
            "published_f1":f1,"published_f2":f2,"archive_rank_one_f1":log_f1,"archive_rank_one_root":state["root_id"] if state else None,
            "v0_candidate":bool(is_energy_eligible and f1>=.05),"v1_candidate":bool(old.at[code,"diagnostic_swap_only_pass"]),
            "prior_v2_candidate":bool(old.at[code,"verified_overlay_pass"]),
            "v2_candidate":bool(is_energy_eligible and active_f1>=.05),
            "v3_candidate":bool(log_f1>=.05) if confirmed else None,"status":status,"v2_f1":active_f1})
    return pd.DataFrame(rows),pd.DataFrame(members)


def run():
    raw, lexical = load_published(), published_f_fields()
    population = pd.read_csv(RUN/"audit_population.csv").set_index("id")
    records = manifest()
    wave = json.loads((RUN/"acquisition_wave.json").read_text(encoding="utf-8"))
    for code,row in records.items():
        part = RUN/"evidence"/"logs"/f"{code}.out.part"
        if "status" not in row and part.exists():
            try:
                with part.open("rb") as handle:
                    row.update(status="PARTIAL_DOWNLOAD",part_bytes=handle.seek(0,2))
            except FileNotFoundError:
                pass
        row.setdefault("status","QUEUED" if code in wave["wave_ids"] else "NOT_STARTED")
    prior = previous_logs()
    functions, author_sha = author_functions()
    all_states, old_replay, verified, comparison = [], [], {}, []
    acquired = [r for r in records.values() if r["status"]=="ACQUIRED"]
    old = pd.read_csv(EARLIER/"state_alignment_verified.csv").set_index("id")
    with ThreadPoolExecutor(3) as workers:
        jobs = {row["id"]:workers.submit(scan_acquired,row) for row in acquired}
        for code,job in jobs.items():
            try:
                row, states, evidence = job.result()
            except (ValueError,OSError) as exc:
                records[code].update(parser_status="INVALID",parser_error=str(exc))
                continue
            all_states.extend(states)
            result = check_reference(states,raw.loc[code],lexical.loc[code])
            verified[code] = result
            row.update(parser_status="PASS" if all(v[0].startswith("VERIFIED") for v in result.values()) else "PARTIAL",
                       orca_markers=evidence["markers"],n_states=len(states))
            if code in prior:
                old_replay.append(replay_original(portable_path(row["local_log"]),code,raw.loc[code],lexical.loc[code],functions))
                a,b = (result[f"f(S{r})"] for r in (1,2))
                match = a[1] is not None and b[1] is not None and abs(a[1]-old.at[code,"verified_f1"])<=1e-12 and abs(
                    b[1]-old.at[code,"verified_f2"])<=1e-12 and a[2]["root_id"]==old.at[code,"sc_s1_root"]
                comparison.append({"id":code,"prior_status":old.at[code,"status"],"new_status":a[0],
                    "prior_f1":old.at[code,"verified_f1"],"new_f1":a[1],"prior_root":old.at[code,"sc_s1_root"],
                    "new_root":a[2]["root_id"] if a[2] else None,"same_as_phase25":bool(match)})
    gaussian = Path("phase2/20261127-p2-01/evidence/liverpool_log_inventory.json")
    known = json.loads(gaussian.read_text(encoding="utf-8"))["requested_members"]
    for code,files in known.items():
        for item in files:
            if item["status"]!="PASS":
                continue
            path = gaussian.parent/"liverpool_logs"/item["file"]
            if path.exists():
                rows, evidence = parse(path,code)
                if evidence["sha256"]!=item["sha256"]:
                    raise ValueError(f"Gaussian checksum changed: {code}")
                all_states.extend(rows)
    pd.DataFrame(all_states).to_parquet(RUN/"state_resolved_transitions.parquet",index=False)
    pd.DataFrame(old_replay).to_csv(RUN/"pinned_author_replay.csv",index=False)
    pd.DataFrame(comparison).to_csv(RUN/"phase25_independent_reproduction.csv",index=False)
    confidence, memberships = confidence_and_membership(raw,population,verified)
    confidence.to_csv(RUN/"reference_label_confidence.csv",index=False)
    memberships.to_csv(RUN/"candidate_membership_changes.csv",index=False)
    control = pd.read_csv(RUN/"stratified_random_registration.csv")
    control = control.merge(memberships[["id","f1_confidence","published_f1","archive_rank_one_f1",
                                         "archive_rank_one_root"]],on="id",validate="one_to_one")
    control["acquisition_status"] = control.id.map({key:row["status"] for key,row in records.items()})
    control.to_csv(RUN/"stratified_random_validation.csv",index=False)
    p0 = memberships[memberships.energy_eligible]
    p0.to_csv(RUN/"candidate_verification_status.csv",index=False)
    v3 = confidence[confidence.v3_value.notna()]
    v3.to_csv(RUN/"state_verified_reference_subset.csv",index=False)
    unknown = p0[p0.status.str.startswith("UNRESOLVED")]
    confirmed = int(p0.v3_candidate.fillna(False).astype(bool).sum())
    all_verified = unknown.empty
    all_properties_verified = len(v3)==len(raw)*len(PROPERTIES)
    write_json(RUN/"reference_version_manifest.json",{
        "V0":{"status":"PUBLISHED","artifact":RAW["zenodo"].as_posix(),"sha256":sha256(RAW["zenodo"]),"candidates":int(p0.v0_candidate.sum())},
        "V1":{"status":"COUNTERFACTUAL","candidates":int(p0.v1_candidate.sum())},
        "V2":{"status":"MIXED_VERIFIED_AND_PUBLISHED","prior_phase25_candidates":int(p0.prior_v2_candidate.sum()),
              "candidates":int(p0.v2_candidate.sum())},
        "V3":{"status":"DIRECT_ONLY","verified_property_rows":len(v3),
              "direct_eligible_candidates":confirmed,"direct_p0":len(p0)-len(unknown)},
        "V4":{"status":"AVAILABLE" if all_verified else "NOT_CREATED_INCOMPLETE_P0","required_p0":len(p0),"remaining":len(unknown),
              "artifact":"candidate_verified_v4.csv" if all_verified else None,
              "candidates":confirmed if all_verified else None,
              "energy_definition":"published 3-decimal diagonal energies at frozen inclusive cutoffs"},
        "V5":{"status":"AVAILABLE" if all_properties_verified else "NOT_CREATED_INCOMPLETE_DATABASE"},
        "strict_candidate_range_given_published_energy_gate":[confirmed,confirmed+len(unknown)],
        "permutation_only_candidate_range_given_published_energy_gate":[
            confirmed+int((unknown.published_f1.ge(.05)&unknown.published_f2.ge(.05)).sum()),
            confirmed+int((unknown.published_f1.ge(.05)|unknown.published_f2.ge(.05)).sum())],
        "p0_states":{key:int(value) for key,value in p0.status.value_counts().items()},
        "author_commit":PIN,"author_code_sha256":author_sha,"pinned_original_replayed":len(old_replay),
        "phase25_reproduced":sum(x["same_as_phase25"] for x in comparison),
        "p0_status_table":"candidate_verification_status.csv","version_confidence_table":"reference_label_confidence.csv",
    })
    if all_verified:
        p0[p0.v3_candidate.eq(True)].to_csv(RUN/"candidate_verified_v4.csv",index=False)
    if all_properties_verified:
        v3.to_csv(RUN/"state_verified_v5.csv",index=False)
    write_json(RUN/"quantum_log_acquisition_manifest.json",list(records.values()))
    print("Archive records",len(acquired),"parsed states",len(all_states),"phase25 matched",sum(x["same_as_phase25"] for x in comparison),
          "P0 verified",len(p0)-len(unknown),"P0 confirmed candidates",confirmed,flush=True)
    if len(comparison)!=19 or not all(x["same_as_phase25"] for x in comparison):
        raise ValueError("Phase 2.5 independent reproduction was incomplete")


if __name__=="__main__":
    run()
