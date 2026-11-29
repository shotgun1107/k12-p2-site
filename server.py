import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


PUBLIC = Path(__file__).resolve().parent / "public"
HTML = "text/html; charset=utf-8"
JSON = "application/json; charset=utf-8"
STATIC_RESPONSES = {
    "/": (HTML, (PUBLIC / "index.html").read_bytes()),
    "/about": (HTML, (PUBLIC / "about.html").read_bytes()),
    "/guide": (HTML, (PUBLIC / "guide.html").read_bytes()),
    "/site.css": ("text/css; charset=utf-8", (PUBLIC / "site.css").read_bytes()),
}


class SiteHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.serve_resource()

    def do_HEAD(self):
        self.serve_resource(include_body=False)

    def serve_resource(self, include_body=True):
        path = self.path.partition("?")[0]
        if path == "/healthz":
            content_type, body = JSON, b'{"ok":true}\n'
        elif path == "/version":
            content_type = JSON
            commit = os.environ.get("K12_COMMIT", "dev")
            body = (json.dumps({"version": commit}) + "\n").encode("utf-8")
        elif path in STATIC_RESPONSES:
            content_type, body = STATIC_RESPONSES[path]
        else:
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if content_type == JSON:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if include_body:
            self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8080), SiteHandler) as server:
        server.serve_forever()
