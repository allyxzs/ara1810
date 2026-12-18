"""Local HTTP server, 127.0.0.1 only, standard library only."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from .core import check, demo
from .web import PAGE

PORT = 18100


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False))

    def do_GET(self):
        if self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara1810", "porta": PORT})
        elif self.path == "/api/demo":
            self._json(200, demo())
        elif self.path in ("/", "/index.html"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        else:
            self._json(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path != "/api/check":
            self._json(404, {"ok": False, "error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 1_000_000:
                raise ValueError("request body too large (max 1 MB)")
            data = json.loads(self.rfile.read(length) or b"{}")
            self._json(200, check(data))
        except Exception as e:  # noqa: BLE001 - report as 400 JSON
            self._json(400, {"ok": False, "error": str(e)})

    def log_message(self, *args):
        pass


def make_server(port=PORT):
    return HTTPServer(("127.0.0.1", port), Handler)


def serve():
    print(f"ARA 1810 Flight Layover Planner at http://127.0.0.1:{PORT}/ (local only)")
    make_server().serve_forever()
