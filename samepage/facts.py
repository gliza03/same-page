"""Find checkable facts in a block of text and give them a language-free value.

"Nov. 16, 2026" and "16 de noviembre de 2026" both become ``2026-11-16``, so the
comparison step never needs to know which language it is looking at.
"""

import re
from dataclasses import dataclass, replace
from datetime import date

from samepage.extract import Page

MONTHS = {
    name: number
    for number, names in enumerate(
        [
            "january jan enero ene",
            "february feb febrero",
            "march mar marzo",
            "april apr abril abr",
            "may mayo",
            "june jun junio",
            "july jul julio",
            "august aug agosto ago",
            "september sept sep septiembre setiembre",
            "october oct octubre",
            "november nov noviembre",
            "december dec diciembre dic",
        ],
        start=1,
    )
    for name in names.split()
}
NUMBER_WORDS = {
    word: number
    for number, words in enumerate(
        [
            "one un una uno", "two dos", "three tres", "four cuatro", "five cinco", "six seis",
            "seven siete", "eight ocho", "nine nueve", "ten diez", "eleven once", "twelve doce",
        ],
        start=1,
    )
    for word in words.split()
}  # fmt: skip
UNITS = {
    "hour": "hour", "hours": "hour", "hora": "hour", "horas": "hour",
    "day": "day", "days": "day", "día": "day", "días": "day", "dia": "day", "dias": "day",
    "week": "week", "weeks": "week", "semana": "week", "semanas": "week",
    "month": "month", "months": "month", "mes": "month", "meses": "month",
    "year": "year", "years": "year", "año": "year", "años": "year",
}  # fmt: skip

_month = "|".join(sorted(MONTHS, key=len, reverse=True))
_words = "|".join(sorted(NUMBER_WORDS, key=len, reverse=True))
_units = "|".join(sorted(UNITS, key=len, reverse=True))

NUMERIC_DATE = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?![\d/])")
ENGLISH_DATE = re.compile(rf"\b({_month})\.?\s+(\d{{1,2}}),?\s+(\d{{4}})\b", re.I)
SPANISH_DATE = re.compile(
    rf"\b(\d{{1,2}})(?:º|ro|\.º)?\s+(?:de\s+)?({_month})\.?,?\s+(?:del?\s+)?(\d{{4}})\b", re.I
)
MONEY = re.compile(r"\$\s?(\d[\d,]*(?:\.\d\d)?)")
PERCENT = re.compile(r"\b(\d+(?:\.\d+)?)\s?(?:%|percent\b|por ciento\b)", re.I)
PHONE = re.compile(r"(?<!\d)(?:1[-\s])?\(?(\d{3})\)?[-\s.](\d{3})[-\s.](\d{4})(?!\d)")
# G-1 and N-9 are visa classes, so only I-9 may have a single digit.
FORM = re.compile(r"\b(?:I-9|(?:AR|EOIR|G|I|N)-\d{2,4}[A-Z]{0,2})\b")
DURATION = re.compile(rf"\b(\d{{1,4}}|{_words})[\s-]+(?:calendar |business )?({_units})\b", re.I)
# English often drops the unit from an age: "under 21" is "menor de 21 años".
AGE = re.compile(
    r"\b(?:under|over|age|aged|ages|turn|turns|turned|reach|reaches|of)\s+(\d{1,2})\b(?!\s*(?:%|-|/))",
    re.I,
)
EDITION_SECTION = re.compile(r"^(Edition Date|Fecha de Edición)", re.I)


@dataclass(frozen=True)
class Fact:
    kind: str  # edition, date, money, percent, phone, form or duration
    value: str
    raw: str
    section: str
    context: str
    day_first: bool = False  # written dd/mm although the site says it uses mm/dd
    weak: bool = False  # good enough to confirm the other page, too vague to raise an alarm
    position: int = -1  # index of the block on the page


def _iso(year: int, month: int, day: int) -> str | None:
    try:
        return date(year + 2000 if year < 100 else year, month, day).isoformat()
    except ValueError:
        return None


def find_facts(text: str, section: str = "") -> list[Fact]:
    found = []

    def add(kind, value, raw, **extra):
        if value is not None:
            found.append(Fact(kind, value, raw, section, text, **extra))

    for m in NUMERIC_DATE.finditer(text):
        first, second, year = map(int, m.groups())
        value = _iso(year, first, second)
        if value:
            add("date", value, m[0])
        else:
            add("date", _iso(year, second, first), m[0], day_first=True)
    for m in ENGLISH_DATE.finditer(text):
        add("date", _iso(int(m[3]), MONTHS[m[1].lower()], int(m[2])), m[0])
    for m in SPANISH_DATE.finditer(text):
        add("date", _iso(int(m[3]), MONTHS[m[2].lower()], int(m[1])), m[0])
    for m in MONEY.finditer(text):
        add("money", m[1].replace(",", "").removesuffix(".00"), m[0])
    for m in PERCENT.finditer(text):
        add("percent", m[1], m[0])
    for m in PHONE.finditer(text):
        add("phone", "-".join(m.groups()), m[0])
    for m in FORM.finditer(text):
        add("form", m[0], m[0])
    for m in DURATION.finditer(text):
        amount = m[1].lower()
        number = NUMBER_WORDS.get(amount) or int(amount)
        # "un día festivo" is a holiday, not a one-day limit, so a worded "one" is weak.
        weak = number == 1 and not amount.isdigit()
        add("duration", f"{number} {UNITS[m[2].lower()]}", m[0], weak=weak)
    for m in AGE.finditer(text):
        add("duration", f"{m[1]} year", m[0], weak=True)
    return found


def page_facts(page: Page) -> list[Fact]:
    facts, edition_found = [], False
    for position, block in enumerate(page.blocks):
        for fact in find_facts(block.text, block.section):
            # The first date under "Edition Date" is the form's current edition.
            if fact.kind == "date" and not edition_found and EDITION_SECTION.match(block.section):
                fact = replace(fact, kind="edition")
                edition_found = True
            facts.append(replace(fact, position=position))
    return facts
