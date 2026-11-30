"""Install Parlo from a checkout and retire its original bundled lessons."""

import shutil
import tempfile
from pathlib import Path


def install(source, destination):
    shutil.copytree(source, destination, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".DS_Store", "__pycache__"))
    lessons = destination / "lessons"
    old_cards = ("es/request_something.md", "fr/arrange_plan.md")
    if not lessons.is_symlink() and any((lessons / card).is_file() for card in old_cards):
        backups = destination.parent.parent / "parlo-backups"
        backups.mkdir(exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix="previous-lessons-", dir=backups)) / "lessons"
        lessons.rename(backup)
        print(f"Previous lessons, including local edits, moved to {backup}")
    print(f"Installed Parlo in {destination}")


if __name__ == "__main__":
    install(Path(__file__).resolve().parents[1] / "skills" / "parlo", Path.home() / ".agents/skills/parlo")
