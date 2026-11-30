#!/usr/bin/env python3
"""Read or save Parlo records in the configured learner folder (one writer)."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import unicodedata
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from course import course_view
from data_location import data_location

SHARED = "learner_id explanation_language time_zone"
OPTIONAL_SHARED = "display_name interests"
TRACK = "variety goals interaction_preferences"
PROFILE = f"schema_version language {SHARED} {TRACK}"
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
    require(isinstance(language, str) and re.fullmatch(r"[a-z]{2,3}", language),
            "language needs a lowercase two- or three-letter language code, such as ja or yue")


def pick(obj, names):
    return {key: obj[key] for key in names.split()}


def shared_settings(profile):
    settings = pick(profile, SHARED)
    if profile.get("display_name") is not None:
        settings["display_name"] = profile["display_name"]
    if "interests" in profile:
        settings["interests"] = profile["interests"]
    return settings


def lesson_profile(document, language):
    """Project one language into the original CLI profile shape."""
    track = document["languages"].get(language, {
        "variety": language, "goals": [], "interaction_preferences": {},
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
    fields(data, f"schema_version {SHARED} active_language languages", OPTIONAL_SHARED)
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
    fields(profile, PROFILE, OPTIONAL_SHARED)
    if profile.get("display_name") is not None:
        nonempty(profile["display_name"], "display_name")
    if "interests" in profile:
        texts(profile["interests"], "interests")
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
    if "lesson_notes" in prefs:
        one_of(prefs["lesson_notes"], "interaction_preferences.lesson_notes", "as_we_go at_finish")


def term_key(term):
    return unicodedata.normalize("NFC", term.strip()).casefold()


def validate_terms(terms):
    require(isinstance(terms, list), "terms must be a list")
    seen = set()
    for item in terms:
        fields(item, "term", "meaning")
        nonempty(item["term"], "term")
        if "meaning" in item:
            nonempty(item["meaning"], "meaning")
        key = term_key(item["term"])
        require(key not in seen, f"duplicate term in observation: {item['term']}")
        seen.add(key)


def validate_observation(obs):
    fields(obs, OBSERVATION, "supersedes prior_session_id terms")
    if "terms" in obs:
        validate_terms(obs["terms"])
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
    one_of(session["session_status"], "session_status", "completed ended_early in_progress")
    nonempty(session["tutor_version"], "tutor_version")
    nonempty(session["next_activity"], "next_activity")
    if session["learner_note"] is not None:
        nonempty(session["learner_note"], "learner_note")
    observations = session["observations"]
    require(isinstance(observations, list), "observations must be a list")
    seen = set()
    if session["session_status"] == "in_progress":
        require(observations, "a checkpoint needs an observation")
    for index, obs in enumerate(observations):
        try:
            validate_observation(obs)
        except ValueError as exc:
            raise ValueError(f"observations[{index}]: {exc}") from exc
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

    def reject_constant(token):
        raise ValueError(f"invalid JSON number: {token}")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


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
        raw = path.read_bytes()
        content = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        block = re.fullmatch(r"```json\n(.*?)\n```(?:\n(.*))?", content, re.DOTALL)
        require(block, "begin the note with one fenced json block")
        session = parse_json(block[1])
        validate_session(session)
        require(path.stem == session["session_id"], "session_id disagrees with filename")
        entry = {"record": session, "note": (block[2] or "").strip()}
        if session["session_status"] == "in_progress":
            entry["revision"] = hashlib.sha256(raw).hexdigest()
        return entry
    except ValueError as exc:
        raise ValueError(f"repair {path}: {exc}") from exc


def read_history(root, languages):
    directory = safe_path(root / "sessions", directory=True)
    if not directory.exists():
        return []
    notes = []
    for path in sorted(directory.iterdir()):
        if path.suffix == ".md":
            entry = read_note(path)
            require(entry["record"]["language"] in languages, f"repair missing profile.json language for {path}")
            notes.append(entry)
    notes.sort(key=lambda item: observed_time(item["record"]))
    validate_links([item["record"] for item in notes])
    return notes


def validate_links(sessions):
    by_id = {s["session_id"]: s for s in sessions}
    require(len(by_id) == len(sessions), "duplicate session ID")
    replaced = set()
    open_languages = set()
    for session in sessions:
        if session["session_status"] == "in_progress":
            language = session["language"]
            require(language not in open_languages, f"resume the existing in-progress {language} session first")
            open_languages.add(language)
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
    require(earlier["session_status"] != "in_progress", f"{where}: finish the referenced session first")
    require(earlier["language"] == session["language"], f"{where}: reference crosses languages")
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
    fields(patch, "", f"{PROFILE} {OPTIONAL_SHARED}")
    profile, token = read_profile(root)
    require(expected == token, "profile changed: reread history and reconcile the requested edit")
    if profile is None:
        read_history(root, {})  # An orphaned lesson needs its original profile restored.
    language = patch.get("language", profile["active_language"] if profile else None)
    validate_language(language)
    merged = lesson_profile(profile, language) if profile else {
        "schema_version": 1, "language": language, "variety": language, "interaction_preferences": {},
    }
    preferences = merged["interaction_preferences"]
    merged.update(patch)
    if isinstance(patch.get("interaction_preferences"), dict):
        for key, value in patch["interaction_preferences"].items():
            nonempty(key, "preference name")
            if value is None:
                preferences.pop(key, None)
            else:
                preferences[key] = value
        merged["interaction_preferences"] = preferences
    validate_profile(merged)
    document = profile_document(merged, profile["languages"] if profile else {})
    path = root / "profile.json"

    def check_revision():
        require(read_profile(root)[1] == expected, "profile changed during save: reread it")

    atomic_write(path, (render(document) + "\n").encode("utf-8"), check_revision)
    return path


def check_open_revision(entry, expected):
    require(entry is not None and entry.get("revision") == expected,
            "session changed: reread history before editing the in-progress session")


def save_session(root, payload, expected="new", checkpoint=False):
    fields(payload, "record", "note")
    session = payload["record"]
    validate_session(session)
    require((session["session_status"] == "in_progress") == checkpoint,
            "use checkpoint for in_progress or session for completed or ended_early")
    note = payload.get("note", "")
    require(isinstance(note, str), "note must be text")
    directory = safe_path(root / "sessions", directory=True)
    path = safe_path(directory / (session["session_id"] + ".md"))
    existing = read_note(path) if path.exists() else None
    if existing:
        if "note" not in payload and expected != "new":
            note = existing["note"]
        if existing["record"] == session and existing["note"] == note.strip():
            return path
        require("revision" in existing, f"conflict: existing session differs at {path}")
        check_open_revision(existing, expected)
        previous = existing["record"]
        for key in ("observed_at", "language", "variety"):
            require(previous[key] == session[key], f"keep the in-progress session's {key}")
        attempts = previous["observations"]
        require(session["observations"][:len(attempts)] == attempts,
                "preserve recorded observations and append fresh attempts")
    else:
        require(expected == "new", "session no longer exists: reread history")
    profile, _ = read_profile(root)
    require(profile is not None, "create profile.json before saving a session")
    require(session["language"] == profile["active_language"], "select the session language in the profile first")
    history = read_history(root, profile["languages"])
    other_sessions = [entry["record"] for entry in history if entry["record"]["session_id"] != session["session_id"]]
    validate_links(other_sessions + [session])
    directory.mkdir(mode=0o700, exist_ok=True)

    def check_destination():
        safe_path(directory, directory=True)
        if existing:
            check_open_revision(read_note(path), expected)
        else:
            require(not safe_path(path).exists(), f"session appeared during save at {path}; retry")

    content = f"```json\n{render(session)}\n```\n"
    if note.strip():
        content += "\n" + note.strip() + "\n"
    atomic_write(path, content.encode("utf-8"), check_destination)
    return path


def discard_checkpoint(root, session_id, expected):
    identifier(session_id, "session_id")
    directory = safe_path(root / "sessions", directory=True)
    path = safe_path(directory / (session_id + ".md"))
    profile, _ = read_profile(root)
    require(profile is not None, "missing learner profile")
    read_history(root, profile["languages"])  # Validate references before removal.
    if path.exists():
        entry = read_note(path)
        require(entry["record"]["language"] == profile["active_language"], "select the session language first")
        check_open_revision(entry, expected)
        path.unlink()
    return path


@contextmanager
def writer(root):
    """Serialise POSIX helpers on the learner directory without leaving a lock file."""
    if os.name != "posix":
        yield  # The learner folder's single-writer contract applies on other hosts.
        return
    import fcntl

    descriptor = os.open(root, os.O_RDONLY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def lint_records(root):
    """Collect file errors in one pass, then check relationships among readable records."""
    errors = []
    sessions = []
    languages = None
    try:
        profile, _ = read_profile(root)
        languages = profile["languages"] if profile else {}
    except (ValueError, OSError, RecursionError) as exc:
        errors.append(str(exc))
    try:
        directory = safe_path(root / "sessions", directory=True)
        paths = sorted(path for path in directory.iterdir() if path.suffix == ".md") if directory.exists() else []
        for path in paths:
            try:
                session = read_note(path)["record"]
                if languages is not None:
                    require(session["language"] in languages, f"{path}: language missing from profile.json")
                sessions.append(session)
            except (ValueError, OSError, RecursionError) as exc:
                errors.append(str(exc))
        validate_links(sessions)
    except (ValueError, OSError, RecursionError) as exc:
        errors.append(str(exc))
    if errors:
        raise ValueError("\n".join(errors))
    return len(languages), len(sessions)


def learner_history(root, language):
    if language is not None:
        validate_language(language)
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


def vocabulary_summary(events):
    """Count explicitly tagged attempts and retain evidence from the latest one."""
    vocabulary = {}
    for event in reversed(events):
        obs = event["observation"]
        if obs["evidence_quality"] != "interpretable" or obs["evidence_basis"] == "self_report":
            continue
        for item in obs.get("terms", []):
            key = (event["variety"], term_key(item["term"]))
            if key not in vocabulary:
                vocabulary[key] = {
                    **pick(event, "session_id observed_at variety"),
                    **pick(obs, "evidence evidence_basis teaching_support result"),
                    "term": item["term"].strip(), "count": 0,
                }
            entry = vocabulary[key]
            if "meaning" not in entry and "meaning" in item:
                entry["meaning"] = item["meaning"].strip()
            entry["count"] += 1
    return list(vocabulary.values())


def learner_today(profile):
    return datetime.now(ZoneInfo(profile["time_zone"]) if profile else None).date()


def progress_summary(history, today=None):
    """Project corrected evidence onto its original visit for the tutor and UI."""
    today = (today or learner_today(history["profile"])).isoformat()
    slots = {}
    events = []
    recent_next_activity = None
    for entry in history["sessions"]:
        record = entry["record"]
        observations = record["observations"]
        if not observations or any("supersedes" not in obs for obs in observations):
            recent_next_activity = record["next_activity"]
        for observation in observations:
            key = (record["session_id"], observation["observation_id"])
            source = observation.get("supersedes")
            if source:
                index = slots[(source["session_id"], source["observation_id"])]
                events[index]["observation"] = observation
            else:
                index = len(events)
                events.append({
                    "session_id": record["session_id"], "observed_at": record["observed_at"],
                    "variety": record["variety"], "observation": observation,
                })
            slots[key] = index

    abilities = {}
    variants = {}
    for event in events:
        obs = event["observation"]
        if obs["evidence_basis"] == "self_report":
            continue
        # Keyed by language (history is already filtered): a later change of variety keeps the evidence.
        key = (obs["task_id"], obs["ability_id"])
        ability = abilities.setdefault(key, {
            "task_id": obs["task_id"], "ability_id": obs["ability_id"],
            "latest": None, "latest_uncertain": None, "fresh_variant": False,
        })
        seen = variants.setdefault(key, set())
        if obs["evidence_quality"] == "interpretable":
            ability["latest"] = event
            ability["latest_uncertain"] = None
            # The helper, not the tutor's label, decides whether this situation was new to the learner.
            ability["fresh_variant"] = bool(seen - {obs["variant_id"]})
        else:
            ability["latest_uncertain"] = event
        seen.add(obs["variant_id"])
    for ability in abilities.values():
        # Only the latest recommendation counts; a null date leaves the timing to the tutor.
        planned = ability["latest"] and ability["latest"]["observation"]["review_on"]
        ability["due"] = bool(planned) and planned <= today
    open_session = next((
        {"session_id": entry["record"]["session_id"], "revision": entry["revision"]}
        for entry in history["sessions"] if "revision" in entry
    ), None)
    summary = {
        "today": today, "active_language": history["active_language"], "saved_languages": history["saved_languages"],
        "profile": history["profile"], "profile_revision": history["profile_revision"],
        "open_session": open_session, "abilities": list(abilities.values()),
        "recent_next_activity": recent_next_activity, "vocabulary": vocabulary_summary(events),
    }
    summary["course"] = course_view(history, summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("location", help="show the resolved learner folder and configuration source")
    commands.add_parser("lint", help="strictly validate learner files without modifying them")
    for name, help_text in (("history", "read full lesson history"), ("progress", "read current ability evidence")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--language", metavar="CODE", help="preview a language without switching (e.g. ja)")
    profile = commands.add_parser("profile", help="merge a JSON profile patch from stdin")
    profile.add_argument("--expected", required=True, help="profile revision from history, or new")
    for name, help_text in (("session", "finish a lesson"), ("checkpoint", "save an in-progress lesson")):
        command = commands.add_parser(name, help=help_text + " with JSON {record, note?} from stdin")
        command.add_argument("--expected", default="new", help="in-progress revision from history, or new")
    discard = commands.add_parser("discard", help="discard an in-progress lesson")
    discard.add_argument("session_id")
    discard.add_argument("--expected", required=True, help="in-progress revision from history")
    args = parser.parse_args()
    root = Path.cwd()
    try:
        root, source = data_location(root)
        if args.command == "location":
            print(render({"data_dir": str(root), "source": source}))
            return
        if args.command == "lint":
            tracks, count = lint_records(root)
            print(f"Records valid: {tracks} language track(s), {count} session note(s) in {root}")
            return
        if args.command in ("history", "progress"):
            history = learner_history(root, args.language)
            print(render(progress_summary(history) if args.command == "progress" else history))
            return
        payload = None if args.command == "discard" else parse_json(sys.stdin.buffer.read().decode("utf-8"))
        with writer(root):
            if args.command == "discard":
                path = discard_checkpoint(root, args.session_id, args.expected)
                print(f"Discarded {path}")
                return
            if args.command == "profile":
                path = save_profile(root, payload, args.expected)
            else:
                path = save_session(root, payload, args.expected, checkpoint=args.command == "checkpoint")
            print(f"Confirmed {path}")
            if args.command != "session":  # The next write needs this; a closed session takes no more.
                print(f"Revision {hashlib.sha256(path.read_bytes()).hexdigest()}")
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"Parlo could not confirm {args.command} in {root}: {exc}\n")


if __name__ == "__main__":
    main()
