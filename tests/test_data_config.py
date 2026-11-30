"""Exercise records directory selection through both installed script entry points."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_save_record import HELPER, profile, session


class DataDirectoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "project"
        self.project.mkdir()
        self.records = self.project.parent / "Mis lecciones"
        self.records.mkdir()
        self.dotenv = self.project / ".env"

    def command(self, *args, data=None, directory=None, script=HELPER, success=True):
        environment = os.environ.copy()
        environment.pop("PARLO_DATA_DIR", None)
        if directory is not None:
            environment["PARLO_DATA_DIR"] = str(directory)
        result = subprocess.run(
            [sys.executable, str(script), *args], cwd=self.project, env=environment,
            input=json.dumps(data), capture_output=True, text=True, encoding="utf-8", timeout=10,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def test_dotenv_redirects_lesson_and_preserves_previous_records(self):
        self.command("profile", "--expected", "new", data=dict(profile(), learner_id="Original"))
        original = (self.project / "profile.json").read_bytes()
        self.dotenv.write_text('PARLO_DATA_DIR="../Mis lecciones"\n', encoding="utf-8")
        self.command("profile", "--expected", "new", data=profile())
        self.command("session", data={"record": session()})

        self.assertEqual(json.loads(self.command("history").stdout)["sessions"][0]["record"], session())
        self.assertIn("1 session note", self.command("lint").stdout)
        self.assertTrue((self.records / "sessions/trip-1.md").is_file())
        self.assertFalse((self.project / "sessions").exists())
        self.assertEqual((self.project / "profile.json").read_bytes(), original)

        self.dotenv.unlink()
        self.assertEqual(json.loads(self.command("history").stdout)["profile"]["learner_id"], "Original")

    def test_environment_override_takes_precedence_and_expands_home(self):
        self.dotenv.write_text("PARLO_DATA_DIR=missing\n", encoding="utf-8")
        home_path = "~/" + os.path.relpath(self.records, Path.home())
        self.command("profile", "--expected", "new", directory=home_path, data=profile())
        self.assertTrue((self.records / "profile.json").is_file())
        self.assertFalse((self.project / "profile.json").exists())

    def test_invalid_destinations_fail_without_using_current_folder(self):
        for value in ("", "missing", ".env"):
            with self.subTest(value=value):
                self.dotenv.write_text(f'PARLO_DATA_DIR="{value}"\n', encoding="utf-8")
                self.command("profile", "--expected", "new", data=profile(), success=False)
                self.assertEqual(list(self.project.iterdir()), [self.dotenv])

    def test_dashboard_checks_configured_records_before_opening_socket(self):
        self.dotenv.write_text('PARLO_DATA_DIR="../Mis lecciones"\n', encoding="utf-8")
        (self.records / "profile.json").write_text("{invalid", encoding="utf-8")
        result = self.command(script=HELPER.with_name("dashboard.py"), success=False)
        self.assertIn(str((self.records / "profile.json").resolve()), result.stderr)
        self.assertNotIn("http://", result.stdout)
