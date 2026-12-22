import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from scholarly.author_parser import AuthorParser


class ScholarPages:
    """Use scholarly's parser without its unbounded retries on HTTP 403."""

    def _get_soup(self, path):
        response = requests.get(
            "https://scholar.google.com" + path,
            headers={"User-Agent": "ZewenChenHomepage/1.0 (+https://zwchen.top/)"},
            timeout=(15, 30),
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text.replace("\xa0", " "), "html.parser")
        if not soup.select_one("#gsc_a_b"):
            raise ValueError("Google Scholar did not return a publication list")
        return soup


def main():
    scholar_id = os.environ["GOOGLE_SCHOLAR_ID"].strip()
    if not scholar_id:
        raise ValueError("GOOGLE_SCHOLAR_ID is empty")

    # Parse all sections from the same page, fetching more only for pagination.
    parser = AuthorParser(ScholarPages())
    author = parser.get_author(scholar_id)
    parser.fill(author, sections=["basics", "indices", "counts", "publications"])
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
