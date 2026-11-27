"""Verify prior runs unchanged and hash the isolated alignment run."""

import json
from pathlib import Path
import platform

from ..acquire import sha256, write_json
from .acquire_logs import PREVIOUS, RUN
from .log_audit import portable_path


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_previous():
    p1 = read(PREVIOUS/"phase1_integrity_after.json")["phase1_sha256"]
    p2_manifest = PREVIOUS/"run_provenance.json"
    p2 = read(p2_manifest)
    checks = {
        "phase1": {portable_path(name): digest for name, digest in p1.items()},
        "phase2_code": {portable_path(name): digest for name, digest in p2["code_sha256"].items()},
        "phase2_evidence": {PREVIOUS/portable_path(name): digest for name, digest in p2["evidence_and_output_sha256"].items()},
    }
    counts = {}
    for key, collection in checks.items():
        for path, expected in collection.items():
            if sha256(path) != expected:
                raise ValueError(f"Protected evidence changed: {path}")
        counts[key] = len(collection)
    return {"unchanged": True, "counts": counts, "phase2_manifest_sha256": sha256(p2_manifest)}


def main():
    unchanged = verify_previous()
    write_json(RUN/"prior_integrity.json", unchanged)
    output = {}
    for path in sorted(RUN.rglob("*")):
        if path.is_file() and path.name != "run_provenance.json" and not path.name.endswith(".part"):
            output[path.relative_to(RUN).as_posix()] = sha256(path)
    source = sorted(Path(__file__).parent.glob("*.py"))
    source.append(Path("tests/test_state_alignment.py"))
    write_json(RUN/"run_provenance.json", {
        "previous": unchanged, "run_id": RUN.name, "python": platform.python_version(),
        "platform": platform.platform(), "code_sha256": {path.relative_to(Path.cwd()).as_posix()
                  if path.is_absolute() else path.as_posix(): sha256(path) for path in source},
        "evidence_and_output_sha256": output,
    })
    print(unchanged["counts"], "new hashed artifacts", len(output), flush=True)


if __name__ == "__main__":
    main()
