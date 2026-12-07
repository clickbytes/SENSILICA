"""python -m sim [--port N] [--no-open] [--no-reload]

Default: a supervisor restarts the server when a .py file of sim/ or analysis/ changes, and the page reloads itself; the browser opens once."""
import argparse
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

from . import server

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def free_port(start):
    for p in range(start, start + 50):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                continue
    raise SystemExit("no free port near %d" % start)


def py_signature():
    sig = []
    for sub in ("sim", "analysis"):
        for d, dirs, files in os.walk(os.path.join(ROOT, sub)):
            dirs[:] = [x for x in dirs if x not in ("__pycache__", "results")]
            for f in files:
                if f.endswith(".py"):
                    p = os.path.join(d, f)
                    try:
                        sig.append((p, os.stat(p).st_mtime_ns))
                    except OSError:
                        pass
    return tuple(sorted(sig))


def wait_ready(port, tries=60):
    for _ in range(tries):
        try:
            urllib.request.urlopen("http://127.0.0.1:%d/api/scenarios" % port, timeout=1).read()
            return True
        except OSError:
            time.sleep(0.25)
    return False


def serve(port, open_browser):
    srv = server.make_server(port, verbose=False)
    url = "http://127.0.0.1:%d/" % port
    print("SENSILICA simulator on %s (Ctrl+C to stop)" % url, flush=True)
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


def supervise(port, open_browser):
    port = free_port(port)
    opened = False
    try:
        while True:
            sig = py_signature()
            child = subprocess.Popen([sys.executable, "-m", "sim", "--serve", "--port", str(port)], cwd=ROOT)
            if not opened and wait_ready(port):
                if open_browser:
                    webbrowser.open("http://127.0.0.1:%d/" % port)
                opened = True
            while child.poll() is None and py_signature() == sig:
                time.sleep(0.5)
            if child.poll() is None:
                child.terminate()
                child.wait()
                print("source changed, restarting", flush=True)
            elif child.returncode == 0:
                return
            else:
                print("server exited with %s; waiting for a change" % child.returncode, flush=True)
                while py_signature() == sig:
                    time.sleep(0.5)
    except KeyboardInterrupt:
        child.terminate()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m sim")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true", help="do not open a browser")
    ap.add_argument("--no-reload", action="store_true", help="a single process, no restart on a source change")
    ap.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.serve:
        serve(a.port, False)
    elif a.no_reload:
        serve(free_port(a.port), not a.no_open)
    else:
        supervise(a.port, not a.no_open)


if __name__ == "__main__":
    main()
