"""Start the cockpit:  python -m cockpit   then open http://127.0.0.1:8765"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .engine import run_traced
from .scenarios import SCENARIOS

HOST, PORT = "127.0.0.1", 8765  # this computer only, never the network
PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 100_000


class Cockpit(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/" and PAGE.exists():
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/scenarios":
            self._send(200, json.dumps(SCENARIOS).encode(), "application/json")
        elif self.path == "/":
            self._send(200, b"Guardrail Cockpit API is running. POST /api/run", "text/plain")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self) -> None:
        if self.path != "/api/run":
            self._send(404, b"Not found", "text/plain")
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > MAX_BODY:
                raise ValueError("request too large")
            data = json.loads(self.rfile.read(length))
            trace = run_traced(
                message=data.get("message", ""),
                customer_id=data.get("customer_id") or None,
                leads=data.get("leads", []),
                person_says_yes=bool(data.get("person_says_yes", False)),
            )
        except (ValueError, TypeError, AttributeError) as problem:
            self._send(400, json.dumps({"error": str(problem)}).encode(), "application/json")
            return
        self._send(200, json.dumps(trace).encode(), "application/json")

    def log_message(self, format: str, *args) -> None:  # keep the terminal quiet
        pass


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Cockpit)
    print(f"Guardrail Cockpit is running at http://{HOST}:{PORT}  (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()
