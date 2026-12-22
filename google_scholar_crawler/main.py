import json
import os
from datetime import datetime, timezone
from pathlib import Path

from scholarly import scholarly


def main():
    scholar_id = os.environ["GOOGLE_SCHOLAR_ID"].strip()
    if not scholar_id:
        raise ValueError("GOOGLE_SCHOLAR_ID is empty")

    author = scholarly.search_author_id(scholar_id)
    scholarly.fill(author, sections=["basics", "indices", "counts", "publications"])
    citations = author.get("citedby")
    if not isinstance(citations, int) or citations < 0 or not author.get("publications"):
        raise ValueError("Incomplete Google Scholar profile, refusing to publish")

    author["updated"] = datetime.now(timezone.utc).isoformat()
    author["publications"] = {p["author_pub_id"]: p for p in author["publications"]}
    badge = {"schemaVersion": 1, "label": "citations", "message": str(citations)}

    results = Path("results")
    results.mkdir(exist_ok=True)
    for name, data in [("gs_data.json", author), ("google_scholar_citations.json", badge)]:
        (results / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"Fetched {citations} citations across {len(author['publications'])} publications.")


if __name__ == "__main__":
    main()
