"""Resolve the learner folder for commands launched in a Parlo project."""

import os
import re
from pathlib import Path

SETTING = "PARLO_DATA_DIR"


def project_setting(project):
    config = project / ".env"
    if not config.exists() and not config.is_symlink():
        return None
    if not config.is_file():
        raise ValueError(f"{config} must be a regular file")
    value = None
    with config.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            match = re.match(r"^\s*(?:export\s+)?PARLO_DATA_DIR\b(.*)$", line)
            if not match:
                continue
            if value is not None:
                raise ValueError(f"{config}:{number}: duplicate {SETTING}")
            assignment = match[1].strip()
            if not assignment.startswith("="):
                raise ValueError(f"{config}:{number}: expected {SETTING}=path")
            raw = assignment[1:].strip()
            if raw.startswith(("'", '"')):
                end = raw.find(raw[0], 1)
                if end < 0 or not re.fullmatch(r"\s*(?:#.*)?", raw[end + 1:]):
                    raise ValueError(f"{config}:{number}: invalid quoted {SETTING}")
                value = raw[1:end]
            else:
                value = re.split(r"\s+#", raw, maxsplit=1)[0].rstrip()
    return value


def data_location(project):
    """Return (absolute path, source) without creating or moving learner records."""
    if SETTING in os.environ:
        value, source = os.environ[SETTING], "environment"
    else:
        value, source = project_setting(project), ".env"
    if value is None:
        return project, "working_directory"
    if not value.strip():
        raise ValueError(f"{SETTING} in {source} needs a directory path")
    try:
        directory = (project / Path(value).expanduser()).resolve()
    except RuntimeError as exc:
        raise ValueError(f"could not resolve {SETTING} in {source}") from exc
    if not directory.is_dir():
        raise ValueError(f"{SETTING} in {source} must point to an existing directory: {directory}")
    return directory, source
