"""Tiny web server for the North Pole Mail Room demo. Run: python app.py  ->  http://localhost:8765"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from samples import SAMPLE_LETTERS
from triage import DEPARTMENTS, DEFAULT_ASSUMPTIONS, has_claude_credentials, summarize, triage

STATIC = Path(__file__).parent / "static"
MAX_LETTERS = 50


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj) -> None:
        self._send(code, json.dumps(obj).encode(), "application/json")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path.startswith("/fonts/"):
            font = STATIC / "fonts" / Path(self.path).name  # .name strips any ../ traversal
            if font.suffix == ".woff2" and font.is_file():
                self._send(200, font.read_bytes(), "font/woff2")
            else:
                self._json(404, {"error": "not found"})
        elif self.path == "/api/config":
            self._json(200, {
                "samples": SAMPLE_LETTERS,
                "departments": DEPARTMENTS,
                "assumptions": DEFAULT_ASSUMPTIONS,
                "engine": "claude" if has_claude_credentials() else "demo",
            })
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/triage":
            return self._json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            letters = payload.get("letters", [])[:MAX_LETTERS]
            if not isinstance(letters, list) or not all(isinstance(l, str) for l in letters):
                return self._json(400, {"error": "letters must be a list of strings"})
            results, engine = triage(letters, payload.get("engine", "auto"))
            assumptions = {k: float(v) for k, v in (payload.get("assumptions") or {}).items()
                           if k in DEFAULT_ASSUMPTIONS}
            self._json(200, {"engine": engine, "results": results,
                             "summary": summarize(results, assumptions)})
        except Exception as exc:
            self._json(500, {"error": str(exc)})

    def log_message(self, fmt, *args):
        pass


def main() -> None:
    port = int(os.environ.get("PORT", 8765))
    # Heroku (DYNO is set) routes traffic from outside the dyno; locally stay on loopback.
    host = os.environ.get("HOST", "0.0.0.0" if "DYNO" in os.environ else "127.0.0.1")
    server = ThreadingHTTPServer((host, port), Handler)
    mode = "Claude" if has_claude_credentials() else "demo (offline rules)"
    print(f"North Pole Mail Room on http://localhost:{port}  engine: {mode}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
