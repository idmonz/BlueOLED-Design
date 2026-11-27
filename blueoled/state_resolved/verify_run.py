"""Check that earlier archives were preserved and hash the current run."""

import json
from pathlib import Path
import platform

from ..acquire import sha256, write_json
from ..state_alignment.verify_run import verify_previous
from .acquisition import EARLIER, RUN
from .state_resolved_parser import portable_path


def main():
    earlier = verify_previous()
    previous_file = EARLIER/"run_provenance.json"
    previous = json.loads(previous_file.read_text(encoding="utf-8"))
    paths = {portable_path(key):value for key,value in previous["code_sha256"].items()}
    paths.update({EARLIER/portable_path(key):value for key,value in previous["evidence_and_output_sha256"].items()})
    for path,expected in paths.items():
        if sha256(path)!=expected:
            raise ValueError(f"Phase 2.5 evidence changed: {path}")
    write_json(RUN/"prior_integrity.json",{
        **earlier,"phase25_code":len(previous["code_sha256"]),
        "phase25_evidence":len(previous["evidence_and_output_sha256"]),
        "phase25_manifest_sha256":sha256(previous_file)})
    code = [*Path("blueoled/state_resolved").glob("*.py"),*Path("tests/state_parser_tests").glob("*.py")]
    code.append(Path("tests/test_phase26.py"))
    archives = json.loads((RUN/"quantum_log_acquisition_manifest.json").read_text(encoding="utf-8"))
    outputs = [p for p in RUN.iterdir() if p.is_file() and p.name!="run_provenance.json"
               and not p.name.startswith("author_inquiry_draft") and
               (p.suffix in (".csv",".json",".parquet",".md") or p.name=="validation.log")]
    outputs.extend(p for p in (RUN/"evidence").glob("*.json") if not p.name.endswith(".download.json"))
    for archive in archives:
        if archive["status"]!="ACQUIRED":
            continue
        path = portable_path(archive["local_log"])
        if sha256(path)!=archive["sha256"]:
            raise ValueError(f"Archived source changed: {archive['id']}")
        if path.is_relative_to(RUN):
            outputs.extend([path,RUN/"evidence"/f"{archive['id']}.download.json"])
    engine = json.loads((RUN/"independent_reference_calculation_manifest.json").read_text(encoding="utf-8"))
    outputs.extend(RUN/row["path"] for row in engine["pyscf_run_artifacts"].values() if row["status"]!="RUNNING")
    outputs = sorted(set(outputs))
    write_json(RUN/"run_provenance.json",{
        "run_id":RUN.name,"python":platform.python_version(),"platform":platform.platform(),
        "code_sha256":{p.as_posix():sha256(p) for p in sorted(code)},
        "evidence_and_output_sha256":{p.relative_to(RUN).as_posix():sha256(p) for p in outputs}})
    print("Phase 1/2/2.5 archive preserved.",len(paths),"Phase 2.5 entries;",len(outputs),"current artifacts.",flush=True)


if __name__=="__main__":
    main()
