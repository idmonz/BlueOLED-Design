"""Verify PSDI public calculation outputs using bounded official byte ranges."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen

from ..acquire import sha256, write_json
from .common import capture, run_option

CHUNK = 1_500_000
NAMES = ("ASIHOZ","QIHFAQ")


def get_chunk(url, size, part):
    begin,end = part
    header = f"bytes={begin}-{end}"
    request = Request(url,headers={"Range":header,"User-Agent":"BlueOLED-research/2.0"})
    for attempt in range(3):
        try:
            with urlopen(request,timeout=18) as out:
                if out.status!=206 or out.headers.get("Content-Range")!=f"bytes {begin}-{end}/{size}":
                    raise OSError(f"Unexpected range reply for {header}")
                payload = out.read(end-begin+2)
                if len(payload)!=end-begin+1:
                    raise OSError(f"Truncated reply for {header}")
                return payload
        except OSError:
            if attempt==2:
                raise
            time.sleep(attempt+1)


def fetch(run, name):
    evidence = run/"evidence"
    local = evidence/"source_files"
    item = json.loads((evidence/f"{name}.json").read_text(encoding="utf-8"))["hits"]["hits"][0]
    record = item["id"]
    filename = name+".out"
    entry = item["files"]["entries"][filename]
    expected = entry["checksum"].split(":")[1]
    size = entry["size"]
    url = f"https://data-collections.psdi.ac.uk/api/records/{record}/files/{filename}/content"
    final = local/filename
    if not final.exists():
        part = final.with_suffix(".out.range.part")
        regions = [(start,min(start+CHUNK,size)-1) for start in range(0,size,CHUNK)]
        with ThreadPoolExecutor(5) as pool, part.open("wb") as dest:
            for index,payload in enumerate(pool.map(lambda region:get_chunk(url,size,region),regions),1):
                dest.write(payload)
                if index%15==0 or index==len(regions):
                    print(name,index,len(regions),"official ranges",flush=True)
        if part.stat().st_size!=size or md5(part)!=expected:
            raise ValueError(f"{name}: downloaded calculation differs from published size or MD5")
        part.replace(final)
    if final.stat().st_size!=size or md5(final)!=expected:
        raise ValueError(f"{name}: local calculation differs from published size or MD5")
    xyz = local/(name+".xyz")
    xyz_entry = item["files"]["entries"][xyz.name]
    if xyz.stat().st_size!=xyz_entry["size"] or md5(xyz)!=xyz_entry["checksum"].split(":")[1]:
        raise ValueError(f"{name}: optimized geometry checksum mismatch")
    return {"id":name,"record":record,"public_url":url,"output_bytes":size,"output_md5":expected,
            "output_sha256":sha256(final),"xyz_sha256":sha256(xyz),"xyz_md5":md5(xyz),"status":"PASS"}


def md5(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"md5").hexdigest()


def main():
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    with ThreadPoolExecutor(2) as pool:
        evidence = list(pool.map(lambda name:fetch(run,name),NAMES))
    write_json(run/"evidence"/"psdi_artifact_checksums.json",evidence)
    print("Public logs verified", [row["id"] for row in evidence],flush=True)


if __name__ == "__main__":
    main()
