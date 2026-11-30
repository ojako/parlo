import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.install import install


class InstallTest(unittest.TestCase):
    def test_update_archives_previous_lessons_once(self):
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            source = root / "new-skill"
            source.mkdir()
            (source / "SKILL.md").write_text("Shared tasks")
            target = root / ".agents/skills/parlo"
            lessons = target / "lessons"
            (lessons / "es").mkdir(parents=True)
            (lessons / "es/request_something.md").write_text("My edited lesson")
            (lessons / "custom.md").write_text("My own task")
            (target / "profile.json").write_text("learner data")

            with patch("builtins.print") as messages:
                install(source, target)
                install(source, target)

            self.assertFalse(lessons.exists())
            archive, = (root / ".agents/parlo-backups").iterdir()
            self.assertEqual((archive / "lessons/es/request_something.md").read_text(), "My edited lesson")
            self.assertEqual((archive / "lessons/custom.md").read_text(), "My own task")
            self.assertEqual((target / "profile.json").read_text(), "learner data")
            self.assertEqual((target / "SKILL.md").read_text(), "Shared tasks")
            messages.assert_any_call(f"Previous lessons, including local edits, moved to {archive / 'lessons'}")
