"""Register the full candidate audit and collect a resumable wave of official logs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

from ..acquire import sha256, write_json
from ..phase2.common import RAW
from ..phase2.psdi_artifacts import CHUNK, md5
from ..state_alignment.acquire_logs import API, RUN as EARLIER
from ..state_alignment.diagnostic import SWAP, NEAR, DIRECT, load_published

RUN = Path("phase2_6/20261127-p26-01")
UA = "BlueOLED-research/2.6"
SEED = 20261127


def previous_logs():
    rows = json.loads((EARLIER/"quantum_log_evidence_manifest.json").read_text(encoding="utf-8"))
    return {row["id"]: {"id": row["id"], "status": "ACQUIRED", "local_log": row["local_log"].replace("\\", "/"),
            "bytes": row["bytes"], "published_md5": row["published_md5"], "sha256": row["sha256"],
            "record_url": row["record_url"], "public_url": row["public_url"],
            "record_id": row["record_id"], "origin": "prior_verified_archive", "retries": 0}
            for row in rows if row["status"] == "PASS"}


def register():
    raw = load_published()
    # Exact comparisons at documented 3-decimal boundaries, with inclusive threshold.
    decimals = pd.read_csv(RAW["zenodo"], usecols=["ID", "NEVPT2_E(S1)", "NEVPT2_E(T1)"],
                           dtype=str).set_index("ID")
    s1, t1 = (decimals[column].map(Fraction) for column in decimals)
    good = s1.between(Fraction("2.7"), Fraction("3.2")) & (s1-t1).between(Fraction(0), Fraction(".2"))
    diag = pd.read_csv(EARLIER/"state_alignment_diagnostic.csv").set_index("id")
    split = pd.read_csv("results/split_manifest.csv").set_index("id")
    registered = pd.DataFrame({"s1_ev": s1.map(float), "t1_ev": t1.map(float), "gap_ev": (s1-t1).map(float),
        "f1": raw["NEVPT2_f(S1)"], "f2": raw["NEVPT2_f(S2)"], "energy_eligible": good,
        "diagnostic": diag.status, "partition": split.partition, "scaffold": split.scaffold}, index=raw.index)
    registered["published_candidate"] = good & registered.f1.ge(.05)
    registered["swap_changes_threshold"] = registered.f1.ge(.05) ^ registered.f2.ge(.05)
    registered["boundary_distance"] = np.minimum(abs(registered.f1-.05), abs(registered.f2-.05))
    normal = registered.loc[~good & registered.diagnostic.eq(DIRECT) & ~registered.index.isin(previous_logs())].copy()
    normal["stratum"] = np.where(normal.f1.ge(.05), "f1_at_or_above_gate", "f1_below_gate")
    rng = np.random.default_rng(SEED)
    selected = []
    for name, stratum in normal.sort_index().groupby("stratum"):
        chosen = rng.choice(stratum.index.to_numpy(), size=5, replace=False)
        selected.extend({"id": name_id, "stratum": name, "stratum_n": len(stratum),
                         "draw_n": len(chosen), "inclusion_probability":len(chosen)/len(stratum),
                         "seed": SEED} for name_id in chosen)
    sample = pd.DataFrame(selected)
    sample.to_csv(RUN/"stratified_random_registration.csv", index=False)
    priority = np.select(
        [good, registered.diagnostic.isin((SWAP, NEAR, "neither", "ambiguous_both", "excluded_low_f_or_nonfinite"))
            | registered.index.isin(sample.id)], ["P0", "P1"], default="P2")
    registered["priority"] = priority
    registered.index.name = "id"
    registered.to_csv(RUN/"audit_population.csv")
    registered[good].to_csv(RUN/"candidate_energy_eligible_ids.csv")
    return registered, sample


def lookup(ids):
    query = API+"?"+urlencode({"q":"metadata.title:("+" OR ".join(ids)+")","size":len(ids)})
    try:
        with urlopen(Request(query, headers={"User-Agent":UA}), timeout=25) as response:
            hits = json.load(response)["hits"]["hits"]
    except (OSError, ValueError, KeyError) as exc:
        return [{"id":i,"status":"METADATA_BLOCKED","reason":str(exc)} for i in ids]
    results = {}
    for hit in hits:
        name = hit["metadata"]["title"].upper()
        entry = hit["files"]["entries"].get(name+".out")
        if name in ids and entry:
            results.setdefault(name, []).append({"id":name,"record_id":hit["id"],"record_url":hit["links"]["self_html"],
                "bytes":entry["size"],"published_md5":entry["checksum"].removeprefix("md5:"),
                "public_url":f"{API}/{hit['id']}/files/{name}.out/content"})
    return [results[i][0] if len(results.get(i,[]))==1 else
            {"id":i,"status":"METADATA_BLOCKED","reason":"Unique official log not found"} for i in ids]


def download_range(url, size, start, end):
    header = f"bytes={start}-{end}"
    for attempt in range(1,4):
        try:
            request = Request(url, headers={"User-Agent":UA,"Range":header})
            with urlopen(request, timeout=30) as response:
                if response.status!=206 or response.headers.get("Content-Range")!=f"bytes {start}-{end}/{size}":
                    raise OSError("Unexpected archive response or byte range")
                payload = response.read(end-start+2)
            if len(payload)!=end-start+1:
                raise OSError("Truncated archive range")
            return payload, attempt-1
        except OSError:
            if attempt==3:
                raise
            time.sleep(attempt)


def fetch(item, ranges, output=None, record=True):
    code, size = item["id"], item["bytes"]
    out = output if output is not None else RUN/"evidence"/"logs"/(code+".out")
    out.parent.mkdir(parents=True,exist_ok=True)
    part = out.with_suffix(".out.part")
    retries = 0
    try:
        if not out.exists():
            start = part.stat().st_size if part.exists() else 0
            if start > size:
                raise ValueError("Invalid size for resumed range download")
            if start != size and start%CHUNK:
                start -= start%CHUNK
                with part.open("rb+") as incomplete:
                    incomplete.truncate(start)
            with part.open("ab") as handle:
                for offset in range(start,size,CHUNK*6):
                    tasks = [ranges.submit(download_range,item["public_url"],size,a,min(a+CHUNK,size)-1)
                             for a in range(offset,min(offset+CHUNK*6,size),CHUNK)]
                    for task in tasks:
                        payload, retried = task.result()
                        retries += retried
                        handle.write(payload)
                    handle.flush()
            if part.stat().st_size != size or md5(part)!=item["published_md5"]:
                raise ValueError("Published size or MD5 does not match download")
            part.replace(out)
        if out.stat().st_size!=size or md5(out)!=item["published_md5"]:
            raise ValueError("Published size or MD5 does not match existing file")
        digest = sha256(out)
        if item.get("sha256") and digest!=item["sha256"]:
            raise ValueError("SHA-256 differs from the pinned source manifest")
        state = item | {"status":"ACQUIRED","local_log":out.as_posix(),"sha256":digest,
                        "origin":"official_range_download","retries":retries}
    except (OSError,ValueError) as exc:
        state = item | {"status":"DOWNLOAD_BLOCKED","reason":str(exc),"retries":retries,
                        "part_bytes":part.stat().st_size if part.exists() else 0}
    if record:
        write_json(RUN/"evidence"/(code+".download.json"),state)
    print(code,state["status"],size,flush=True)
    return state


def manifest():
    catalog = json.loads((RUN/"evidence"/"p0_catalog.json").read_text(encoding="utf-8"))
    records = {row["id"]: row for row in catalog}
    records.update(previous_logs())
    for path in (RUN/"evidence").glob("*.download.json"):
        row = json.loads(path.read_text(encoding="utf-8"))
        records[row["id"]] = row
    return records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--max-new", type=int, default=30)
    p.add_argument("--max-bytes", type=int, default=850_000_000)
    p.add_argument("--random-control-count", type=int, default=0)
    p.add_argument("--plan-only", action="store_true")
    args = p.parse_args()
    (RUN/"evidence"/"logs").mkdir(parents=True, exist_ok=True)
    registered, sample = register()
    in_scope = sorted(set(registered.index[registered.energy_eligible]) | set(sample.id))
    prior = previous_logs()
    path = RUN/"evidence"/"p0_catalog.json"
    stored = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    lookup_ids = sorted(set(in_scope)-set(prior)-{item["id"] for item in stored if "record_id" in item})
    groups = [lookup_ids[i:i+24] for i in range(0,len(lookup_ids),24)]
    with ThreadPoolExecutor(5) as pool:
        catalog = {row["id"]:row for row in [*stored,*[item for result in pool.map(lookup,groups) for item in result]]}
    write_json(path, list(catalog.values()))
    records = manifest()
    pending = []
    for ref in registered.index[registered.energy_eligible]:
        if ref not in prior and "bytes" in records.get(ref,{}) and records[ref].get("status")!="ACQUIRED":
            r = registered.loc[ref]
            tier = 0 if r.swap_changes_threshold else (1 if r.published_candidate else 2)
            pending.append((tier, records[ref]["bytes"], r.boundary_distance,ref))
    # Prioritize potential membership switches, then positive confirmations; use smaller
    # files as the throughput tie-break within each scientific tier.
    chosen, total = [], 0
    for _,size,_,ref in sorted(pending):
        if len(chosen)==args.max_new:
            break
        if total+size<=args.max_bytes:
            chosen.append(ref)
            total += size
    controls = sorted((records[code]["bytes"],code) for code in sample.id
                      if "bytes" in records.get(code,{}) and records[code].get("status")!="ACQUIRED")
    for size,ref in controls[:args.random_control_count]:
        if total+size<=args.max_bytes:
            chosen.append(ref)
            total += size
    planned = {"eligible":int(registered.energy_eligible.sum()), "candidate_possible_from_published_f":int(
        (registered.energy_eligible & (registered.f1.ge(.05)|registered.f2.ge(.05))).sum()),
        "pre_registered_random":sample.id.tolist(),
        "max_new":args.max_new,"max_bytes":args.max_bytes,"wave_ids":chosen,"wave_bytes":total,
        "catalog_bytes_remaining_p0":sum(size for _,size,_,_ in pending),
        "previous_cached_p0":int(sum(registered.loc[ref,"energy_eligible"] for ref in prior))}
    wave_path = RUN/"acquisition_wave.json"
    if wave_path.exists():
        history_path = RUN/"acquisition_wave_history.json"
        history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else []
        write_json(history_path,[*history,json.loads(wave_path.read_text(encoding="utf-8"))])
    write_json(wave_path, planned)
    print("P0",planned["eligible"],"new wave",len(chosen),"bytes",total,"IDs",",".join(chosen),flush=True)
    if not args.plan_only:
        with ThreadPoolExecutor(34) as ranges, ThreadPoolExecutor(7) as files:
            list(files.map(lambda ref: fetch(catalog[ref],ranges), chosen))


if __name__=="__main__":
    main()
