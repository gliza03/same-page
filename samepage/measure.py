"""Plant mistakes in real Spanish pages and count how many the checker notices.

The planting code does not use the checker's own fact patterns. It changes any
number in the text, including kinds the checker ignores (form numbers, street
addresses), so the score also shows what the checker cannot see.
"""

import random
import re
from dataclasses import replace

from samepage.compare import compare
from samepage.extract import Page

SEED = 2026
PER_PAGE = 20
NUMBER = re.compile(r"\d+")


def describe(text: str, start: int, end: int) -> str:
    """Name the kind of number that was changed, judged only from its neighbours."""
    before, after = text[max(0, start - 14) : start], text[end : end + 14]
    if re.search(r"\b[A-Z]{1,4}-$", before):
        return "form number"
    if before.endswith("/") or after.startswith("/"):
        return "numeric date"
    if re.match(r"\s+de\s+[a-z]+\s+de\s+\d{4}", text[end : end + 30]) or re.search(
        r"\d\s+de\s+[a-z]+\s+de\s+$", text[max(0, start - 24) : start]
    ):
        return "written date"
    if re.search(r"\$[\d,.]*$", before):
        return "dollar amount"
    if re.match(r"\s*(?:horas?|días?|semanas?|mes(?:es)?|años?)\b", after):
        return "time limit or age"
    return "other number"


def plant(text: str, match: re.Match, rng: random.Random) -> str:
    """Change the last digit of one number."""
    old = match[0]
    digit = rng.choice([d for d in "123456789" if d != old[-1]])
    return text[: match.start()] + old[:-1] + digit + text[match.end() :]


def signature(findings) -> set:
    return {
        (f.type, f.kind, (f.english or {}).get("value"), (f.spanish or {}).get("value"))
        for f in findings
    }


def run(snapshots: list[dict], seed: int = SEED, per_page: int = PER_PAGE) -> dict:
    rng = random.Random(seed)
    totals: dict[str, list[int]] = {}
    for snap in snapshots:
        en, es = Page.from_dict(snap["en"]["page"]), Page.from_dict(snap["es"]["page"])
        before = signature(compare(snap["slug"], en, es))
        spots = [(i, m) for i, block in enumerate(es.blocks) for m in NUMBER.finditer(block.text)]
        for i, match in rng.sample(spots, min(per_page, len(spots))):
            block = es.blocks[i]
            kind = describe(block.text, match.start(), match.end())
            blocks = list(es.blocks)
            blocks[i] = replace(block, text=plant(block.text, match, rng))
            after = signature(compare(snap["slug"], en, replace(es, blocks=tuple(blocks))))
            caught, planted = totals.setdefault(kind, [0, 0])
            totals[kind] = [caught + bool(after - before), planted + 1]
    return {
        "seed": seed,
        "pages": len(snapshots),
        "planted": sum(p for _, p in totals.values()),
        "caught": sum(c for c, _ in totals.values()),
        "by_kind": {k: {"caught": c, "planted": p} for k, (c, p) in sorted(totals.items())},
    }
