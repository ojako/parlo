"""Exercise the same stdin, working directory and files used by installed lessons."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parents[1] / "skills/parlo/scripts/save_record.py"


def profile():
    return {
        "schema_version": 1, "learner_id": "Sol", "language": "es", "variety": "es-ES",
        "goals": ["Usar el autobús"], "explanation_language": "English", "time_zone": "Europe/Madrid",
        "interaction_preferences": {"pace": "slow", "correction": "at pauses"},
    }


def session():
    return {
        "schema_version": 1, "session_id": "trip-1", "observed_at": "2026-11-29T15:00:00+01:00",
        "language": "es", "variety": "es-ES", "tutor_version": "0.1.0", "session_status": "completed",
        "observations": [{
            "observation_id": "q", "task_id": "check_exception", "task_version": "1",
            "ability_id": "formulate_exception_question", "variant_id": "bus_saturday",
            "attempt": "practice", "result": "achieved", "teaching_support": ["opening_cue"],
            "interaction_conditions": ["reply captions visible"], "context": "changed_instance",
            "evidence_basis": "transcript", "evidence_quality": "interpretable",
            "evidence": "Preguntó por el sábado con una pista.", "next_action": "Try a new day without a cue.",
            "review_on": None,
        }],
        "next_activity": "Ask about a different day.", "learner_note": "Más despacio, por favor.",
    }


class RecordsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.environment = os.environ.copy()
        self.environment.pop("PARLO_DATA_DIR", None)
        self.root = Path(temp.name) / "learner"
        self.root.mkdir()
        self.command("profile", "--expected", "new", data=profile())

    def command(self, *args, data=None, raw=None, error=None):
        result = subprocess.run(
            [sys.executable, str(HELPER), *args], cwd=self.root, env=self.environment,
            input=raw if raw is not None else json.dumps(data, ensure_ascii=False),
            capture_output=True, text=True, encoding="utf-8",
        )
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Confirmed", result.stdout)
        return result.stdout

    def save(self, record, **kwargs):
        self.command("session", data={"record": record}, **kwargs)

    def history(self):
        return json.loads(self.command("history"))

    def test_unicode_round_trip_and_idempotent_retry(self):
        payload = {"record": session(), "note": "El sábado · próxima vez"}
        self.command("session", data=payload)
        path = self.root / "sessions/trip-1.md"
        original = path.read_bytes()
        self.assertIn("Preguntó".encode(), original)
        modified = path.stat().st_mtime_ns
        self.command("session", data=payload)
        self.assertEqual(modified, path.stat().st_mtime_ns)
        self.assertEqual(self.history()["sessions"], [payload])
        self.assertEqual(self.history()["profile"], profile())
        self.assertEqual(json.loads(self.command("progress"))["vocabulary"], [])

        payload["note"] = "Different note"
        self.command("session", data=payload, error="conflict")
        self.assertEqual(path.read_bytes(), original)

    def test_early_end_without_observations(self):
        record = session()
        record.update(session_status="ended_early", observations=[])
        self.save(record)
        self.assertEqual(self.history()["sessions"][0]["record"], record)

    def test_checkpoint_recovers_appends_and_finishes_once(self):
        draft = dict(session(), session_status="in_progress")
        payload = {"record": draft, "note": "First attempt"}
        printed = self.command("checkpoint", data=payload).split()[-1]
        first = self.history()["sessions"][0]
        revision = first["revision"]
        self.assertEqual(printed, revision)  # A follow-up write needs no history read.
        self.assertEqual(json.loads(self.command("progress"))["open_session"],
                         {"session_id": "trip-1", "revision": revision})
        self.assertEqual(first["record"], draft)
        self.command("checkpoint", data=payload)  # Retry after an interrupted confirmation.
        self.command("checkpoint", data={"record": dict(draft, session_id="parallel")}, error="resume")
        self.command("checkpoint", "--expected", revision,
                     data={"record": dict(draft, language="fr")}, error="keep the in-progress")
        changed = dict(draft, next_activity="Check the Saturday return service.")
        next_revision = self.command("checkpoint", "--expected", revision, data={"record": changed}).split()[-1]
        self.command("session", "--expected", revision, data={"record": session()}, error="reread history")
        self.command("discard", "trip-1", "--expected", revision, error="reread history")

        revision = self.history()["sessions"][0]["revision"]
        self.assertEqual(next_revision, revision)
        second_attempt = dict(draft["observations"][0], observation_id="second", teaching_support=[],
                              evidence="Asked about the return train without the cue.")
        self.command("checkpoint", "--expected", revision,
                     data={"record": dict(changed, observations=[second_attempt])}, error="preserve recorded")
        completed = dict(changed, session_status="completed", observations=[*draft["observations"], second_attempt])
        self.command("session", "--expected", revision, data={"record": completed})
        self.command("session", "--expected", revision, data={"record": completed})
        self.command("checkpoint", "--expected", revision, data=payload, error="conflict")
        self.command("discard", "trip-1", "--expected", revision, error="reread history")
        self.assertEqual(self.history()["sessions"], [{"record": completed, "note": "First attempt"}])

    def test_discard_only_affects_selected_open_session(self):
        self.save(dict(session(), session_id="first"))
        draft = dict(session(), session_status="in_progress")
        self.command("checkpoint", data={"record": draft})
        revision = self.history()["sessions"][-1]["revision"]
        self.command("profile", "--expected", self.history()["profile_revision"],
                     data={"language": "fr", "variety": "fr-FR", "goals": ["See a friend"]})
        self.assertEqual(self.history()["sessions"], [])
        self.command("discard", "trip-1", "--expected", revision, error="select the session language")
        french = dict(draft, session_id="cafe", language="fr", variety="fr-FR")
        self.command("checkpoint", data={"record": french})
        self.command("profile", "--expected", self.history()["profile_revision"], data={"language": "es"})
        later = dict(session(), session_id="later", observed_at="2026-12-02T12:30:00+01:00")
        later["observations"][0].update(attempt="delayed_probe", prior_session_id="trip-1")
        self.save(later, error="finish the referenced")
        self.command("discard", "trip-1", "--expected", revision)
        self.command("discard", "trip-1", "--expected", revision)
        self.assertEqual([n["record"]["session_id"] for n in self.history()["sessions"]], ["first"])
        self.assertEqual(json.loads(self.command("history", "--language", "fr"))["sessions"][0]["record"], french)

    def test_invalid_evidence_is_rejected(self):
        for change in [
            {"evidence_quality": "uncertain"}, {"result": None},
            {"teaching_support": ["hint"]}, {"interaction_conditions": "replayed"},
            {"evidence_basis": "self_report", "attempt": "immediate_probe"},
            {"result": "mastered"}, {"review_on": "2026-02-30"},
            {"attempt": "delayed_probe"}, {"independent": True, "teaching_support": ["visible_target_wording"]},
        ]:
            with self.subTest(change=change):
                record = session()
                record["observations"][0].update(change)
                self.save(record, error="could not confirm")
                self.assertFalse((self.root / "sessions/trip-1.md").exists())

    def test_unassessable_and_supported_probes_can_be_saved(self):
        record = session()
        obs = record["observations"][0]
        obs.update(attempt="immediate_probe", teaching_support=["visible_target_wording"])
        record["observations"].append(dict(
            obs, observation_id="reply", ability_id="identify_exception_time", result=None,
            evidence_quality="uncertain", evidence="Transcript gave two possible times, still unclear after checking.",
        ))
        self.save(record)
        self.assertEqual(self.history()["sessions"][0]["record"], record)

    def test_malformed_record_and_edited_history(self):
        self.command("session", raw='{"record":', error="could not confirm")
        self.command("profile", "--expected", "new", raw='{"goals":[],"goals":[]}', error="duplicate JSON key")
        for change in [{"observed_at": "2026-11-29T09:00:00"}, {"schema_version": True}]:
            self.save(dict(session(), **change), error="could not confirm")
        record = session()
        record["observations"] *= 2
        self.save(record, error="duplicate observation_id")
        self.save(session())
        damaged = self.root / "sessions/trip-1.md"
        damaged.write_text("```json\n{\n```\n", encoding="utf-8")
        self.command("history", error=str(damaged))
        self.save(dict(session(), session_id="trip-2"), error=str(damaged))
        self.assertEqual(damaged.read_text(), "```json\n{\n```\n")
        self.assertFalse((self.root / "sessions/trip-2.md").exists())

    def test_profile_patch_and_stale_revision(self):
        before = self.history()["profile_revision"]
        self.assertEqual(json.loads(self.command("progress"))["profile_revision"], before)
        path = self.root / "profile.json"
        edited = dict(profile(), explanation_language="Português")
        path.write_text(json.dumps(edited), encoding="utf-8")
        patch = {"interaction_preferences": {"pace": "normal"}}
        self.command("profile", "--expected", before, data=patch, error="profile changed")
        self.assertEqual(json.loads(path.read_text()), edited)
        fresh = self.history()["profile_revision"]
        printed = self.command("profile", "--expected", fresh, data=patch).split()[-1]
        self.assertEqual(printed, self.history()["profile_revision"])
        edited["interaction_preferences"]["pace"] = "normal"
        self.assertEqual(self.history()["profile"], edited)

    def test_french_first_switch_and_return_from_disk(self):
        self.root = self.root.parent / "first-visit"
        self.root.mkdir()
        french = dict(profile(), language="fr", variety="fr-FR", goals=["Coffee after work"],
                      explanation_language="Português", interaction_preferences={"experience": "new"})
        self.command("profile", "--expected", "new", data=french)
        meetup = dict(session(), language="fr", variety="fr-FR", session_id="coffee",
                      next_activity="Suggest a time after the next shift without an opening cue.")
        meetup["observations"][0].update(task_id="arrange_plan", ability_id="propose_time",
                                         variant_id="after_work", evidence_basis="typed_answer",
                                         interaction_conditions=[], evidence="Suggested half past six after a cue.")
        self.save(meetup)
        original = (self.root / "sessions/coffee.md").read_bytes()

        preview = json.loads(self.command("history", "--language", "es"))
        self.assertEqual(preview["active_language"], "fr")
        self.assertEqual(preview["saved_languages"], ["fr"])
        self.assertEqual(preview["sessions"], [])
        self.assertEqual(preview["profile"]["explanation_language"], "Português")
        self.assertEqual(preview["profile"]["goals"], [])
        self.assertEqual(self.history()["profile"], french)
        revision = preview["profile_revision"]
        self.command("profile", "--expected", revision, data={"language": "es"}, error="goal")
        self.command("profile", "--expected", revision, data={"language": "es", "variety": "es-ES", "goals": ["Find a bus"]})
        self.save(session())
        self.assertEqual(self.history()["sessions"][0]["record"], session())
        self.assertEqual(self.history()["profile"]["interaction_preferences"], {})
        self.save(dict(meetup, session_id="other"), error="select the session language")

        self.command("profile", "--expected", self.history()["profile_revision"], data={"language": "fr"})
        self.assertEqual(self.history()["profile"], french)
        self.assertEqual([entry["record"] for entry in self.history()["sessions"]], [meetup])
        self.assertEqual((self.root / "sessions/coffee.md").read_bytes(), original)

    def test_new_language_tracks_save_native_script_and_keep_their_own_progress(self):
        self.root = self.root.parent / "new-learner"
        self.root.mkdir()
        self.command("progress", "--language", "../ja", error="language code")
        self.assertIsNone(json.loads(self.command("progress", "--language", "ja"))["profile"])
        japanese = dict(profile(), language="ja", goals=["Arrange a ramen lunch"])
        del japanese["variety"]
        self.command("profile", "--expected", "new", data=japanese)
        self.assertEqual(self.history()["profile"]["variety"], "ja")
        lunch = dict(session(), session_id="lunch", language="ja", variety="ja", next_activity="Try a new time.")
        lunch["observations"][0].update(
            task_id="arrange_plan", ability_id="propose_time", evidence="Suggested noon in writing.",
            evidence_basis="typed_answer", terms=[{"term": "正午", "meaning": "noon"}],
        )
        self.save(lunch)

        cantonese = {"language": "yue", "variety": "yue-Hant-HK", "goals": ["Visit a market"]}
        self.command("profile", "--expected", self.history()["profile_revision"], data=cantonese)
        market = json.loads(self.command("progress"))
        self.assertEqual(market["profile"]["variety"], "yue-Hant-HK")
        self.assertEqual(market["vocabulary"], [])
        lunch_progress = json.loads(self.command("progress", "--language", "ja"))
        self.assertEqual(lunch_progress["active_language"], "yue")
        self.assertEqual([word["term"] for word in lunch_progress["vocabulary"]], ["正午"])
        self.command("profile", "--expected", self.history()["profile_revision"], data={"language": "ja"})
        self.assertEqual([entry["record"] for entry in self.history()["sessions"]], [lunch])
        self.assertIn("2 language track(s), 1 session note(s)", self.command("lint"))

    def test_language_codes_are_strict_on_read_and_write(self):
        original = self.history()
        for invalid in ("ES", "pt-BR", "../es", "日", "abcd", ""):
            with self.subTest(language=invalid):
                self.command("history", "--language", invalid, error="language code")
                self.command("profile", "--expected", original["profile_revision"],
                             data={"language": invalid, "goals": ["Order lunch"]}, error="language code")
        self.assertEqual(self.history(), original)

    def test_optional_name_shared_across_tracks(self):
        french = {"language": "fr", "goals": ["Arrange coffee"], "display_name": "Zoë 李"}
        self.command("profile", "--expected", self.history()["profile_revision"], data=french)
        spanish = json.loads(self.command("history", "--language", "es"))
        self.assertEqual(spanish["profile"], dict(profile(), display_name="Zoë 李"))
        self.command("profile", "--expected", spanish["profile_revision"],
                     data={"display_name": "   "}, error="display_name")
        self.command("profile", "--expected", spanish["profile_revision"], data={"display_name": None})
        self.assertNotIn("display_name", self.history()["profile"])
        self.assertEqual(json.loads(self.command("history", "--language", "es"))["profile"], profile())

    def test_clear_one_preference_without_affecting_others(self):
        revision = self.history()["profile_revision"]
        self.command("profile", "--expected", revision, data={"interaction_preferences": {"pace": None}})
        self.assertEqual(self.history()["profile"]["interaction_preferences"], {"correction": "at pauses"})
        path = self.root / "profile.json"
        damaged = json.loads(path.read_text())
        damaged["languages"]["es"]["interaction_preferences"]["pace"] = None
        path.write_text(json.dumps(damaged))
        self.command("lint", error="pace needs non-empty text")

    def test_shared_interests_survive_switch_and_rename_and_can_be_cleared(self):
        interests = ["café hopping", "sailing"]
        self.command("profile", "--expected", self.history()["profile_revision"], data={"interests": interests})
        self.command("profile", "--expected", self.history()["profile_revision"],
                     data={"language": "fr", "goals": ["Meet a friend"], "display_name": "Luz"})
        french = self.history()
        self.assertEqual(french["profile"]["interests"], interests)
        self.assertEqual(french["profile"]["goals"], ["Meet a friend"])
        self.command("profile", "--expected", french["profile_revision"], data={"language": "es"})
        spanish = self.history()
        self.assertEqual(spanish["profile"], dict(profile(), interests=interests, display_name="Luz"))
        revision = spanish["profile_revision"]
        for invalid in (None, "sailing", ["   "], [42]):
            with self.subTest(invalid=invalid):
                self.command("profile", "--expected", revision, data={"interests": invalid}, error="interests")
        self.command("profile", "--expected", revision, data={"interests": []})
        self.assertEqual(json.loads(self.command("history", "--language", "fr"))["profile"]["interests"], [])

    def test_existing_spanish_profile_and_notes_survive_adding_french(self):
        path = self.root / "profile.json"
        path.write_text(json.dumps(profile(), ensure_ascii=False), encoding="utf-8")
        legacy = path.read_bytes()
        self.save(session())
        note = self.root / "sessions/trip-1.md"
        original = note.read_bytes()
        preview = json.loads(self.command("history", "--language", "fr"))
        self.assertEqual(path.read_bytes(), legacy)
        self.command("profile", "--expected", preview["profile_revision"],
                     data={"language": "fr", "goals": ["See a friend"], "explanation_language": "Deutsch"})
        spanish = json.loads(self.command("history", "--language", "es"))
        self.assertEqual(spanish["profile"], dict(profile(), explanation_language="Deutsch"))
        self.assertEqual([item["record"] for item in spanish["sessions"]], [session()])
        self.assertEqual(note.read_bytes(), original)

        correction = dict(session(), language="fr", session_id="edit", observed_at="2026-12-01T10:00:00+01:00")
        correction["observations"][0]["supersedes"] = {"session_id": "trip-1", "observation_id": "q"}
        self.save(correction, error="reference crosses languages")
        self.assertEqual(self.history()["sessions"], [])

        path.unlink()
        self.command("profile", "--expected", "new", data=profile(), error="repair missing profile.json")
        self.assertFalse(path.exists())
        self.assertEqual(note.read_bytes(), original)

    def test_malformed_profile_is_preserved(self):
        path = self.root / "profile.json"
        path.write_text("hand edit in progress")
        self.command("history", error=str(path))
        self.command("profile", "--expected", "new", data=profile(), error=str(path))
        self.assertEqual(path.read_text(), "hand edit in progress")

    def test_refuses_path_escape(self):
        for key in ["../escape", "/private/tmp/escape", "sub/note", "..", "x\ny"]:
            with self.subTest(key=key):
                self.save(dict(session(), session_id=key), error="invalid session_id")
        self.assertFalse((self.root / "sessions").exists())

    def test_refuses_linked_directory_and_files_including_dangling_links(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        directory = self.root / "sessions"
        directory.symlink_to(outside, target_is_directory=True)
        self.save(session(), error="plain directory")
        self.command("history", error="plain directory")
        directory.unlink()
        directory.mkdir()
        target = outside / "missing"
        (directory / "trip-1.md").symlink_to(target)
        self.save(session(), error="plain file")
        self.assertFalse(target.exists())

        original = self.root / "profile.json"
        contents = original.read_bytes()
        original.rename(outside / "original")
        original.symlink_to(outside / "original")
        self.command("profile", "--expected", "new", data={}, error="plain file")
        self.assertEqual((outside / "original").read_bytes(), contents)

    def test_unavailable_destination(self):
        directory = self.root / "sessions"
        directory.write_text("occupied")
        self.save(session(), error="plain directory")
        self.assertEqual(directory.read_text(), "occupied")

    def test_corrected_and_delayed_records_keep_source_evidence(self):
        first = session()
        self.save(first)
        second = session()
        second.update(session_id="trip-2", observed_at="2026-12-03T15:00:00+01:00")
        obs = second["observations"][0]
        obs.update(attempt="delayed_probe", prior_session_id="trip-1", teaching_support=[],
                   context="changed_instance", evidence_basis="typed_answer", variant_id="train_friday",
                   evidence="Asked about Friday unaided in text.", review_on="2026-12-10")
        self.save(second)
        correction = session()
        correction.update(session_id="amend-1", observed_at="2026-12-04T15:00:00+01:00",
                          learner_note="The question was still visible.")
        obs = correction["observations"][0]
        obs.update(supersedes={"session_id": "trip-2", "observation_id": "q"},
                   teaching_support=["visible_target_wording"], variant_id="train_friday",
                   attempt="delayed_probe", prior_session_id="trip-1", evidence_basis="typed_answer",
                   evidence="Asked about Friday with the model visible.")
        self.save(correction)
        self.assertEqual([entry["record"] for entry in self.history()["sessions"]], [first, second, correction])
        self.save(dict(correction, session_id="amend-2"), error="already superseded")
        summary = json.loads(self.command("progress"))
        latest = summary["abilities"][0]["latest"]
        self.assertEqual(latest["session_id"], "trip-2")
        self.assertEqual(latest["observed_at"], second["observed_at"])
        self.assertEqual(latest["observation"], obs)
        self.assertNotIn("sessions", summary)
        self.assertEqual(json.loads(self.command("progress", "--language", "fr"))["abilities"], [])

        follow_up = session()
        follow_up.update(session_id="unclear", observed_at="2026-12-05T15:00:00+01:00")
        follow_up["observations"][0].update(evidence_quality="uncertain", result=None)
        self.save(follow_up)
        ability = json.loads(self.command("progress"))["abilities"][0]
        self.assertEqual(ability["latest"], latest)
        self.assertEqual(ability["latest_uncertain"]["session_id"], "unclear")

    def test_corrected_vocabulary_is_scoped_and_counted_per_observed_attempt(self):
        first = session()
        first["observations"][0]["terms"] = [{"term": "el torno"}]
        self.save(first)
        replacement = session()
        replacement.update(session_id="correction", observed_at="2026-12-05T15:00:00+01:00")
        replacement["observations"][0].update(
            terms=[{"term": "el andén", "meaning": " platform "}, {"term": "el tren"}],
            supersedes={"session_id": first["session_id"], "observation_id": "q"},
        )
        second = session()
        second.update(session_id="return", observed_at="2026-12-03T15:00:00+01:00")
        second["observations"][0].update(
            terms=[{"term": " EL ANDE\u0301N "}],
            teaching_support=[], evidence="Asked at which platform the train stops.",
        )
        self.save(second)
        self.save(replacement)
        later = session()
        later.update(session_id="other", observed_at="2026-12-06T15:00:00+01:00")
        observation = later["observations"][0]
        observation.update(terms=[{"term": "el andén"}], evidence_basis="self_report")
        later["observations"].append(dict(observation, observation_id="unknown", evidence_basis="transcript",
                                          evidence_quality="uncertain", result=None))
        self.save(later)
        platform, train = json.loads(self.command("progress"))["vocabulary"]
        self.assertEqual((platform["count"], platform["session_id"], platform["meaning"]), (2, "return", "platform"))
        self.assertEqual(platform["teaching_support"], [])
        self.assertEqual(platform["evidence"], second["observations"][0]["evidence"])
        self.assertEqual((train["count"], train["observed_at"], train["session_id"]),
                         (1, first["observed_at"], first["session_id"]))
        self.assertNotIn("meaning", train)
        self.assertEqual(json.loads(self.command("progress", "--language", "fr"))["vocabulary"], [])

        other_variety = session()
        other_variety.update(session_id="variety", variety="es-CR", observed_at="2026-12-07T15:00:00-06:00")
        other_variety["observations"][0].update(terms=[{"term": "el andén"}])
        self.save(other_variety)
        regional, platform, train = json.loads(self.command("progress"))["vocabulary"]
        self.assertEqual((regional["variety"], regional["count"], platform["count"]), ("es-CR", 1, 2))

    def test_terms_follow_the_record_contract(self):
        record = session()
        for terms, error in (
            (None, "terms must be a list"), ([{"term": " "}], "term needs non-empty text"),
            ([{"term": "hola", "meaning": 5}], "meaning needs non-empty text"),
            ([{"term": "hola", "score": 1}], "unrecognised fields"),
            ([{"term": "hola"}, {"term": " HOLA "}], "duplicate term"),
        ):
            with self.subTest(terms=terms):
                record["observations"][0]["terms"] = terms
                self.save(record, error=error)

    def test_published_record_examples_pass_lint(self):
        examples = (HELPER.parents[1] / "references" / "records.md").read_text(encoding="utf-8")
        learner, lesson = [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", examples, re.DOTALL)]
        self.root = self.root.parent / "documented-learner"
        self.root.mkdir()
        self.command("profile", "--expected", "new", data=learner)
        self.command("session", data=lesson)
        self.assertIn("1 session note", self.command("lint"))

    def test_lint_reports_multiple_files_and_checks_links_without_writes(self):
        # A version 1 profile remains valid and is never migrated by lint.
        legacy = json.dumps(profile()).encode()
        (self.root / "profile.json").write_bytes(legacy)
        self.save(session())
        self.assertIn("1 session note", self.command("lint"))
        note = self.root / "sessions/trip-1.md"
        broken = note.read_text().replace('"attempt": "practice"', '"attempt": "unknown"')
        note.write_text(broken)
        other = self.root / "sessions/another.md"
        other.write_text('```json\n{"bad":NaN}\n```\n')
        result = subprocess.run([sys.executable, str(HELPER), "lint"], cwd=self.root, env=self.environment, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        for message in ("trip-1.md", "observations[0]", "another.md", "invalid JSON number"):
            self.assertIn(message, result.stderr)
        self.assertEqual(note.read_text(), broken)
        self.assertEqual((self.root / "profile.json").read_bytes(), legacy)
        other.unlink()
        record = session()
        record["observations"][0].update(attempt="delayed_probe", prior_session_id="missing")
        note.write_text("```json\n" + json.dumps(record) + "\n```\n")
        self.command("lint", error="reference requires an earlier saved session")

    def test_bad_references_and_same_day_delayed_probe(self):
        self.save(session())
        record = dict(session(), session_id="trip-2", observed_at="2026-11-29T19:00:00+01:00")
        obs = record["observations"][0]
        obs.update(attempt="delayed_probe", prior_session_id="trip-1")
        self.save(record, error="later day")
        obs["prior_session_id"] = "missing"
        self.save(record, error="earlier saved session")
        record["observed_at"] = "2026-12-05T10:00:00+01:00"
        obs.update(prior_session_id="trip-1", ability_id="identify_exception_time")
        self.save(record, error="no prior observed practice")
        del obs["prior_session_id"]
        obs.update(attempt="practice", supersedes={"session_id": "trip-1", "observation_id": "q"})
        self.save(record, error="no such observation")


if __name__ == "__main__":
    unittest.main()
