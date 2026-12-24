"""Command line: ``scan`` downloads pages, ``build`` writes the site data, ``measure`` scores it."""

import argparse
import json
from pathlib import Path

from samepage import fetch, measure, report
from samepage.extract import extract

SNAPSHOTS = Path("data/snapshots")
SITE_DATA = Path("site/data.json")
SCORE = Path("site/score.json")


def load_snapshots() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(SNAPSHOTS.glob("*.json"))]


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def scan(refresh: bool) -> None:
    failed = []
    for slug in Path("data/pages.txt").read_text().split():
        try:
            pair = fetch.fetch_pair(slug, refresh=refresh)
        except fetch.FetchError as error:
            failed.append(slug)
            print(f"failed   {error}")
            continue
        if pair is None:
            print(f"skipped  {slug}: no Spanish version")
            continue
        snapshot = {"slug": slug, "fetched_at": pair["fetched_at"]}
        for language in ("en", "es"):
            page = extract(pair[language]["html"])
            snapshot[language] = {"url": pair[language]["url"], "page": page.to_dict()}
        write_json(SNAPSHOTS / f"{slug}.json", snapshot)
        print(f"saved    {slug}")
    if failed:
        raise SystemExit(f"{len(failed)} pages failed: {', '.join(failed)}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="samepage", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("scan", help="download page pairs and save their text")
    scan_parser.add_argument("--refresh", action="store_true", help="ignore the local cache")
    commands.add_parser("build", help="compare the saved pages and write site/data.json")
    commands.add_parser("measure", help="plant mistakes and count how many are caught")
    args = parser.parse_args(argv)

    if args.command == "scan":
        scan(args.refresh)
    elif args.command == "build":
        data = report.build(load_snapshots(), report.load_reviews())
        write_json(SITE_DATA, data)
        print(f"{len(data['pages'])} page pairs, {len(data['issues'])} possible mismatches")
    else:
        score = measure.run(load_snapshots())
        write_json(SCORE, score)
        print(json.dumps(score, indent=1))


if __name__ == "__main__":
    main()
