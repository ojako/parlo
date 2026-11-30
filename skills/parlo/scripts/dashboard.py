#!/usr/bin/env python3
"""Show the selected learner folder in a read-only local web dashboard."""

import argparse
import hashlib
import threading
import time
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
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")
    root = Path.cwd()
    try:
        root, _ = data_location(root)
        views = ProgressViews(root)
        views.get(None)  # Diagnose damaged records before issuing a working dashboard URL.
        with ThreadingHTTPServer(("127.0.0.1", args.port), DashboardRequest) as server:
            server.views = views
            print(f"http://127.0.0.1:{server.server_port}/", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"Parlo could not open the learner dashboard in {root}: {exc}\n")


if __name__ == "__main__":
    main()
