"""Verify a curated literature shortlist against Crossref and inspect core public texts."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import unescape
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

import pandas as pd

from .acquire import sha256, write_json


ROOT = Path("research/literature")
WIKI = Path("wiki")
CROSSREF = "https://api.crossref.org/works/"
PMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
TOPICS = {
    "tadf": "TADF / RISC fundamentals", "blue_mr": "Blue OLED and MR-TADF",
    "stability": "Efficiency roll-off and stability", "quantum": "Quantum methods and gap benchmarks",
    "data": "Organic semiconductor datasets", "ml": "Molecular ML and inverse design",
    "validation": "Molecular representation and validation",
}


def fetch(url):
    for delay in (0.0, 1.5):
        time.sleep(delay)
        try:
            headers = {"User-Agent": "BlueOLED-research/1.0", "Accept": "application/json,text/xml,text/html,*/*"}
            with urlopen(Request(url, headers=headers), timeout=18) as response:
                return response.read()
        except HTTPError as error:
            if error.code in {400, 401, 403, 404} or delay:
                raise
        except TimeoutError:
            if delay:
                raise
    raise RuntimeError("No network response")


def clean(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text or "")).split())


def crossref(item):
    doi = item["doi"]
    source = CROSSREF + quote(doi, safe="/")
    base = dict(item, metadata_url=source, doi_url="https://doi.org/" + doi)
    try:
        data = json.loads(fetch(source))["message"]
        title = clean(data["title"][0])
        journal = data["container-title"][0]
        authors = "; ".join(" ".join(filter(None, [name.get("given"), name.get("family"), name.get("name")]))
                            for name in data["author"])
        year = data["published"]["date-parts"][0][0]
        if data["DOI"].lower() != doi or data.get("type") != "journal-article":
            raise ValueError(f"Unexpected DOI or work type ({data.get('DOI')}, {data.get('type')})")
        abstract = clean(data.get("abstract"))
        return dict(base, title=title, journal=journal, authors=authors, year=year,
                    status="ABSTRACT_TEXT_AVAILABLE" if abstract else "METADATA_VERIFIED", abstract=abstract,
                    publisher=data.get("publisher"), text_links=data.get("link", []))
    except (OSError, KeyError, ValueError, IndexError, RuntimeError) as error:
        return dict(base, status="BLOCKED", error=str(error))


def public_core_text(item):
    doi = item["doi"]
    query = urlencode({"query": f'DOI:"{doi}"', "format": "json", "resultType": "core"})
    api = PMC + "search?" + query
    base = {"doi": doi, "europe_pmc_search": api, "status": "NO_PUBLIC_JATS_VERIFIED"}
    try:
        rows = json.loads(fetch(api))["resultList"]["result"]
        exact = [row for row in rows if row.get("doi", "").lower() == doi]
        if not exact:
            return base
        record = max(exact, key=lambda row: bool(row.get("pmcid")) + (row.get("isOpenAccess") == "Y"))
        abstract = clean(record.get("abstractText"))
        base.update(abstract=abstract, pmcid=record.get("pmcid"), oa=record.get("isOpenAccess"))
        if record.get("isOpenAccess") != "Y" or not record.get("pmcid"):
            return base
        article_code = record["pmcid"]
        full_url = f"{PMC}{article_code}/fullTextXML"
        xml = fetch(full_url)
        tree = ET.fromstring(xml)
        body = tree.find("body")
        if body is None or len("".join(body.itertext())) < 1500:
            return dict(base, status="NO_SUBSTANTIVE_BODY", full_url=full_url)
        doi_ids = {node.text.strip().lower() for node in tree.findall(".//article-id[@pub-id-type='doi']")
                   if node.text}
        if doi not in doi_ids:
            raise ValueError("JATS identity does not match requested DOI")
        path = ROOT / "full_text" / f"{article_code}.xml"
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(xml)
        figures = [node.get("id") or "" for node in body.iter("fig")]
        tables = [node.get("id") or "" for node in body.iter("table-wrap")]
        supplement = [node.get("id") or "" for node in tree.iter("supplementary-material")]
        return dict(base, status="OA_FULL_TEXT_SAVED", full_url=full_url, file=path.as_posix(),
                    sha256=sha256(path), figures=figures, tables=tables, supplement_links=supplement,
                    section_titles=[clean("".join(node.itertext())) for node in body.findall(".//sec/title")])
    except (OSError, ValueError, KeyError, ET.ParseError, RuntimeError) as error:
        return dict(base, status="ACCESS_ERROR", error=str(error))


def select(verified, config):
    accepted, selected_dois = [], set()

    def add(row):
        if row["doi"] not in selected_dois:
            accepted.append(row)
            selected_dois.add(row["doi"])

    for row in verified:
        if row["master"]:
            add(row)
    for topic, minimum in config["topic_minimums"].items():
        position = sum(item["topic"] == topic for item in accepted)
        for row in verified:
            if position >= minimum:
                break
            if row["topic"] == topic and row["doi"] not in selected_dois:
                add(row)
                position += 1
    for row in verified:
        if len(accepted) == config["target"]:
            break
        add(row)
    return accepted


def export(rows, core_by_doi):
    pages = WIKI / "papers"
    pages.mkdir(parents=True, exist_ok=True)
    columns = ["id", "doi", "title", "authors", "journal", "year", "topic", "master", "core",
               "metadata_status", "source_review_scope", "full_text_url", "local_full_text",
               "supplement_status", "metadata_url", "doi_url"]
    matrix = []
    for positional_id, record in enumerate(rows, 1):
        paper_id = f"P{positional_id:02d}"
        evidence = core_by_doi.get(record["doi"], {})
        full = evidence.get("status") == "OA_FULL_TEXT_SAVED"
        abstract = record["abstract"] or evidence.get("abstract")
        scope = "OA_TEXT_OBTAINED_REVIEW_PENDING" if full else ("ABSTRACT_TEXT_AVAILABLE" if abstract else "METADATA_ONLY")
        supplement_status = "LINKS_PRESENT_UNREVIEWED" if evidence.get("supplement_links") else "NOT_VERIFIED"
        row = dict(record, id=paper_id, topic=TOPICS[record["topic"]], metadata_status="VERIFIED",
                   source_review_scope=scope, full_text_url=evidence.get("full_url", ""),
                   local_full_text=evidence.get("file", ""), supplement_status=supplement_status)
        matrix.append({key: row.get(key, "") for key in columns})
        paper = [
            f"# {paper_id} {record['title']}", "",
            f"{record['authors']} · {record['journal']} · {record['year']}", "",
            f"[DOI record]({record['doi_url']}) · [Crossref metadata]({record['metadata_url']})", "",
            f"- 주제는 {TOPICS[record['topic']]}이다.",
            f"- 확인 상태는 {scope}이며 보충자료는 {supplement_status} 상태다.",
            "- 연구자 직접 확인은 아직 기록되지 않았다.",
        ]
        if full:
            paper.extend(["", f"[공개 원문 XML]({evidence['full_url']})",
                          "", "원문 구조에는 " + ", ".join(evidence["section_titles"][:12]) + " 등이 있다."])
        (pages/f"{paper_id}.md").write_text("\n".join(paper) + "\n", encoding="utf-8")
    pd.DataFrame(matrix, columns=columns).to_csv(ROOT / "literature_matrix.csv", index=False)
    index = ["# 논문 및 근거", "", "DOI와 서지정보는 Crossref에서 검증했다. 열람 범위와 보충자료 상태는 문헌 목록에 기록했다.", ""]
    index += [f"- [{row['id']} {row['title']}]({row['id']}.md)" for row in matrix]
    (pages/"index.md").write_text("\n".join(index)+"\n", encoding="utf-8")
    return matrix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    config = json.loads(Path("config/literature.json").read_text(encoding="utf-8"))
    path = ROOT/"crossref_verification.json"
    if path.exists() and not args.refresh:
        records = json.loads(path.read_text(encoding="utf-8"))["records"]
    else:
        with ThreadPoolExecutor(5) as pool:
            records = list(pool.map(crossref, config["candidates"]))
        write_json(path, {"verified_utc": datetime.now(timezone.utc).isoformat(), "records": records})
    verified = [row for row in records if row["status"] != "BLOCKED"]
    selected = select(verified, config)
    core = [row for row in selected if row["core"]]
    print(f"Crossref verified {len(verified)}/{len(records)}. Selected {len(selected)}, core {len(core)}.", flush=True)
    core_path = ROOT/"core_text_access.json"
    if core_path.exists() and not args.refresh:
        full_text = json.loads(core_path.read_text(encoding="utf-8"))
    else:
        with ThreadPoolExecutor(5) as pool:
            full_text = list(pool.map(public_core_text, core))
        write_json(core_path, full_text)
    matrix = export(selected, {row["doi"]: row for row in full_text})
    print("coverage", dict(Counter(item["source_review_scope"] for item in matrix)), flush=True)
    print("access", dict(Counter(row["status"] for row in full_text)), flush=True)
    return 0 if len(selected) >= config["target"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
