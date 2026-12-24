"""Download page pairs politely and cache the raw HTML.

The site's robots.txt asks for 10 seconds between requests, so every network
request waits. A page already in the cache is not downloaded again unless
``refresh`` is set.
"""

import json
import re
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

BASE = "https://www.uscis.gov"
CRAWL_DELAY = 10
USER_AGENT = "same-page-checker/0.1"
CACHE = Path(".cache/html")


class FetchError(Exception):
    pass


def download(url: str, delay: float = CRAWL_DELAY) -> str:
    time.sleep(delay)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError) as error:
        raise FetchError(f"{url}: {error}") from error


def spanish_url(english_html: str) -> str | None:
    """The page names its own Spanish version in an hreflang link."""
    match = re.search(r'<link[^>]*hreflang="es"[^>]*href="([^"]+)"', english_html)
    return match.group(1) if match else None


def fetch_pair(slug: str, cache: Path = CACHE, refresh: bool = False, get=download) -> dict | None:
    """Return both pages, or None when the page has no Spanish version."""
    record = cache / f"{slug}.json"
    if record.exists() and not refresh:
        return json.loads(record.read_text())
    en_url = f"{BASE}/{slug}"
    en_html = get(en_url)
    es_url = spanish_url(en_html)
    if es_url is None:
        return None
    pair = {
        "slug": slug,
        "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "en": {"url": en_url, "html": en_html},
        "es": {"url": es_url, "html": get(es_url)},
    }
    cache.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(pair))
    return pair
