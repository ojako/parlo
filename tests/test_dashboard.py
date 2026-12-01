"""Serve real dashboard requests over a socket pair without opening a public port."""

import importlib
import json
import socket
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPResponse
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from test_save_record import HELPER, profile, session

with patch.object(sys, "path", [str(HELPER.parent), *sys.path]):
    dashboard = importlib.import_module("dashboard")
    records = importlib.import_module("save_record")


class DashboardTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.server = SimpleNamespace(server_port=8123, views=dashboard.ProgressViews(self.root))

    def request(self, path, *, host="127.0.0.1:8123", etag=None, method="GET"):
        client, server = socket.socketpair()
        with client, server, ThreadPoolExecutor(max_workers=1) as pool:
            client.settimeout(5)
            server.settimeout(5)
            headers = f"Host: {host}\r\n"
            if etag:
                headers += f"If-None-Match: {etag}\r\n"
            client.sendall(f"{method} {path} HTTP/1.0\r\n{headers}\r\n".encode("ascii"))
            task = pool.submit(dashboard.DashboardRequest, server, ("127.0.0.1", 54321), self.server)
            with HTTPResponse(client) as response:
                response.begin()
                body = response.read()
                task.result()
                return response.status, response.headers, body

    def test_cached_language_view_refreshes_on_saves_and_manual_edits(self):
        empty = json.loads(self.request("/api/progress")[2])
        self.assertIsNone(empty["profile"])
        self.assertEqual(empty["course"]["mode"], "preview")
        self.assertEqual(list(self.root.iterdir()), [])
        learner = profile()
        learner["interaction_preferences"]["course"] = "outing"
        records.save_profile(self.root, learner, "new")
        record = session()
        records.save_session(self.root, {"record": record})
        with patch.object(dashboard, "learner_history", wraps=records.learner_history) as read:
            status, headers, body = self.request("/api/progress?language=es")
            self.assertEqual(status, 200)
            view = json.loads(body)
            self.assertEqual(view["sessions"][0]["record"], record)
            self.assertEqual(view["abilities"][0]["latest"]["session_id"], record["session_id"])
            self.assertEqual(view["recent_next_activity"], record["next_activity"])
            self.assertEqual(view["course"]["mode"], "selected")
            status, _, body = self.request("/api/progress?language=es", etag=headers["ETag"])
            self.assertEqual((status, body), (304, b""))
            self.assertEqual(read.call_count, 1)

            path = self.root / "sessions/trip-1.md"
            path.write_text(path.read_text(encoding="utf-8") + "\nHandwritten note.\n", encoding="utf-8")
            status, _, body = self.request("/api/progress?language=es", etag=headers["ETag"])
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body)["sessions"][0]["note"], "Handwritten note.")
            self.assertEqual(read.call_count, 2)

        french = json.loads(self.request("/api/progress?language=fr")[2])
        self.assertEqual(french["profile"]["language"], "fr")
        self.assertEqual(french["active_language"], "es")
        self.assertEqual(french["sessions"], [])
        self.assertEqual(french["abilities"], [])
        self.assertEqual(french["course"]["mode"], "preview")
        records.save_profile(self.root, {"language": "ar", "goals": ["طلب القهوة"]}, french["profile_revision"])
        arabic = json.loads(self.request("/api/progress")[2])
        self.assertEqual(arabic["active_language"], "ar")
        self.assertCountEqual(arabic["saved_languages"], ["es", "ar"])
        self.assertEqual(arabic["profile"]["goals"], ["طلب القهوة"])
        spanish = json.loads(self.request("/api/progress?language=es")[2])
        self.assertEqual(spanish["active_language"], "ar")
        self.assertEqual(spanish["sessions"][0]["record"], record)
        self.assertEqual(self.request("/api/progress?language=yue")[0], 200)
        path.write_text("unreadable", encoding="utf-8")
        self.assertEqual(self.request("/api/progress?language=es", etag=headers["ETag"])[0], 409)

    def test_only_dashboard_assets_and_local_reads_are_served(self):
        for route in ("/profile.json", "/sessions/trip-1.md", "/../SKILL.md"):
            self.assertEqual(self.request(route)[0], 404)
        for query in ("?language=../de", "?language=", "?language=fr&language=es", "?file=profile.json"):
            self.assertEqual(self.request("/api/progress" + query)[0], 400)
        self.assertEqual(self.request("/api/progress", host="other.example:8123")[0], 403)
        self.assertEqual(self.request("/api/progress", method="POST")[0], 501)
        for route, (name, mime) in dashboard.ASSETS.items():
            status, headers, body = self.request(route)
            self.assertEqual(status, 200, name)
            self.assertEqual(headers.get_content_type(), mime)
            self.assertIsNone(headers.get("Access-Control-Allow-Origin"))
            self.assertEqual(body, (dashboard.ASSET_DIR / name).read_bytes())

    def test_running_finds_only_a_live_server_for_the_same_folder(self):
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        with patch.object(dashboard, "STATE_DIR", Path(state.name)):
            self.assertIsNone(dashboard.running(self.root))
            server = dashboard.ThreadingHTTPServer(("127.0.0.1", 0), dashboard.DashboardRequest)
            self.addCleanup(server.server_close)
            server.views = self.server.views
            server.identity = {"pid": 1, "port": server.server_port, "code": "old", "root": str(self.root)}
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(server.shutdown)
            Path(state.name).mkdir(exist_ok=True)
            dashboard.state_path(self.root).write_text(json.dumps(server.identity))
            self.assertEqual(dashboard.running(self.root), server.identity)
            dashboard.state_path(self.root).write_text(json.dumps({**server.identity, "pid": 2}))
            self.assertIsNone(dashboard.running(self.root))
