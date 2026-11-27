"""Bind section-level reading notes to verified local articles and the literature matrix."""

import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pandas as pd
from pypdf import PdfReader

from .acquire import sha256, write_json
from .literature import ROOT, WIKI


def identify(path, doi):
    if path.suffix == ".xml":
        root = ET.parse(path).getroot()
        article = root.find("./front/article-meta")
        if article is None or root.find("body") is None:
            raise ValueError(f"Missing JATS front or body: {path}")
        observed = [node.text.strip().lower() for node in article.findall("article-id[@pub-id-type='doi']")
                    if node.text]
        if doi not in observed:
            raise ValueError(f"JATS does not contain requested DOI: {path}")
        return {"format": "JATS", "figure_count": len(list(root.find("body").iter("fig"))),
                "table_count": len(list(root.find("body").iter("table-wrap")))}
    reader = PdfReader(path)
    first_pages = "".join(page.extract_text() or "" for page in reader.pages[:2]).lower()
    if doi not in re.sub(r"\s+", "", first_pages):
        raise ValueError(f"PDF does not contain requested DOI on its front pages: {path}")
    return {"format": "PDF", "page_count": len(reader.pages)}


def main():
    items = json.loads(Path("config/core_review.json").read_text(encoding="utf-8"))
    matrix_path = ROOT/"literature_matrix.csv"
    matrix = pd.read_csv(matrix_path, dtype=str, keep_default_na=False)
    review_dir = ROOT/"full_text"
    verified = []
    big_notes = ["# 핵심 논문 10편의 방법·그림·표 검토", "",
                 "열람한 구간과 보충자료 상태를 항목마다 표시했다. 연구자의 직접 검토는 별도로 기록한다."]
    for record in items:
        path = review_dir/record["file"]
        part = path.with_suffix(path.suffix + ".part")
        if not path.exists() and part.exists():
            # Confirm the whole response parses before advancing it to the final file.
            ET.parse(part)
            part.replace(path)
        doi = record["doi"]
        attributes = identify(path, doi)
        match = matrix.index[matrix["doi"].eq(doi)]
        if len(match) != 1:
            raise ValueError(f"Missing or duplicate DOI in matrix: {doi}")
        index = match[0]
        matrix.loc[index, ["source_review_scope", "full_text_url", "local_full_text", "supplement_status"]] = [
            "FULL_TEXT_SELECTED_SECTIONS_REVIEWED", record["source"], path.as_posix(), record["supplement"]
        ]
        short_id = matrix.at[index, "id"]
        title = matrix.at[index, "title"]
        verified.append(dict(record, **attributes, paper_id=short_id, sha256=sha256(path)))
        notes = [
            "", f"## {short_id} {title}", "",
            f"- 확인 구간은 {record['sections']}이다.",
            f"- 연구에 반영할 내용은 다음과 같다. {record['note']}",
            f"- 보충자료 상태는 다음과 같다. {record['supplement']}",
            f"- [원문]({record['source']})",
        ]
        big_notes.extend(notes)
        paper_path = WIKI/"papers"/f"{short_id}.md"
        current = paper_path.read_text(encoding="utf-8").split("\n## 원문 검토")[0]
        current = re.sub(r"^- 확인 상태는 .*", "- 확인 상태는 원문 지정 구간 검토다.", current, flags=re.M)
        paper_path.write_text(current.rstrip() + "\n\n## 원문 검토\n" + "\n".join(notes[3:]) + "\n", encoding="utf-8")
    matrix.to_csv(matrix_path, index=False)
    (ROOT/"core_reading_notes.md").write_text("\n".join(big_notes) + "\n", encoding="utf-8")
    write_json(ROOT/"core_reading_evidence.json", verified)
    print("verified local core texts", len(verified))
    print(matrix["source_review_scope"].value_counts().to_dict())


if __name__ == "__main__":
    main()
