import json
import os
import unittest
from contextlib import closing
from html.parser import HTMLParser
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from unittest.mock import patch

from server import SiteHandler


COMMIT = "0123456789abcdef0123456789abcdef01234567"


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()
        self.current_path = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        href = attrs.get("href")
        if tag in ("a", "link") and href and href.startswith("/"):
            self.paths.add(href)
            if attrs.get("aria-current") == "page":
                self.current_path = href


class SiteSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), SiteHandler)
        cls.addClassCleanup(cls.server.server_close)
        worker = Thread(target=cls.server.serve_forever, daemon=True)
        worker.start()
        cls.addClassCleanup(worker.join)
        cls.addClassCleanup(cls.server.shutdown)

    def get(self, path):
        with closing(HTTPConnection(*self.server.server_address, timeout=3)) as connection:
            connection.request("GET", path)
            response = connection.getresponse()
            return response.status, response.headers, response.read()

    def test_pages_and_navigation(self):
        pages = {"/", "/about", "/guide"}
        for path in sorted(pages):
            with self.subTest(path=path):
                status, headers, body = self.get(path)
                self.assertEqual(status, 200)
                self.assertEqual(headers["Content-Type"], "text/html; charset=utf-8")

                links = PageLinks()
                links.feed(body.decode("utf-8"))
                self.assertTrue(pages.issubset(links.paths))
                self.assertEqual(links.current_path, path)
                self.assertIn("/site.css", links.paths)
                if path == "/guide":
                    self.assertTrue({"/healthz", "/version"}.issubset(links.paths))

    def test_stylesheet(self):
        status, headers, body = self.get("/site.css")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "text/css; charset=utf-8")
        self.assertTrue(body.strip())

    def test_health(self):
        status, headers, body = self.get("/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
        self.assertIs(json.loads(body)["ok"], True)

    def test_version_uses_full_deployed_commit(self):
        with patch.dict(os.environ, {"K12_COMMIT": COMMIT}):
            status, headers, body = self.get("/version")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(json.loads(body), {"version": COMMIT})

    def test_routes_outside_public_site_return_404(self):
        for path in ("/missing", "/server.py", "/k12/service.json"):
            with self.subTest(path=path):
                status, _, _ = self.get(path)
                self.assertEqual(status, 404)
