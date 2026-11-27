"""Acquire official CSV snapshots and preserve integrity and attempt records."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def inspect_payload(path, source, transfer_bytes=None):
    size = path.stat().st_size
    expected_size = source.get("published_bytes") or transfer_bytes
    if expected_size is not None and size != expected_size:
        raise ValueError(f"Expected {expected_size} bytes, received {size}")
    with path.open("rb") as stream:
        md5 = hashlib.file_digest(stream, "md5").hexdigest()
    if source["published_md5"] and md5 != source["published_md5"]:
        raise ValueError("Published MD5 mismatch")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if len(header) != source["expected_columns"] or len(header) != len(set(header)):
            raise ValueError(f"Unexpected CSV header shape: {len(header)} columns")
        if not set(source["required_columns"]).issubset(header):
            raise ValueError("Required CSV columns absent")
        rows = 0
        for record in reader:
            if len(record) != len(header):
                raise ValueError(f"Malformed CSV record at physical line {reader.line_num}")
            rows += 1
        if rows != source["expected_rows"]:
            raise ValueError(f"Expected {source['expected_rows']} records, found {rows}")
    return {"bytes": size, "md5": md5, "sha256": sha256(path), "rows": rows, "columns": header}


def install_snapshot(staged, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(".csv.tmp")
    shutil.copyfile(staged, temp)
    temp.replace(destination)


def acquire_one(source, root, import_staged, previous):
    source_id = source["id"]
    destination = root / "raw" / source_id / source["filename"]
    staged = root / ".incoming" / f"{source_id}.payload"
    log = {"source": source, "status": "BLOCKED", "attempts": list(previous.get("attempts", []))}
    try:
        if destination.exists():
            facts = inspect_payload(destination, source)
            if previous.get("sha256") and previous["sha256"] != facts["sha256"]:
                raise ValueError("Local original differs from the recorded SHA-256")
            log.update(previous)
            log.update(facts, status="PASS", file=destination.as_posix())
            return log
        if import_staged:
            headers = staged.with_suffix(".headers").read_text(encoding="latin-1")
            responses = re.findall(r"^HTTP/\S+ (\d{3})\b", headers, flags=re.M)
            if not responses or responses[-1] != "200":
                raise ValueError(f"Staged transfer did not end with HTTP 200: {responses}")
            block = re.split(r"(?=^HTTP/)", headers, flags=re.M)[-1]
            length = re.search(r"^content-length:\s*(\d+)", block, flags=re.I | re.M)
            happened = datetime.fromtimestamp(staged.stat().st_mtime, timezone.utc).isoformat()
            facts = inspect_payload(staged, source, int(length[1]) if length else None)
            log["attempts"].append({"url": source["urls"][0], "http": responses, "utc": happened,
                                    "client": "curl.exe", "result": "validated"})
        else:
            for url in source["urls"]:
                for attempt in range(1, 3):
                    observation = {"url": url, "attempt": attempt, "utc": datetime.now(timezone.utc).isoformat()}
                    try:
                        request = Request(url, headers={"User-Agent": "BlueOLED-research/1.0"})
                        with urlopen(request, timeout=25) as response, staged.open("wb") as target:
                            observation["http"] = response.status
                            observation["final_host"] = urlsplit(response.url).hostname
                            length = response.headers.get("Content-Length")
                            total = 0
                            while chunk := response.read(1 << 20):
                                total += len(chunk)
                                if total > 30_000_000:
                                    raise ValueError("CSV response exceeded 30 MB")
                                target.write(chunk)
                        facts = inspect_payload(staged, source, int(length) if length else None)
                        observation["result"] = "validated"
                        log["attempts"].append(observation)
                        break
                    except (OSError, ValueError, csv.Error) as error:
                        observation.update(result="failed", error=type(error).__name__)
                        if isinstance(error, HTTPError):
                            observation["http"] = error.code
                        elif isinstance(error, ValueError):
                            observation["detail"] = str(error)
                        log["attempts"].append(observation)
                        if attempt == 1:
                            time.sleep(1)
                else:
                    continue
                break
            else:
                return log
        install_snapshot(staged, destination)
        log.update(facts, status="PASS", file=destination.as_posix(),
                   acquired_utc=log["attempts"][-1]["utc"])
    except (OSError, ValueError, csv.Error) as error:
        log.update(error=str(error), status="FAIL" if isinstance(error, ValueError) else "BLOCKED")
    return log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="Validate curl downloads already in data/.incoming")
    args = parser.parse_args()
    root = Path("data")
    (root / ".incoming").mkdir(parents=True, exist_ok=True)
    manifest = root / "data_manifest.json"
    sources = json.loads(Path("config/sources.json").read_text(encoding="utf-8"))
    previous = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(
            lambda source: acquire_one(source, root, args.staged, previous.get(source["id"], {})),
            sources,
        ))
    write_json(manifest, {result["source"]["id"]: result for result in results})
    for result in results:
        print(result["source"]["id"], result["status"], result.get("rows"), result.get("sha256"))
    return 0 if all(result["status"] == "PASS" for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
