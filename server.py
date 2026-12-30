"""Runs main.py and shows its output in the browser.

Start it with:  python server.py
"""
import os
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPT = "main.py"
PORT = int(os.environ.get("PORT", 8000))
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}

current = None  # the running program
lock = threading.Lock()


def start():
    """Stop the previous run, if any, and start a new one."""
    global current
    with lock:
        if current and current.poll() is None:
            current.kill()
        current = subprocess.Popen(
            [sys.executable, "-u", SCRIPT],
            cwd=ROOT,
            env={**os.environ, "PYTHONUTF8": "1"},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        return current


class Handler(BaseHTTPRequestHandler):
    def allowed(self):
        # Only this page may run code, not other websites open in the browser
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in HOSTS and (
            origin is None or origin.removeprefix("http://") in HOSTS
        )

    def reply(self, status, body=b"", kind="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, (ROOT / "index.html").read_bytes(), "text/html")
        else:
            self.reply(404)

    def do_POST(self):
        if not self.allowed():
            self.reply(403)
        elif self.path == "/run":
            self.run()
        elif self.path == "/input":
            self.send_input()
        else:
            self.reply(404)

    def run(self):
        proc = start()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            while chunk := os.read(proc.stdout.fileno(), 4096):
                self.wfile.write(chunk)
                self.wfile.flush()
        except ConnectionError:  # the page was closed or refreshed
            proc.kill()
        proc.wait()

    def send_input(self):
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            current.stdin.write(data)
            current.stdin.flush()
        except (AttributeError, OSError, ValueError):  # nothing is running
            pass
        self.reply(204)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://localhost:{PORT}"
    print(f"Jarvis is at {url} (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if current and current.poll() is None:
            current.kill()
