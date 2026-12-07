"""The simulator's HTTP server: static files of sim/web, a JSON API over sim.engine, and a server-sent-events channel that tells the page to
reload when a file of the simulator changes. Python standard library only; binds to 127.0.0.1."""
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from . import engine

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.realpath(os.path.join(HERE, "web"))
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json", ".svg": "image/svg+xml", ".ico": "image/x-icon"}
WATCHED = (".py", ".json", ".html", ".js", ".css")


def watch_signature(root=HERE):
    sig = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in sorted(files):
            if f.endswith(WATCHED):
                p = os.path.join(d, f)
                try:
                    st = os.stat(p)
                    sig.append((p, st.st_mtime_ns, st.st_size))
                except OSError:
                    pass
    return tuple(sig)


class Handler(BaseHTTPRequestHandler):
    server_version = "sensilica-sim"

    def log_message(self, fmt, *args):
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def _send(self, code, body, ctype):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, separators=(",", ":")), "application/json")

    def do_GET(self):
        url = urlparse(self.path)
        path = unquote(url.path)
        if path.startswith("/api/"):
            return self.api(path, parse_qs(url.query))
        rel = "index.html" if path == "/" else path.lstrip("/")
        full = os.path.realpath(os.path.join(WEB, rel))
        if not full.startswith(WEB + os.sep) or not os.path.isfile(full):
            return self._json(404, {"error": "not found"})
        with open(full, "rb") as f:
            self._send(200, f.read(), TYPES.get(os.path.splitext(full)[1], "application/octet-stream"))

    def api(self, path, q):
        try:
            if path == "/api/scenarios":
                return self._json(200, engine.list_scenarios())
            if path == "/api/run":
                return self._json(200, self.server.run(q))
            if path == "/api/events":
                return self.events()
        except (KeyError, ValueError) as e:
            return self._json(400, {"error": "%s" % (e.args[0] if e.args else e)})
        return self._json(404, {"error": "unknown endpoint"})

    def events(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            self.wfile.write(("retry: 1000\n\nevent: hello\ndata: %s\n\n" % json.dumps({"boot": self.server.boot})).encode())
            self.wfile.flush()
            sig, last = watch_signature(), time.time()
            while not self.server.stop.is_set():
                time.sleep(0.4)
                new = watch_signature()
                if new != sig:
                    sig = new
                    self.wfile.write(b"event: reload\ndata: 1\n\n")
                    self.wfile.flush()
                    last = time.time()
                elif time.time() - last > 10:
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
                    last = time.time()
        except OSError:
            return


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, addr, verbose=False):
        super().__init__(addr, Handler)
        self.verbose, self.boot, self.stop = verbose, "%d" % time.time_ns(), threading.Event()
        self.cache = {}

    def run(self, q):
        sid = (q.get("scenario") or [""])[0]
        sc = engine.load_scenario(sid)
        ov = {}
        if "operator" in q:
            ov["mode"] = q["operator"][0]
        if "weight_bits" in q:
            ov["weight_bits"] = int(q["weight_bits"][0])
        if "resident" in q:
            ov["resident"] = q["resident"][0] in ("1", "true")
        co = {k: float(q[k][0]) for k in ("e_mac_pj", "e_resident_pj_per_byte", "e_mem_scale") if k in q}
        key = (sid, json.dumps(sc, sort_keys=True), json.dumps(ov, sort_keys=True), json.dumps(co, sort_keys=True))
        if key not in self.cache:
            self.cache[key] = engine.simulate(sc, ov, co)
        return self.cache[key]

    def server_close(self):
        self.stop.set()
        super().server_close()


def make_server(port=8765, host="127.0.0.1", verbose=False):
    return Server((host, port), verbose)
