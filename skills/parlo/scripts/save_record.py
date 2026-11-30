#!/usr/bin/env python3
"""Read or save Parlo records in the current learner folder (one writer)."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

SHARED = "learner_id explanation_language time_zone"
TRACK = "variety goals interaction_preferences"
PROFILE = f"schema_version language {SHARED} {TRACK}"
VARIETIES = {"es": "es-ES", "fr": "fr-FR"}
SESSION = "schema_version session_id observed_at language variety tutor_version session_status observations next_activity learner_note"
OBSERVATION = (
    "observation_id task_id task_version variant_id ability_id attempt result teaching_support "
    "interaction_conditions context evidence_basis evidence_quality evidence next_action review_on"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, required, optional=""):
    require(isinstance(obj, dict), "expected a JSON object")
    missing = set(required.split()) - obj.keys()
    require(not missing, f"missing fields: {', '.join(sorted(missing))}")
    extra = obj.keys() - set((required + " " + optional).split())
    require(not extra, f"unrecognised fields: {', '.join(sorted(extra))}")


def nonempty(value, name):
    require(isinstance(value, str) and value.strip(), f"{name} needs non-empty text")


def identifier(value, name):
    nonempty(value, name)
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", value), f"invalid {name}: use lowercase ASCII letters, digits, - or _")


def one_of(value, name, choices):
    require(value in choices.split(), f"{name} must be one of: {choices}")


def texts(values, name):
    require(isinstance(values, list), f"{name} must be a list")
    for value in values:
        nonempty(value, name)


def common(data):
    require(type(data["schema_version"]) is int and data["schema_version"] == 1, "unsupported schema_version")
    validate_language(data["language"])
    nonempty(data["variety"], "variety")


def validate_language(language):
    require(isinstance(language, str) and language in VARIETIES, "language must be es or fr")


def pick(obj, names):
    return {key: obj[key] for key in names.split()}


def shared_settings(profile):
    settings = pick(profile, SHARED)
    if profile.get("display_name") is not None:
        settings["display_name"] = profile["display_name"]
    return settings


def lesson_profile(document, language):
    """Project one language into the original CLI profile shape."""
    track = document["languages"].get(language, {
        "variety": VARIETIES[language], "goals": [], "interaction_preferences": {},
    })
    return {"schema_version": 1, "language": language, **shared_settings(document), **track}


def profile_document(profile, languages):
    return {
        "schema_version": 2, **shared_settings(profile), "active_language": profile["language"],
        "languages": {**languages, profile["language"]: pick(profile, TRACK)},
    }


def load_profile(data):
    """Upgrade legacy profiles in memory; a read never rewrites learner files."""
    require(isinstance(data, dict), "expected a profile object")
    if data.get("schema_version") == 1:
        validate_profile(data)
        return profile_document(data, {})
    fields(data, f"schema_version {SHARED} active_language languages", "display_name")
    require(type(data["schema_version"]) is int and data["schema_version"] == 2, "unsupported schema_version")
    validate_language(data["active_language"])
    languages = data["languages"]
    require(isinstance(languages, dict) and data["active_language"] in languages, "missing active language profile")
    for language, track in languages.items():
        validate_language(language)
        fields(track, TRACK)
        validate_profile(lesson_profile(data, language))
    return data


def validate_profile(profile):
    fields(profile, PROFILE, "display_name")
    if profile.get("display_name") is not None:
        nonempty(profile["display_name"], "display_name")
    common(profile)
    for key in ("learner_id", "explanation_language", "time_zone"):
        nonempty(profile[key], key)
    try:
        ZoneInfo(profile["time_zone"])
    except ZoneInfoNotFoundError:
        raise ValueError("time_zone needs an available IANA zone such as Europe/Madrid") from None
    texts(profile["goals"], "goals")
    require(profile["goals"], "at least one practical goal is required")
    prefs = profile["interaction_preferences"]
    require(isinstance(prefs, dict), "interaction_preferences must be an object")
    for key, value in prefs.items():
        nonempty(key, "preference name")
        nonempty(value, key)


def validate_observation(obs):
    fields(obs, OBSERVATION, "supersedes prior_session_id")
    for key in ("observation_id", "task_id", "variant_id", "ability_id"):
        identifier(obs[key], key)
    for key in ("task_version", "evidence", "next_action"):
        nonempty(obs[key], key)
    one_of(obs["attempt"], "attempt", "practice immediate_probe delayed_probe")
    one_of(obs["context"], "context", "practised_instance changed_instance")
    one_of(obs["evidence_basis"], "evidence_basis", "live_audio transcript typed_answer multimodal self_report")
    one_of(obs["evidence_quality"], "evidence_quality", "interpretable uncertain")
    if obs["evidence_quality"] == "uncertain":
        require(obs["result"] is None, "uncertain evidence needs a null result")
    else:
        one_of(obs["result"], "result", "achieved partly_achieved not_yet_achieved")
    for key in ("teaching_support", "interaction_conditions"):
        texts(obs[key], key)
    for support in obs["teaching_support"]:
        if not (support.startswith("other: ") and support[7:].strip()):
            one_of(support, "teaching_support", "opening_cue model translation visible_target_wording tutor_completion")
    if obs["evidence_basis"] == "self_report":
        require(obs["attempt"] == "practice", "self-report cannot serve as an observed probe")
    delayed = obs["attempt"] == "delayed_probe"
    require(delayed == ("prior_session_id" in obs), "only a delayed probe requires prior_session_id")
    if delayed:
        identifier(obs["prior_session_id"], "prior_session_id")
    if obs["review_on"] is not None:
        day = obs["review_on"]
        nonempty(day, "review_on")
        require(date.fromisoformat(day).isoformat() == day, "review_on needs YYYY-MM-DD")
    if "supersedes" in obs:
        ref = obs["supersedes"]
        fields(ref, "session_id observation_id")
        for key in ref:
            identifier(ref[key], key)


def observed_time(session):
    value = session["observed_at"]
    nonempty(value, "observed_at")
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(instant.utcoffset() is not None and "T" in value, "observed_at needs a timestamp with a UTC offset")
    return instant


def validate_session(session):
    fields(session, SESSION)
    common(session)
    identifier(session["session_id"], "session_id")
    observed_time(session)
    one_of(session["session_status"], "session_status", "completed ended_early")
    nonempty(session["tutor_version"], "tutor_version")
    nonempty(session["next_activity"], "next_activity")
    if session["learner_note"] is not None:
        nonempty(session["learner_note"], "learner_note")
    observations = session["observations"]
    require(isinstance(observations, list), "observations must be a list")
    seen = set()
    for obs in observations:
        validate_observation(obs)
        key = obs["observation_id"]
        require(key not in seen, f"duplicate observation_id {key}")
        seen.add(key)


def parse_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"duplicate JSON key {key}")
            result[key] = value
        return result

    return json.loads(raw, object_pairs_hook=unique)


def render(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)


def safe_path(path, directory=False):
    """Only called for fixed local names or validated, single-component IDs."""
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return path
    allowed = stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)
    require(allowed, f"expected a plain {'directory' if directory else 'file'} at {path}")
    return path


def read_profile(root):
    path = safe_path(root / "profile.json")
    if not path.exists():
        return None, "new"
    try:
        raw = path.read_bytes()
        profile = load_profile(parse_json(raw.decode("utf-8")))
    except ValueError as exc:
        raise ValueError(f"repair {path}: {exc}") from exc
    return profile, hashlib.sha256(raw).hexdigest()


def read_note(path):
    safe_path(path)
    try:
        content = path.read_text(encoding="utf-8")
        block = re.fullmatch(r"```json\n(.*?)\n```(?:\n(.*))?", content, re.DOTALL)
        require(block, "begin the note with one fenced json block")
        session = parse_json(block[1])
        validate_session(session)
        require(path.stem == session["session_id"], "session_id disagrees with filename")
        return session, (block[2] or "").strip()
    except ValueError as exc:
        raise ValueError(f"repair {path}: {exc}") from exc


def read_history(root, languages):
    directory = safe_path(root / "sessions", directory=True)
    if not directory.exists():
        return []
    notes = []
    for path in sorted(directory.iterdir()):
        if path.suffix == ".md":
            session, note = read_note(path)
            require(session["language"] in languages, f"repair missing profile.json language for {path}")
            notes.append({"record": session, "note": note})
    notes.sort(key=lambda item: observed_time(item["record"]))
    validate_links([item["record"] for item in notes])
    return notes


def validate_links(sessions):
    by_id = {s["session_id"]: s for s in sessions}
    require(len(by_id) == len(sessions), "duplicate session ID")
    replaced = set()
    for session in sessions:
        for obs in session["observations"]:
            where = f"{session['session_id']}.md / {obs['observation_id']}"
            if "supersedes" in obs:
                ref = obs["supersedes"]
                key = (ref["session_id"], ref["observation_id"])
                require(key not in replaced, f"{where}: already superseded, amend the latest correction")
                _, candidates = earlier_target(by_id, session, obs, key[0], where)
                require(any(old["observation_id"] == key[1] for old in candidates),
                        f"{where}: no such observation to correct")
                replaced.add(key)
            if "prior_session_id" in obs:
                earlier, candidates = earlier_target(by_id, session, obs, obs["prior_session_id"], where)
                local = observed_time(session)
                prior_local = observed_time(earlier).astimezone(local.tzinfo)
                require(prior_local.date() < local.date(), f"{where}: delayed probe requires a later day")
                require(any(old["evidence_basis"] != "self_report" for old in candidates),
                        f"{where}: no prior observed practice of this ability")


def earlier_target(by_id, session, obs, source_id, where):
    earlier = by_id.get(source_id)
    require(earlier is not None and observed_time(earlier) < observed_time(session),
            f"{where}: reference requires an earlier saved session")
    require(earlier["language"] == session["language"], f"{where}: reference crosses languages")
    require(earlier["variety"] == session["variety"], f"{where}: reference crosses varieties")
    candidates = [old for old in earlier["observations"]
                  if old["task_id"] == obs["task_id"] and old["ability_id"] == obs["ability_id"]]
    return earlier, candidates


def atomic_write(path, content, before_publish):
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    staging = Path(temp.name)
    try:
        with temp as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        before_publish()
        os.replace(staging, path)
        require(safe_path(path).read_bytes() == content, f"could not confirm saved contents of {path}")
    finally:
        staging.unlink(missing_ok=True)


def save_profile(root, patch, expected):
    fields(patch, "", f"{PROFILE} display_name")
    profile, token = read_profile(root)
    require(expected == token, "profile changed: reread history and reconcile the requested edit")
    if profile is None:
        read_history(root, {})  # An orphaned lesson needs its original profile restored.
    language = patch.get("language", profile["active_language"] if profile else None)
    validate_language(language)
    merged = lesson_profile(profile, language) if profile else {
        "schema_version": 1, "language": language, "variety": VARIETIES[language], "interaction_preferences": {},
    }
    preferences = merged["interaction_preferences"]
    merged.update(patch)
    if isinstance(patch.get("interaction_preferences"), dict):
        merged["interaction_preferences"] = {**preferences, **patch["interaction_preferences"]}
    validate_profile(merged)
    document = profile_document(merged, profile["languages"] if profile else {})
    path = root / "profile.json"

    def check_revision():
        require(read_profile(root)[1] == expected, "profile changed during save: reread it")

    atomic_write(path, (render(document) + "\n").encode("utf-8"), check_revision)
    return path


def save_session(root, payload):
    fields(payload, "record", "note")
    session = payload["record"]
    validate_session(session)
    note = payload.get("note", "")
    require(isinstance(note, str), "note must be text")
    directory = safe_path(root / "sessions", directory=True)
    path = safe_path(directory / (session["session_id"] + ".md"))
    if path.exists():
        require(read_note(path) == (session, note.strip()), f"conflict: existing session differs at {path}")
        return path
    profile, _ = read_profile(root)
    require(profile is not None, "create profile.json before saving a session")
    require(session["language"] == profile["active_language"], "select the session language in the profile first")
    history = read_history(root, profile["languages"])
    validate_links([entry["record"] for entry in history] + [session])
    directory.mkdir(mode=0o700, exist_ok=True)

    def check_destination():
        safe_path(directory, directory=True)
        require(not safe_path(path).exists(), f"session appeared during save at {path}; retry")

    content = f"```json\n{render(session)}\n```\n"
    if note.strip():
        content += "\n" + note.strip() + "\n"
    atomic_write(path, content.encode("utf-8"), check_destination)
    return path


def learner_history(root, language):
    profile, token = read_profile(root)
    languages = profile["languages"] if profile else {}
    notes = read_history(root, languages)
    active = profile["active_language"] if profile else None
    selected = language or active
    return {
        "active_language": active,
        "saved_languages": list(languages),
        "profile": lesson_profile(profile, selected) if profile else None,
        "profile_revision": token,
        "sessions": [item for item in notes if item["record"]["language"] == selected],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    history = commands.add_parser("history", help="read the selected language's profile and sessions")
    history.add_argument("--language", choices=VARIETIES, help="preview this language without changing the selection")
    profile = commands.add_parser("profile", help="merge a JSON profile patch from stdin")
    profile.add_argument("--expected", required=True, help="profile revision from history, or new")
    commands.add_parser("session", help="save a JSON {record, note?} object from stdin")
    args = parser.parse_args()
    try:
        root = Path.cwd().resolve(strict=True)
        if args.command == "history":
            print(render(learner_history(root, args.language)))
        else:
            payload = parse_json(sys.stdin.buffer.read().decode("utf-8"))
            if args.command == "profile":
                path = save_profile(root, payload, args.expected)
            else:
                path = save_session(root, payload)
            print(f"Confirmed {path}")
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"Parlo could not confirm {args.command} in {Path.cwd()}: {exc}\n")


if __name__ == "__main__":
    main()
