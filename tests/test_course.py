"""The outing timeline uses the tutor's corrected, per-language evidence."""

import importlib
import sys
import unittest
from unittest.mock import patch

from test_save_record import HELPER, profile, session

with patch.object(sys, "path", [str(HELPER.parent), *sys.path]):
    records = importlib.import_module("save_record")


def observation(task, skill, **changes):
    return {
        **session()["observations"][0], "observation_id": skill, "task_id": task, "ability_id": skill,
        "attempt": "immediate_probe", "teaching_support": [], "evidence_basis": "typed_answer", **changes,
    }


def first_try(note):
    """An earlier practice visit in another situation, so the note's probes meet a fresh variant."""
    attempts = [dict(obs, variant_id="first_try", attempt="practice") for obs in note["observations"]]
    return dict(note, session_id="first-try", observed_at="2026-11-20T15:00:00+01:00", observations=attempts)


def view(learner, *notes):
    language = learner["language"] if learner else None
    history = {"profile": learner, "profile_revision": None, "sessions": [{"record": note} for note in notes],
               "active_language": language, "saved_languages": [language] if language else []}
    return records.progress_summary(history)["course"]


class CourseTest(unittest.TestCase):
    def test_preview_and_selection_are_independent_of_goal_wording(self):
        self.assertIsNone(view(None)["next_index"])
        learner = dict(profile(), goals=["Arrange an outing"])
        self.assertEqual(view(learner)["mode"], "preview")
        learner.update(goals=["Retrouver mes amis"], interaction_preferences={"course": "outing"})
        path = view(learner)
        self.assertEqual(path["mode"], "selected")
        self.assertEqual(path["next_index"], 0)

    def test_changed_checks_and_support_determine_next_step(self):
        note = dict(session(), observations=[
            observation("arrange_plan", "propose_time"),
            observation("arrange_plan", "agree_new_time", teaching_support=["model"]),
            observation("obtain_details", "ask_for_detail"),
        ])
        self.assertEqual(view(profile(), note)["milestones"][0]["status"], "practised")  # No earlier variant.
        repeat = dict(note, session_id="repeat", observed_at="2026-11-20T15:00:00+01:00")
        self.assertEqual(view(profile(), repeat, note)["milestones"][0]["status"], "practised")  # Same variant.
        path = view(profile(), first_try(note), note)
        self.assertEqual(path["mode"], "suggested")
        self.assertEqual([step["status"] for step in path["milestones"]],
                         ["demonstrated", "practised", "practised", "upcoming"])
        self.assertIn("written", path["milestones"][0]["detail"])
        self.assertIsNone(view(dict(profile(), interaction_preferences={"course": "none"}), note)["next_index"])
        note["observations"].append(observation("obtain_details", "identify_detail"))
        next_course = view(profile(), first_try(note), note)
        self.assertEqual(next_course["next_index"], 2)
        self.assertEqual(next_course["milestones"][next_course["next_index"]]["lesson_path"],
                         "lessons/outing/change-the-plan.md")
        note["observations"][1]["teaching_support"] = []
        self.assertEqual(view(profile(), first_try(note), note)["next_index"], 3)
        note["observations"].append(observation("arrange_outing", "coordinate_outing"))
        self.assertIsNone(view(profile(), first_try(note), note)["next_index"])

    def test_french_venue_uses_its_own_evidence_and_corrections(self):
        learner = dict(profile(), language="fr", variety="fr-FR", interaction_preferences={"course": "outing"})
        note = dict(session(), language="fr", variety="fr-FR", observations=[
            observation("explore_venue", "ask_for_detail"), observation("explore_venue", "identify_detail"),
        ])
        correction = dict(note, session_id="correction", observations=[observation(
            "explore_venue", "identify_detail", result=None, evidence_quality="uncertain",
            supersedes={"session_id": note["session_id"], "observation_id": "identify_detail"},
        )])
        self.assertEqual(view(learner, first_try(note), note)["milestones"][1]["status"], "demonstrated")
        self.assertEqual(view(learner, first_try(note), note, correction)["milestones"][1]["status"], "practised")
        regional = dict(learner, variety="fr-CA")  # Choosing a region later keeps the evidence.
        self.assertEqual(view(regional, first_try(note), note)["milestones"][1]["status"], "demonstrated")

    def test_all_milestones_accept_shared_criteria_and_resolve_to_authored_lessons(self):
        learner = dict(profile(), language="ja", variety="ja", interaction_preferences={"course": "outing"})
        note = dict(session(), language="ja", variety="ja", observations=[
            observation("arrange_plan", "propose_time"),
            observation("obtain_details", "ask_for_detail"), observation("obtain_details", "identify_detail"),
            observation("arrange_plan", "agree_new_time"), observation("arrange_outing", "coordinate_outing"),
        ])
        path = view(learner, first_try(note), note)
        self.assertEqual([step["status"] for step in path["milestones"]], ["demonstrated"] * 4)
        self.assertIsNone(path["next_index"])
        self.assertEqual(path["id"], "outing")
        course = importlib.import_module("course")
        self.assertEqual([entry["id"] for entry in path["available"]], list(course.COURSES))
        for name, (_, stops) in course.COURSES.items():
            chosen = view(dict(learner, interaction_preferences={"course": name}))
            self.assertEqual((chosen["id"], chosen["mode"], chosen["next_index"]), (name, "selected", 0))
            for step, (_, _, _, routes) in zip(chosen["milestones"], stops):
                plan = (HELPER.parents[1] / step["lesson_path"]).read_text(encoding="utf-8")
                # Each authored plan names the IDs its stop is judged on, and a second situation.
                self.assertTrue(any(all(f"`{name}`" in plan for name in (task, *skills))
                                    for task, skills in routes.items()), step["lesson_path"])
                self.assertIn("immediate_probe", plan)

    def test_course_in_play_follows_choice_then_evidence(self):
        ordered = dict(session(), observations=[observation("request_something", "make_request")])
        self.assertEqual((view(profile(), ordered)["id"], view(profile(), ordered)["mode"]), ("eating-out", "suggested"))
        both = dict(ordered, observations=[
            *ordered["observations"], observation("request_something", "respond_to_offer"),
            observation("arrange_plan", "agree_new_time"),
        ])
        self.assertEqual(view(profile(), both)["id"], "eating-out")  # More stops tried than the outing.
        changed = dict(session(), observations=[observation("arrange_plan", "agree_new_time")])
        self.assertEqual((view(profile(), changed)["id"], view(profile(), changed)["mode"]), ("outing", "suggested"))
        unknown = view(dict(profile(), interaction_preferences={"course": "retired-course"}), ordered)
        self.assertEqual((unknown["id"], unknown["mode"], unknown["next_index"]), ("outing", "preview", None))

    def test_latest_planned_review_is_due_on_its_date(self):
        note = dict(session(), observations=[observation("arrange_plan", "propose_time", review_on="2026-12-03")])
        history = {"profile": profile(), "profile_revision": None, "sessions": [{"record": note}],
                   "active_language": "es", "saved_languages": ["es"]}
        for today, due in (("2026-12-02", False), ("2026-12-03", True), ("2026-12-09", True)):
            summary = records.progress_summary(history, records.date.fromisoformat(today))
            self.assertEqual((summary["today"], summary["abilities"][0]["due"]), (today, due))
        note["observations"][0]["review_on"] = None
        self.assertFalse(records.progress_summary(history)["abilities"][0]["due"])

    def test_imitation_and_self_report_are_distinguished_from_probes(self):
        note = dict(session(), observations=[
            observation("arrange_plan", "propose_time", attempt="practice"),
            observation("arrange_plan", "agree_new_time", attempt="practice", evidence_basis="self_report"),
            observation("repair_understanding", "initiate_repair"),
            observation("repair_understanding", "confirm_detail"),
        ])
        path = view(profile(), note)
        self.assertEqual(path["milestones"][0]["status"], "practised")
        self.assertEqual(path["milestones"][2]["status"], "upcoming")
        self.assertEqual(path["milestones"][1]["status"], "upcoming")
