from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json

from fleet import Fleet


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
fleet = Fleet.sample()


class FleetDashboardHandler(BaseHTTPRequestHandler):
    """Serve the dashboard and a tiny JSON API for the simulation."""

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._serve_file(STATIC_DIR / "index.html", "text/html")
        elif parsed.path == "/styles.css":
            self._serve_file(STATIC_DIR / "styles.css", "text/css")
        elif parsed.path == "/app.js":
            self._serve_file(STATIC_DIR / "app.js", "application/javascript")
        elif parsed.path == "/api/state":
            self._send_json(fleet.snapshot())
        elif parsed.path == "/api/step":
            self._send_json(fleet.step())
        else:
            self.send_error(404, "Not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/event":
            self.send_error(404, "Not found")
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body or "{}")
        ok = fleet.force_event(data.get("trailer_id"), data.get("event_type"))
        if ok:
            self._send_json(fleet.snapshot())
        else:
            self.send_error(400, "Unknown trailer or event")

    def log_message(self, format, *args):
        return

    def _serve_file(self, path, content_type):
        if not path.exists():
            self.send_error(404, "Not found")
            return
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.end_headers()
        self.wfile.write(path.read_bytes())

    def _send_json(self, payload):
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), FleetDashboardHandler)
    print("Fleet dashboard running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")

