"""Index public PSDI log records for the indirect cross-signal cohort."""

from concurrent.futures import ThreadPoolExecutor
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

from .acquire_logs import API, RUN
from .diagnostic import NEAR, SWAP


def lookup(indexed_group):
    index, group = indexed_group
    ids = group["id"].tolist()
    url = API + "?" + urlencode({"q": "metadata.title:("+" OR ".join(ids)+")", "size": len(ids)})
    try:
        with urlopen(Request(url, headers={"User-Agent": "BlueOLED-research/2.5"}), timeout=22) as stream:
            response = json.load(stream)
        (RUN/"evidence"/f"cross_catalog_batch_{index:02d}.json").write_text(
            json.dumps(response, ensure_ascii=False), encoding="utf-8")
        matches = {}
        for hit in response["hits"]["hits"]:
            refcode = hit["metadata"]["title"].upper()
            entry = hit["files"]["entries"].get(refcode+".out")
            if refcode in ids and entry:
                matches.setdefault(refcode, []).append((hit, entry))
        error = ""
    except (OSError, KeyError, ValueError) as exc:
        matches, error = {}, str(exc)
    rows = []
    for row in group.itertuples(index=False):
        candidates = matches.get(row.id, [])
        entry = {"id": row.id, "indirect_status": row.status, "lookup_batch": index}
        if len(candidates) == 1:
            hit, details = candidates[0]
            entry.update(status="RECORD_FOUND", record_id=hit["id"], record_url=hit["links"]["self_html"],
                         bytes=details["size"], published_checksum=details["checksum"])
        else:
            entry.update(status="METADATA_UNRESOLVED", error=error or f"Expected one result, got {len(candidates)}")
        rows.append(entry)
    return rows


def main():
    diagnostic = pd.read_csv(RUN/"state_alignment_diagnostic.csv")
    target = diagnostic.loc[diagnostic.status.isin((SWAP, NEAR)), ["id", "status"]].sort_values("id")
    blocks = [target.iloc[start:start+30] for start in range(0, len(target), 30)]
    with ThreadPoolExecutor(4) as pool:
        batches = list(pool.map(lookup, enumerate(blocks, 1)))
    results = pd.DataFrame([row for batch in batches for row in batch]).sort_values("id")
    results.to_csv(RUN/"psdi_cross_log_catalog.csv", index=False)
    print(results.status.value_counts().to_dict(), "published log bytes", int(results["bytes"].sum()), flush=True)


if __name__ == "__main__":
    main()
