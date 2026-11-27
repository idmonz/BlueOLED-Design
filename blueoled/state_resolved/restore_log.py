"""Restore a checksum-verified archived ORCA log into a caller-selected directory."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from .acquisition import RUN, fetch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("refcode")
    parser.add_argument("--destination",type=Path,default=Path("downloaded_logs"))
    parser.add_argument("--manifest",type=Path,default=RUN/"quantum_log_acquisition_manifest.json")
    args = parser.parse_args()
    records = {row["id"]:row for row in json.loads(args.manifest.read_text(encoding="utf-8"))}
    row = records.get(args.refcode.upper(),{})
    if not {"bytes","public_url","published_md5"}<=set(row):
        parser.exit(1,"No pinned official log record for this refcode\n")
    path = args.destination/(row["id"]+".out")
    with ThreadPoolExecutor(6) as workers:
        result = fetch(row,workers,output=path,record=False)
    if result["status"]!="ACQUIRED":
        parser.exit(1,result["reason"]+"\n")
    print(f"{path}  SHA-256 {result['sha256']}")


if __name__=="__main__":
    main()
