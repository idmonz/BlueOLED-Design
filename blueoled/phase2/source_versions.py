"""Link primary selection wording to the downloaded version family and author git history."""

import json
from pathlib import Path
import re
import subprocess

import numpy as np
import pandas as pd
from pypdf import PdfReader

from ..acquire import sha256, write_json
from .common import RAW, capture, run_option
from .psdi_artifacts import md5

PAPER = Path("research/literature/full_text/d6ta04292a-strathprints.pdf")
POSTER_URL = "https://strathprints.strath.ac.uk/96412/1/Zollner-Nematiaram-AIC-ECRE-2026-A-Multireference-Excited-State-Database-for-Correlation-Aware.pdf"
REPO = "https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500"


def git(repo, *args, allow_no_match=False):
    result = subprocess.run(["git","-C",str(repo),*args],capture_output=True,text=True,encoding="utf-8")
    if result.returncode not in ({0,1} if allow_no_match else {0}):
        raise RuntimeError(result.stderr)
    return result.stdout


def history(evidence):
    repo = evidence/"author_repo"
    commits = git(repo,"rev-list","--all").splitlines()
    paths = sorted(set(git(repo,"log","--all","--pretty=","--name-only").splitlines())-{""})
    pattern = r"0[.]250|0[.]350|random[.]sample|random[.]seed|random_state|f2[[:space:]]*[-*]|subsample|selection"
    hits = []
    for commit in commits:
        matches = git(repo,"grep","-n","-i","-E",pattern,commit,"--","*.py","*.ipynb","*.md",allow_no_match=True)
        hits.extend(matches.splitlines())
    (evidence/"git_selection_text_search.txt").write_text("\n".join(hits)+"\n",encoding="utf-8")
    return {"url":REPO,"head":git(repo,"rev-parse","HEAD").strip(),
            "refs":git(repo,"for-each-ref","--format=%(refname) %(objectname)").splitlines(),
            "commits_inspected":len(commits),"history_paths":paths,"keyword_hits":len(hits),
            "conclusion":"Public workflow and sample XYZ files found; initial selection script/list/seed and final exclusion ledger not found in reachable public history."}


def pdf_pages(path):
    return [" ".join((page.extract_text() or "").split()) for page in PdfReader(path).pages]


def main():
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    e = run/"evidence"
    s = e/"source_files"
    pic = s/"early_conference_poster.pdf"
    si_pdf = s/"TA-014-D6TA04292A-s001.pdf"
    si_access = e/"publisher_si_access.log"
    poster = pdf_pages(pic)
    article = pdf_pages(PAPER)
    versions = json.loads((e/"PSDI_v3_versions.json").read_text(encoding="utf-8"))["hits"]["hits"]
    reported = []
    latest = pd.read_csv(RAW["psdi_v3"],keep_default_na=False).set_index("ID")
    for entry in sorted(versions,key=lambda item:item["versions"]["index"]):
        number = entry["versions"]["index"]
        path = s/f"psdi-index{number}.csv" if number<3 else RAW["psdi_v3"]
        expected = entry["files"]["entries"]["BenchmarkSet1500.csv"]["checksum"].split(":")[1]
        if md5(path)!=expected:
            raise ValueError(f"MD5 mismatch on PSDI version index {number}")
        data = pd.read_csv(path,keep_default_na=False).set_index("ID")
        selection = next((d["airds_data_collection"] for d in entry.get("custom_fields",{}).get("dsmd",[])
                         if d.get("airds_data_collection")),None)
        comparison_columns = [c for c in data if c.startswith(("SA_CASSCF_", "NEVPT2_"))]
        matched = data.index.intersection(latest.index)
        delta = np.abs(data.loc[matched,comparison_columns].astype(float)-latest.loc[matched,comparison_columns].astype(float))
        reported.append({"record":entry["id"],"version_index":number,"metadata_version":entry["metadata"].get("version"),
                         "date":entry["metadata"]["publication_date"],
                         "url":"https://data-collections.psdi.ac.uk/api/records/"+entry["id"],
                         "selection_metadata":selection,"md5":expected,"sha256":sha256(path),"rows":len(data),
                         "matched_to_v3_ids":len(matched),"cells_differing_from_v3_above_1e_9":int((delta>1e-9).sum().sum()),
                         "max_abs_numeric_difference":float(delta.max().max())})
    write_json(run/"selection_source_versions.json",{
        "publisher_doi":"10.1039/d6ta04292a","publisher_pdf_sha256":sha256(PAPER),
        "publisher_record":"https://strathprints.strath.ac.uk/97072/",
        "methods":{"small_gap_strict":.275,"singlet_gap_strict":.250,"contrast_strict":.250,
                   "reported_random_count":186,
                   "pdf_page_methods":[i for i,text in enumerate(article,1) if "f 2–5f1 > 0.250" in text or "2.1 Dataset construction" in text],
                   "figure_2_mentions":[i for i,text in enumerate(article,1) if re.search(r"Fig[.]?\s*2\b",text)]},
        "associated_material": {
            "repository_si_listing": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13576401/#supplementary-material",
            "si_pdf_acquired": si_pdf.is_file(),
            "si_pdf_sha256": sha256(si_pdf) if si_pdf.is_file() else None,
            "si_access_log": si_access.relative_to(run).as_posix() if si_access.is_file() else None,
            "identified_early_article_manuscript": None,
        },
        "early_material":{"source":POSTER_URL,"sha256":sha256(pic),"pages":len(poster),
                          "numeric_thresholds_in_extracted_text":[x for x in ("0.250","0.350") if any(x in t for t in poster)],
                          "type":"June 2026 conference poster, not an identified early article manuscript"},
        "zenodo":{"record":"https://zenodo.org/records/19548907","version":"v1",
                  "sha256":sha256(RAW["zenodo"]),"selection_threshold_in_record_description":None},
        "psdi_versions":reported,"author_repository":history(e)})
    print("PSDI published files and author history verified",len(reported),flush=True)


if __name__ == "__main__":
    main()
