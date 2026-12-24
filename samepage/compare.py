"""Compare the facts on the two versions of one page."""

from dataclasses import asdict, dataclass

from samepage.extract import Page
from samepage.facts import Fact, page_facts


@dataclass(frozen=True)
class Finding:
    slug: str
    type: str  # changed, missing_in_spanish, only_in_spanish or date_format
    kind: str
    english: dict | None
    spanish: dict | None
    beside: str | None = None  # the matching paragraph on the page that lacks the fact

    def to_dict(self) -> dict:
        return asdict(self)


def _side(fact: Fact | None) -> dict | None:
    if fact is None:
        return None
    return {"value": fact.value, "raw": fact.raw, "section": fact.section, "context": fact.context}


def _by_value(facts: list[Fact], kind: str) -> dict[str, Fact]:
    result: dict[str, Fact] = {}
    for fact in facts:
        if fact.kind == kind and not fact.weak:
            result.setdefault(fact.value, fact)
    return result


def _day_month_swapped(value: str) -> str:
    year, month, day = value.split("-")
    return f"{year}-{day}-{month}"


def compare(slug: str, english: Page, spanish: Page) -> list[Finding]:
    en_facts, es_facts = page_facts(english), page_facts(spanish)
    findings = []

    # Pages with the same number of blocks line up one to one.
    aligned = len(english.blocks) == len(spanish.blocks)

    def add(type_, kind, en, es):
        beside = None
        if aligned and en is None:
            beside = english.blocks[es.position].text
        elif aligned and es is None:
            beside = spanish.blocks[en.position].text
        findings.append(Finding(slug, type_, kind, _side(en), _side(es), beside))

    en_edition = next((f for f in en_facts if f.kind == "edition"), None)
    es_edition = next((f for f in es_facts if f.kind == "edition"), None)
    if en_edition and es_edition and en_edition.value != es_edition.value:
        add("changed", "edition", en_edition, es_edition)

    day_first = {f.value: f for f in reversed(es_facts) if f.day_first}
    for value, fact in reversed(day_first.items()):
        add("date_format", "date", next((f for f in en_facts if f.value == value), None), fact)

    # An edition date also counts as an ordinary date found on the page, so a
    # date mentioned in one page's text and the other's edition box is no alarm.
    en_dates = {f.value for f in en_facts if f.kind in ("date", "edition")}
    es_dates = {f.value for f in es_facts if f.kind in ("date", "edition")}
    for kind in ("date", "money", "percent", "phone", "form", "duration"):
        en, es = _by_value(en_facts, kind), _by_value(es_facts, kind)
        en_known = en_dates if kind == "date" else {f.value for f in en_facts if f.kind == kind}
        es_known = es_dates if kind == "date" else {f.value for f in es_facts if f.kind == kind}
        missing = [fact for value, fact in en.items() if value not in es_known]
        extra = [fact for value, fact in es.items() if value not in en_known]
        # 03/12/26 is a real date, so a day-first slip shows up as a wrong date whose
        # month and day are the reverse of a date on the English page.
        if kind == "date":
            for fact in list(extra):
                swapped = _day_month_swapped(fact.value)
                if "/" in fact.raw and swapped in en_dates:
                    add("date_format", kind, next(f for f in en_facts if f.value == swapped), fact)
                    extra.remove(fact)
        # A missing fact and an extra one in the same block are one changed value.
        if aligned:
            for fact in list(missing):
                partner = next((f for f in extra if f.position == fact.position), None)
                if partner:
                    add("changed", kind, fact, partner)
                    missing.remove(fact)
                    extra.remove(partner)
        # Pages often link to different related forms, which is not a mistake. Form
        # numbers are only worth reporting when the two pages line up.
        if kind == "form" and not aligned:
            continue
        for fact in missing:
            add("missing_in_spanish", kind, fact, None)
        for fact in extra:
            add("only_in_spanish", kind, None, fact)
    return findings
