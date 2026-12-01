#!/usr/bin/env python3
"""Show the selected learner folder in a read-only local web dashboard."""

import argparse
import hashlib
import json
import os
import signal
import socket
import threading
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl

from data_location import data_location
from save_record import (
    learner_history,
    progress_summary,
    render,
    safe_path,
    validate_language,
)

ASSET_DIR = Path(__file__).resolve().parents[1] / "dashboard"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/index.html": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}
# A running server keeps the Python it started with; this tells a later start whether to replace it.
CODE = hashlib.sha256(b"".join(
    path.read_bytes() for path in sorted(Path(__file__).resolve().parent.glob("*.py")))).hexdigest()[:16]
STATE_DIR = Path.home() / ".agents" / "parlo-dashboards"


def state_path(root):
    return STATE_DIR / (hashlib.sha256(str(root).encode("utf-8")).hexdigest()[:16] + ".json")


def running(root):
    """Return the identity of the live dashboard for this learner folder, or None."""
    try:
        state = json.loads(state_path(root).read_text(encoding="utf-8"))
        connection = HTTPConnection("127.0.0.1", int(state["port"]), timeout=2)  # No proxy lookup.
        try:
            connection.request("GET", "/api/server")
            response = connection.getresponse()
            live = json.loads(response.read()) if response.status == 200 else {}
        finally:
            connection.close()
    except (OSError, ValueError, KeyError, TypeError):
        return None
    same = all(live.get(key) == state.get(key) for key in ("pid", "port", "root"))
    return live if same and live["root"] == str(root) else None


def stop(server):
    os.kill(server["pid"], signal.SIGTERM)
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            socket.create_connection(("127.0.0.1", server["port"]), timeout=0.2).close()
        except OSError:
            return
        time.sleep(0.1)
    raise OSError(f"the previous dashboard on port {server['port']} did not stop")


def forget(root):
    """Remove the state file if it still names this process."""
    path = state_path(root)
    try:
        if json.loads(path.read_text(encoding="utf-8")).get("pid") == os.getpid():
            path.unlink()
    except (OSError, ValueError, AttributeError):
        pass


def record_stamp(path):
    stat = path.lstat()
    return stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def record_files(root):
    """Notice atomic saves and manual edits to existing notes, without reading lesson contents."""
    files = {"day": time.strftime("%Y-%m-%d")}  # Due reviews change at midnight without a file change.
    profile = safe_path(root / "profile.json")
    if profile.exists():
        files[profile] = record_stamp(profile)
    directory = safe_path(root / "sessions", directory=True)
    if directory.exists():
        for path in directory.iterdir():
            if path.suffix == ".md":
                files[path] = record_stamp(safe_path(path))
    return files


class ProgressViews:
    def __init__(self, root):
        self.root = root
        self.files = None
        self.views = {}
        self.lock = threading.Lock()

    def get(self, language):
        with self.lock:
            files = record_files(self.root)
            if files != self.files:
                self.views.clear()
                self.files = files
            if language in self.views:
                return self.views[language]
            history = learner_history(self.root, language)
            history.update(progress_summary(history))
            data = render(history).encode("utf-8")
            etag = '"' + hashlib.sha256(data).hexdigest() + '"'
            if language is None or language in history["saved_languages"]:
                self.views[language] = (data, etag)
            return data, etag


class DashboardRequest(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Keep the printed URL usable in the tutor's local server output.

    def reply(self, status, body=b"", content_type="text/plain", etag=None):
        self.send_response(status)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        if etag:
            self.send_header("ETag", etag)
        if status != 304:
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        port = self.server.server_port
        hosts = self.headers.get_all("Host", [])
        if len(hosts) != 1 or hosts[0] not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            self.reply(403, b"Open the local address printed by Parlo.")
            return
        path, _, query = self.path.partition("?")
        if path == "/api/progress":
            self.serve_progress(query)
        elif path == "/api/server":
            self.reply(200, render(self.server.identity).encode("utf-8"), "application/json")
        elif path in ASSETS:
            name, content_type = ASSETS[path]
            try:
                body = (ASSET_DIR / name).read_bytes()
            except OSError:
                self.reply(500, b"Dashboard asset unavailable. Check the Parlo installation.")
                return
            self.reply(200, body, content_type)
        else:
            self.reply(404, b"Unknown dashboard route.")

    def serve_progress(self, query):
        try:
            parameters = parse_qsl(query, keep_blank_values=True, strict_parsing=True, max_num_fields=1)
            language = None
            if parameters:
                key, language = parameters[0]
                if key != "language":
                    raise ValueError("invalid parameter")
                validate_language(language)
        except ValueError:
            self.reply(400, b'{"error":"Use one lowercase two- or three-letter language code."}', "application/json")
            return
        try:
            body, etag = self.server.views.get(language)
        except (OSError, ValueError, RecursionError) as exc:
            self.reply(409, render({"error": str(exc)}).encode("utf-8"), "application/json")
            return
        if self.headers.get("If-None-Match") == etag:
            self.reply(304, etag=etag)
        else:
            self.reply(200, body, "application/json", etag)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0, help="local port, chosen automatically by default")
    parser.add_argument("--stop", action="store_true", help="stop the dashboard serving this learner folder")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")
    root = Path.cwd()
    try:
        root, _ = data_location(root)
        previous = running(root)
        if args.stop:
            if previous:
                stop(previous)
                state_path(root).unlink(missing_ok=True)
            print("Dashboard stopped." if previous else "No Parlo dashboard is running for this folder.")
            return
        views = ProgressViews(root)
        views.get(None)  # Diagnose damaged records before issuing a working dashboard URL.
        if previous and previous["code"] == CODE:
            print(f"http://127.0.0.1:{previous['port']}/\nThe dashboard for this folder is already running.")
            return
        if previous:
            stop(previous)
        port = args.port or (previous or {}).get("port", 0)  # Same port lets an open tab reconnect.
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), DashboardRequest)
        except OSError:
            if args.port:
                raise
            server = ThreadingHTTPServer(("127.0.0.1", 0), DashboardRequest)
        with server:
            server.views = views
            server.identity = {"pid": os.getpid(), "port": server.server_port, "code": CODE, "root": str(root)}
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            state_path(root).write_text(json.dumps(server.identity), encoding="utf-8")
            print(f"http://127.0.0.1:{server.server_port}/", flush=True)
            try:
                server.serve_forever()
            finally:
                forget(root)
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"Parlo could not open the learner dashboard in {root}: {exc}\n")


if __name__ == "__main__":
    main()
