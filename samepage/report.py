"""Group findings into issues a reader can judge, and write the site's data file."""

import json
from pathlib import Path

from samepage.compare import Finding, compare
from samepage.extract import Page

# The clearest kind of mismatch comes first on the site.
ORDER = ["changed", "date_format", "missing_in_spanish", "only_in_spanish"]
REVIEWS = Path("data/reviews.json")


def issue_id(finding: Finding) -> str:
    side = finding.english or finding.spanish
    return "-".join([finding.slug, finding.type, finding.kind, side["value"]]).replace(" ", "_")


def group(findings: list[Finding]) -> list[dict]:
    """Findings of one type in one paragraph are one issue, not several."""
    issues: dict[tuple, dict] = {}
    for f in findings:
        side = f.english or f.spanish
        key = (f.slug, f.type, side["context"])
        issue = issues.setdefault(
            key,
            {
                "id": issue_id(f),
                "slug": f.slug,
                "type": f.type,
                "kinds": [],
                "english": None,
                "spanish": None,
                "beside": f.beside,
            },
        )
        if f.kind not in issue["kinds"]:
            issue["kinds"].append(f.kind)
        for name in ("english", "spanish"):
            found = getattr(f, name)
            if found is None:
                continue
            if issue[name] is None:
                issue[name] = {"section": found["section"], "context": found["context"], "raws": []}
            issue[name]["raws"].append(found["raw"])
    return list(issues.values())


def build(snapshots: list[dict], reviews: dict[str, str]) -> dict:
    pages, issues = [], []
    for snap in snapshots:
        en, es = Page.from_dict(snap["en"]["page"]), Page.from_dict(snap["es"]["page"])
        found = group(compare(snap["slug"], en, es))
        for issue in found:
            issue["review"] = reviews.get(issue["id"])
        issues += found
        pages.append(
            {
                "slug": snap["slug"],
                "title": en.title,
                "title_es": es.title,
                "url_en": snap["en"]["url"],
                "url_es": snap["es"]["url"],
                "reviewed_en": en.reviewed,
                "reviewed_es": es.reviewed,
                "fetched_at": snap["fetched_at"],
                "issues": len(found),
            }
        )
    issues.sort(key=lambda issue: ORDER.index(issue["type"]))
    return {
        "checked_at": max((p["fetched_at"] for p in pages), default=None),
        "pages": pages,
        "issues": issues,
    }


def load_reviews(path: Path = REVIEWS) -> dict[str, str]:
    return json.loads(path.read_text()) if path.exists() else {}
