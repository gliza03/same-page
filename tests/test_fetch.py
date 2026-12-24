from samepage.fetch import fetch_pair

LINK = '<link rel="alternate" hreflang="es" href="https://www.uscis.gov/es/i-1" />'


def test_follows_the_pages_own_spanish_link_and_caches(tmp_path):
    calls = []

    def get(url):
        calls.append(url)
        return LINK

    first = fetch_pair("i-1", cache=tmp_path, get=get)
    assert calls == ["https://www.uscis.gov/i-1", "https://www.uscis.gov/es/i-1"]
    assert fetch_pair("i-1", cache=tmp_path, get=get) == first
    assert len(calls) == 2


def test_page_without_a_spanish_version_is_skipped(tmp_path):
    assert fetch_pair("i-1", cache=tmp_path, get=lambda url: "<html></html>") is None
