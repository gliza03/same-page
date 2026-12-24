"""Robot keywords that build a small copy of the site from made-up pages and serve it."""

import json
import shutil
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from robot.api.deco import keyword, library

from samepage import measure, report
from samepage.extract import extract

SITE = Path(__file__).parents[2] / "site"
ENGLISH = """<main><h1>I-000, Sample Form</h1><p>File within {days} days and pay {fee}.</p>
<h2>Edition Date</h2><p>{edition}.</p></main>"""
SPANISH = """<main><h1>I-000, Formulario de Ejemplo</h1>
<p>Presente dentro de {days} días y pague {fee}.</p>
<h2>Fecha de Edición</h2><p>{edition}.</p></main>"""
FACTS = {"days": "30", "fee": "$50", "edition": "01/20/25"}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@library(scope="TEST")
class SiteLibrary:
    def __init__(self):
        self.server = None
        self.folder = None

    def _serve(self, folder: Path) -> str:
        handler = partial(QuietHandler, directory=str(folder))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.server.server_port}/"

    @keyword
    def start_sample_site(self, **spanish_changes) -> str:
        """Serve a site for one form. Arguments replace facts on the Spanish page only."""
        pages = {
            "en": extract(ENGLISH.format(**FACTS)),
            "es": extract(SPANISH.format(**{**FACTS, **spanish_changes})),
        }
        snapshot = {"slug": "i-000", "fetched_at": "2026-01-02T00:00:00+00:00"}
        for language, page in pages.items():
            snapshot[language] = {"url": f"https://example.com/{language}", "page": page.to_dict()}
        self.folder = Path(tempfile.mkdtemp())
        shutil.copytree(SITE, self.folder, dirs_exist_ok=True)
        data = report.build([snapshot], {})
        (self.folder / "data.json").write_text(json.dumps(data))
        (self.folder / "score.json").write_text(json.dumps(measure.run([snapshot])))
        return self._serve(self.folder)

    @keyword
    def start_published_site(self) -> str:
        """Serve the real site folder exactly as it will be published."""
        return self._serve(SITE)

    @keyword
    def stop_site(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
        if self.folder:
            shutil.rmtree(self.folder)
