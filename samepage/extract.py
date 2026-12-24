"""Turn a page's HTML into plain-text blocks, each tagged with its section."""

import re
from dataclasses import asdict, dataclass

from bs4 import BeautifulSoup, Tag

HEADINGS = {"h1", "h2", "h3", "h4"}
BLOCKS = {"p", "li", "td", "th", "dt", "dd", *HEADINGS}
# Every page ends with a feedback form, which is site furniture, not content.
FEEDBACK = re.compile(r"Was this page helpful|Fue útil esta página")
REVIEWED = re.compile(
    r"(?:Last Reviewed/Updated|Última Revisión/Actualización):\s*(\d\d)/(\d\d)/(\d{4})"
)


@dataclass(frozen=True)
class Block:
    section: str
    text: str


@dataclass(frozen=True)
class Page:
    title: str
    reviewed: str | None  # ISO date printed at the foot of the page
    blocks: tuple[Block, ...]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict) -> "Page":
        return cls(raw["title"], raw["reviewed"], tuple(Block(**b) for b in raw["blocks"]))


def clean(text: str) -> str:
    text = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", text)
    text = re.sub(r"\s+", " ", text)
    return re.sub(r"\s+([.,;:])", r"\1", text).strip()


def is_heading(tag: Tag) -> bool:
    return tag.name in HEADINGS or "accordion__header" in (tag.get("class") or [])


def is_block(tag: Tag) -> bool:
    return tag.name in BLOCKS or is_heading(tag)


def own_text(tag: Tag) -> str:
    """Text of a block without the text of blocks nested inside it."""
    parts = []
    for node in tag.descendants:
        if isinstance(node, str):
            parent = node.parent
            while parent is not tag and not is_block(parent):
                parent = parent.parent
            if parent is tag:
                parts.append(node)
    return clean("".join(parts))


def extract(html: str) -> Page:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup
    for junk in main.find_all(["script", "style", "form", "noscript"]):
        junk.decompose()
    reviewed = REVIEWED.search(clean(main.get_text(" ")))
    title = main.find("h1")
    blocks, section = [], ""
    for tag in main.find_all(is_block):
        text = own_text(tag)
        if not text or FEEDBACK.search(text) or REVIEWED.search(text):
            continue
        if is_heading(tag):
            section = text
        blocks.append(Block(section, text))
    return Page(
        title=clean(title.get_text(" ")) if title else "",
        reviewed="{2}-{0}-{1}".format(*reviewed.groups()) if reviewed else None,
        blocks=tuple(blocks),
    )
