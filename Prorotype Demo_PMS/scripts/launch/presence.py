"""Keeps track of the open localhost tabs. Each tab of the app (frontend/src/data/presence.ts, launcher mode only)
POSTs /launcher/ping?tab=<id> every 15 s and /launcher/close?tab=<id> when the page is closed (Vite proxies /launcher here)."""
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = 5199
STALE_AFTER = 150      # s without ping: the tab is gone (browsers slow timers of hidden tabs to about 1 per minute)


class Tabs:
    def __init__(self):
        self.lock = threading.Lock()
        self.last_seen: dict[str, float] = {}
        self.ever_seen = False

    def ping(self, tab: str) -> None:
        with self.lock:
            self.last_seen[tab] = time.time()
            self.ever_seen = True

    def close(self, tab: str) -> None:
        with self.lock:
            self.last_seen.pop(tab, None)

    def open_count(self) -> int:
        now = time.time()
        with self.lock:
            for tab in [t for t, seen in self.last_seen.items() if now - seen > STALE_AFTER]:
                del self.last_seen[tab]
            return len(self.last_seen)


def serve(tabs: Tabs) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):          # noqa: N802 (http.server naming)
            url = urlparse(self.path)
            tab = (parse_qs(url.query).get('tab') or [''])[0][:64]
            if tab and url.path.endswith('/ping'):
                tabs.ping(tab)
            elif tab and url.path.endswith('/close'):
                tabs.close(tab)
            length = int(self.headers.get('Content-Length') or 0)
            if length:
                self.rfile.read(length)
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
