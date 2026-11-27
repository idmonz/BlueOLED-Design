"""Record local tool versions, source hashes, and the finalized Phase 2 outputs."""

from importlib.metadata import version
import os
from pathlib import Path
import platform
from shutil import which

from ..acquire import sha256, write_json
from .common import finish, run_option

MODULES = ("numpy", "pandas", "rdkit", "scikit-learn", "pyarrow", "pypdf", "matplotlib")
ENGINES = ("orca", "g16", "gaussian", "nwchem", "psi4")


def main():
    args = run_option(__doc__).parse_args()
    run = args.run.resolve()
    finish(run)
    code_path = Path(__file__).parent
    code = [*sorted(code_path.glob("*.py")), Path("tests/test_phase2.py")]
    paths = [file for file in run.iterdir() if file.is_file() and file.name != "run_provenance.json"]
    for folder in ("quantum_inputs", "evidence", "evidence/source_files", "evidence/liverpool_logs"):
        paths.extend(file for file in (run / folder).iterdir() if file.is_file())
    write_json(run / "run_provenance.json", {
        "run_id": run.name,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "logical_processors": os.cpu_count(),
        "packages": {name: version(name) for name in MODULES},
        "engines_found_on_path": {name: which(name) for name in ENGINES},
        "code_sha256": {file.resolve().relative_to(Path.cwd()).as_posix(): sha256(file) for file in code},
        "evidence_and_output_sha256": {file.relative_to(run).as_posix(): sha256(file) for file in sorted(paths)},
    })


if __name__ == "__main__":
    main()
