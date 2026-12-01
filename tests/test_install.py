import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.install import install, link


class InstallTest(unittest.TestCase):
    def test_update_archives_previous_lessons_once(self):
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            source = root / "new-skill"
            source.mkdir()
            (source / "SKILL.md").write_text("Shared tasks")
            plan = Path("lessons/outing/change-the-plan.md")
            (source / plan).parent.mkdir(parents=True)
            (source / plan).write_text("Find another time")
            target = root / ".agents/skills/parlo"
            lessons = target / "lessons"
            (lessons / "es").mkdir(parents=True)
            (lessons / "es/request_something.md").write_text("My edited lesson")
            (lessons / "custom.md").write_text("My own task")
            (target / "profile.json").write_text("learner data")

            with patch("builtins.print") as messages:
                install(source, target)
                self.assertEqual((target / plan).read_text(), "Find another time")
                install(source, target)

            self.assertFalse((lessons / "es").exists())
            self.assertEqual((target / plan).read_text(), "Find another time")
            archive, = (root / ".agents/parlo-backups").iterdir()
            self.assertFalse((archive / plan).exists())
            self.assertEqual((archive / "lessons/es/request_something.md").read_text(), "My edited lesson")
            self.assertEqual((archive / "lessons/custom.md").read_text(), "My own task")
            self.assertEqual((target / "profile.json").read_text(), "learner data")
            self.assertEqual((target / "SKILL.md").read_text(), "Shared tasks")
            messages.assert_any_call(f"Previous lessons, including local edits, moved to {archive / 'lessons'}")

    def test_install_leaves_a_linked_lesson_folder_alone(self):
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            source = root / "source"
            (source / "lessons").mkdir(parents=True)
            (source / "lessons/shared.md").write_text("New lesson")
            external = root / "elsewhere"
            external.mkdir()
            target = root / "target"
            target.mkdir()
            (target / "lessons").symlink_to(external, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "linked lesson path"):
                install(source, target)
            self.assertTrue((target / "lessons").is_symlink())
            self.assertEqual(list(external.iterdir()), [])

    def test_link_backs_up_a_copy_and_plain_install_switches_back(self):
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            source = root / "checkout/skills/parlo"
            (source / "lessons").mkdir(parents=True)
            (source / "SKILL.md").write_text("Live")
            target = root / ".agents/skills/parlo"
            target.mkdir(parents=True)
            (target / "custom.md").write_text("My edit")
            with patch("builtins.print"):
                link(source, target)
                self.assertEqual(target.resolve(), source.resolve())
                link(source, target)  # Relinking is harmless.
                archive, = (root / ".agents/parlo-backups").iterdir()
                self.assertEqual((archive / "parlo/custom.md").read_text(), "My edit")
                install(source, target)
            self.assertFalse(target.is_symlink())
            self.assertEqual((target / "SKILL.md").read_text(), "Live")
            self.assertEqual((source / "SKILL.md").read_text(), "Live")
