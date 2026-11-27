"""Fetch and verify the official ORCA outputs for priority refcodes."""

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import shutil
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ..acquire import sha256, write_json
from ..phase2.psdi_artifacts import CHUNK, get_chunk, md5

RUN = Path("phase2_5/20261127-p25-01")
PREVIOUS = Path("phase2/20261127-p2-01")
API = "https://data-collections.psdi.ac.uk/api/records"
TIERS = {
    1: ("ASIHOZ", "QIHFAQ"),
    2: ("GATFUE", "NOFRUX", "SAJQUP", "ZOWJUQ"),
    3: ("ATUSAL", "FEVXOW", "WOKPIX"),
    4: ("AFOJUC", "AFUZUZ", "AJUFAN", "AKEQAJ"),
}
REPRESENTATIVES = ("IPUMUC", "QIBKER", "BOPFUI", "PELJOG", "FAXYUZ", "SSOXAM02")


def find_record(refcode, base):
    search = API + "?" + urlencode({"q": f'metadata.title:"{refcode}"', "size": 15})
    saved = base / f"{refcode}.json"
    prior = PREVIOUS / "evidence" / saved.name
    if not saved.exists() and prior.exists():
        shutil.copyfile(prior, saved)
    if not saved.exists():
        with urlopen(Request(search, headers={"User-Agent": "BlueOLED-research/2.5"}), timeout=24) as response:
            payload = json.load(response)
        write_json(saved, payload)
    result = json.loads(saved.read_text(encoding="utf-8"))
    hits = [hit for hit in result["hits"]["hits"]
            if hit["metadata"]["title"].upper() == refcode and f"{refcode}.out" in hit["files"]["entries"]]
    if len(hits) != 1:
        raise ValueError(f"Expected one matching ORCA record, found {len(hits)}")
    return hits[0]


def acquire(refcode, tier, pool):
    base = RUN / "evidence"
    source_dir = base / "logs"
    output = source_dir / f"{refcode}.out"
    row = {"id": refcode, "tier": tier}
    try:
        hit = find_record(refcode, base)
        details = hit["files"]["entries"][output.name]
        size = details["size"]
        expected = details["checksum"].split(":")[1]
        url = f"{API}/{hit['id']}/files/{output.name}/content"
        row.update(record_id=hit["id"], record_url=hit["links"]["self_html"], public_url=url,
                   bytes=size, published_md5=expected)
        prior = PREVIOUS / "evidence" / "source_files" / output.name
        if prior.exists() and prior.stat().st_size == size and md5(prior) == expected:
            output = prior
        elif not output.exists():
            staged = output.with_suffix(".out.part")
            completed = staged.stat().st_size if staged.exists() else 0
            if completed > size or completed % CHUNK and completed != size:
                raise ValueError(f"Invalid size for staged range download: {completed}")
            with staged.open("ab") as dest:
                for window in range(completed, size, CHUNK * 6):
                    segments = [(a, min(a + CHUNK, size) - 1) for a in range(window, min(window + CHUNK * 6, size), CHUNK)]
                    pending = [pool.submit(get_chunk, url, size, segment) for segment in segments]
                    for future in pending:
                        dest.write(future.result())
                dest.flush()
            if staged.stat().st_size != size or md5(staged) != expected:
                raise ValueError("Downloaded output differs from official size or MD5")
            staged.replace(output)
        if output.stat().st_size != size or md5(output) != expected:
            raise ValueError("Local output differs from official size or MD5")
        row.update(status="PASS", local_log=output.as_posix(), sha256=sha256(output))
    except (OSError, ValueError, KeyError) as exc:
        row.update(status="BLOCKED", error=str(exc))
    write_json(base / f"{refcode}.acquisition.json", row)
    print(refcode, row["status"], row.get("bytes"), row.get("error", ""), flush=True)
    return row


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra", nargs="+", metavar="REFCODE")
    args = parser.parse_args()
    (RUN / "evidence" / "logs").mkdir(parents=True, exist_ok=True)
    priority = [(refcode, tier) for tier, refs in TIERS.items() for refcode in refs]
    if args.extra:
        priority = [(refcode, 5) for refcode in args.extra]
    with ThreadPoolExecutor(max_workers=18) as chunks, ThreadPoolExecutor(max_workers=4) as files:
        pending = [files.submit(acquire, refcode, tier, chunks) for refcode, tier in priority]
        for future in as_completed(pending):
            future.result()


if __name__ == "__main__":
    main()
