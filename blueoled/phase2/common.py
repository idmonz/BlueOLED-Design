"""Retain source and Phase 1 hashes before Phase 2 reads."""

import argparse
import json
from pathlib import Path

from ..acquire import sha256, write_json
from ..experiment import load_lock

DEFAULT_RUN = Path("phase2/20261127-p2-01")
PHASE1 = (
    "data/data_manifest.json", "results/analysis_lock.json", "results/split_manifest.csv",
    "results/model_metrics.csv", "results/candidate_recovery.csv", "results/locked_predictions.csv",
    "results/development_rf_metrics.csv", "results/development_rf_predictions.csv",
    "research/first_run_report.md", "research/term_paper_draft.md",
    "presentation/OLED_PPT_design_v1.2.md", "results/run_provenance.json",
)
RAW = {
    "liverpool": Path("data/raw/liverpool/CSD_EES_DB.csv"),
    "zenodo": Path("data/raw/zenodo/Excited_states_energy.csv"),
    "psdi_v3": Path("data/raw/psdi_v3/BenchmarkSet1500.csv"),
}


def run_option(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--run", type=Path, default=DEFAULT_RUN)
    return parser


def capture(run):
    run = run.resolve()
    base = Path("phase2").resolve()
    if base not in run.parents:
        raise ValueError("Phase 2 outputs must be in a run directory below phase2/")
    run.mkdir(parents=True, exist_ok=True)
    first = json.loads(Path("results/run_provenance.json").read_text(encoding="utf-8"))
    manifest = json.loads(Path("data/data_manifest.json").read_text(encoding="utf-8"))
    paths = set(PHASE1) | set(first["file_sha256"]) | {v.as_posix() for v in RAW.values()}
    checked = {name: sha256(Path(name)) for name in sorted(paths)}
    for name, expected in first["file_sha256"].items():
        if checked[name] != expected:
            raise ValueError(f"Phase 1 provenance mismatch: {name}")
    for name, path in RAW.items():
        if checked[path.as_posix()] != manifest[name]["sha256"]:
            raise ValueError(f"Raw snapshot mismatch: {name}")
    lock = load_lock()
    snapshot = {"phase1_sha256": checked, "phase1_split_sha256": lock["split_sha256"]}
    path = run/"phase1_integrity_before.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != snapshot:
            raise ValueError("An original file changed since this Phase 2 run began")
    else:
        write_json(path, snapshot)
    return run, snapshot


def finish(run):
    run, snapshot = capture(run)
    write_json(run/"phase1_integrity_after.json", snapshot | {"unchanged": True})
    print(f"Phase 1 integrity verified: {len(snapshot['phase1_sha256'])} files")


if __name__ == "__main__":
    args = run_option(__doc__).parse_args()
    run, snapshot = capture(args.run)
    print(f"Phase 1 integrity verified: {len(snapshot['phase1_sha256'])} files; run {run.name}")
