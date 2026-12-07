"""Tests for the simulator server (sim/server.py): the API, the static files, path traversal, the events channel and the start scripts.
Standard library plus numpy; binds to 127.0.0.1 on a free port."""
import http.client
import json
import os
import subprocess
import sys
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sim import server as S  # noqa: E402


class Api(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = S.make_server(port=0)
        cls.port = cls.srv.server_address[1]
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def get(self, path):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("GET", path)
        r = c.getresponse()
        body = r.read()
        c.close()
        return r.status, r.getheader("Content-Type"), body

    def test_scenarios_and_run(self):
        st, _, body = self.get("/api/scenarios")
        self.assertEqual(st, 200)
        ids = [s["id"] for s in json.loads(body)]
        self.assertIn("grip-and-release", ids)
        st, ct, body = self.get("/api/run?scenario=grip-and-release&operator=dense&weight_bits=8&resident=0")
        r = json.loads(body)
        self.assertEqual((st, ct, r["design"]), (200, "application/json", {"mode": "dense", "weight_bits": 8, "resident": False}))
        self.assertEqual(len(r["totals"]["macs_per_s"]), r["nbins"])
        self.assertEqual(self.get("/api/run?scenario=grip-and-release&operator=dense&weight_bits=8&resident=0")[2], body)   # cached, identical

    def test_errors(self):
        self.assertEqual(self.get("/api/run?scenario=nope")[0], 400)
        self.assertEqual(self.get("/api/run?scenario=idle&operator=quantum")[0], 400)
        self.assertEqual(self.get("/api/run?scenario=idle&weight_bits=5")[0], 400)
        self.assertEqual(self.get("/api/nothing")[0], 404)

    def test_static_files_and_traversal(self):
        st, ct, body = self.get("/")
        self.assertEqual((st, ct), (200, "text/html; charset=utf-8"))
        self.assertIn(b"SENSILICA simulator", body)
        self.assertEqual(self.get("/app.js")[0], 200)
        self.assertEqual(self.get("/style.css")[0], 200)
        for p in ("/nothing.js", "/../AGENTS.md", "/%2e%2e/AGENTS.md", "/..%2fAGENTS.md", "/%2e%2e%5cAGENTS.md", "/../../etc/passwd"):
            self.assertEqual(self.get(p)[0], 404, p)

    def test_events_channel_says_hello(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        c.request("GET", "/api/events")
        r = c.getresponse()
        self.assertEqual((r.status, r.getheader("Content-Type")), (200, "text/event-stream"))
        seen = b""
        while b"event: hello" not in seen or b"\n\n" not in seen.split(b"event: hello")[1]:
            seen += r.fp.readline()
        self.assertEqual(json.loads(seen.split(b"data: ")[1].strip())["boot"], self.srv.boot)
        c.close()


class Scripts(unittest.TestCase):
    def test_start_scripts_launch_the_module(self):
        for name in ("start.sh", "start.ps1"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                text = f.read()
            self.assertIn("-m sim", text, name)
            self.assertIn("numpy", text, name)
        if os.name != "nt":
            self.assertTrue(os.access(os.path.join(ROOT, "start.sh"), os.X_OK))

    def test_help(self):
        r = subprocess.run([sys.executable, "-m", "sim", "--help"], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0)
        self.assertIn("--no-reload", r.stdout)


if __name__ == "__main__":
    unittest.main()
