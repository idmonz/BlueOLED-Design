"""Retrieve only named Gaussian log members from Liverpool's public archive."""

import io
import json
from pathlib import PurePosixPath
import re
from urllib.request import Request, urlopen
import zipfile

from ..acquire import sha256, write_json
from .common import capture, run_option

NAMES = ("ASIHOZ","QIHFAQ","GITWEO","MUKJOR","VUYYIA")


class RangeFile(io.RawIOBase):
    """Seekable read-only HTTP byte view with response identity and range checks."""

    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.position = 0
        self.bytes_read = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=io.SEEK_SET):
        starts = {io.SEEK_SET:0, io.SEEK_CUR:self.position, io.SEEK_END:self.size}
        new = starts[whence]+offset
        if new < 0:
            raise ValueError("Negative archive offset")
        self.position = new
        return new

    def read(self, size=-1):
        length = max(0,min(size if size>=0 else self.size,self.size-self.position))
        chunks = []
        while length:
            n = min(length,4_000_000)
            a,b = self.position,self.position+n-1
            request = Request(self.url,headers={"Range":f"bytes={a}-{b}","User-Agent":"BlueOLED-research/2.0"})
            with urlopen(request,timeout=22) as response:
                if response.status!=206 or response.headers.get("Content-Range")!=f"bytes {a}-{b}/{self.size}":
                    raise OSError("Server did not return exactly the requested archive range")
                data = response.read(n+1)
                if len(data)!=n:
                    raise OSError("Truncated archive range")
            chunks.append(data)
            self.position+=n
            self.bytes_read+=n
            length-=n
        return b"".join(chunks)


def archive(run):
    evidence = run/"evidence"
    meta = json.loads((evidence/"liverpool_archive.json").read_text(encoding="utf-8"))
    size = int(meta["content_range"].rsplit("/",1)[1])
    download_path = evidence/"liverpool_logs"
    download_path.mkdir(exist_ok=True)
    source = RangeFile(meta["archive_url"],size)
    retrieved = {}
    with zipfile.ZipFile(source) as z:
        listing = z.infolist()
        for name in NAMES:
            pattern = re.compile(rf"^(?:CCDC_)?{name}(?:[^A-Z0-9]|$)",re.I)
            choices = [entry for entry in listing if pattern.search(PurePosixPath(entry.filename).name)
                       and PurePosixPath(entry.filename).suffix.lower() in {".log",".out",".gjf"}]
            evidence_rows = []
            for serial,entry in enumerate(choices,1):
                if entry.file_size>10_000_000:
                    evidence_rows.append({"member":entry.filename,"status":"OVERSIZE"})
                    continue
                local = download_path/f"{name}-{serial}{PurePosixPath(entry.filename).suffix}"
                local.write_bytes(z.read(entry))
                evidence_rows.append({"member":entry.filename,"file":local.name,"size":entry.file_size,
                                      "crc32":hex(entry.CRC),"sha256":sha256(local),"status":"PASS"})
            retrieved[name] = evidence_rows
            print(name, [row["member"] for row in evidence_rows],flush=True)
    write_json(evidence/"liverpool_log_inventory.json", {
        "url":meta["archive_url"],"archive_size":size,"bytes_fetched":source.bytes_read,
        "archive_members":len(listing),"requested_members":retrieved})
    print("Archive range bytes",source.bytes_read,flush=True)


if __name__ == "__main__":
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    archive(run)
