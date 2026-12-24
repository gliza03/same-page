from samepage.extract import extract

HTML = """
<nav><p>Menu $5</p></nav>
<main><h1>I-1, <span>Test Form</span></h1>
<div class="accordion__header">Edition Date</div>
<div><p>07/22/25<span>.</span> Older editions are fine.</p>
<ul><li>Outer <p>Inner</p></li></ul></div>
<script>var x = "$9"</script>
<p>Last Reviewed/Updated: 06/05/2026</p></main>
"""


def test_reads_only_the_main_content_with_its_sections():
    page = extract(HTML)
    assert page.title == "I-1, Test Form"
    assert page.reviewed == "2026-06-05"
    assert [(b.section, b.text) for b in page.blocks] == [
        ("I-1, Test Form", "I-1, Test Form"),
        ("Edition Date", "Edition Date"),
        ("Edition Date", "07/22/25. Older editions are fine."),
        ("Edition Date", "Outer"),
        ("Edition Date", "Inner"),
    ]


def test_page_survives_a_round_trip_through_json():
    page = extract(HTML)
    assert type(page).from_dict(page.to_dict()) == page
