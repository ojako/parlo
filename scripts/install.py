"""Install Parlo from a checkout and retire its original bundled lessons."""

import argparse
import shutil
import tempfile
from pathlib import Path


def backup_dir(destination, prefix):
    backups = destination.parent.parent / "parlo-backups"
    backups.mkdir(exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=backups))


def link(source, destination):
    """Point the installed skill at the checkout so every edit is live."""
    if destination.is_symlink():
        destination.unlink()
    elif destination.exists():
        backup = backup_dir(destination, "previous-install-") / destination.name
        destination.rename(backup)
        print(f"Previous installation, including local edits, moved to {backup}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.symlink_to(source, target_is_directory=True)
    print(f"Linked {destination} to {source}")


def install(source, destination):
    if destination.is_symlink():
        destination.unlink()  # Leaving linked mode: copy into a real folder, not onto the checkout.
    lessons = destination / "lessons"
    targets = [lessons, *(destination / path.relative_to(source) for path in (source / "lessons").rglob("*"))]
    for target in targets:
        if target.is_symlink():
            raise ValueError(f"Move the linked lesson path before installing Parlo: {target}")
    old_cards = ("es/request_something.md", "fr/arrange_plan.md")
    if any((lessons / card).is_file() for card in old_cards):
        backup = backup_dir(destination, "previous-lessons-") / "lessons"
        lessons.rename(backup)
        print(f"Previous lessons, including local edits, moved to {backup}")
    shutil.copytree(source, destination, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".DS_Store", "__pycache__"))
    print(f"Installed Parlo in {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--link", action="store_true",
                        help="link to this checkout instead of copying, for developing Parlo")
    args = parser.parse_args()
    try:
        (link if args.link else install)(Path(__file__).resolve().parents[1] / "skills" / "parlo",
                                         Path.home() / ".agents/skills/parlo")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
