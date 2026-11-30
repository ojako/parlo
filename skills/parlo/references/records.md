# Learner records, version 1

Run the installed `scripts/save_record.py` from the selected learner directory. The helper uses its current directory as its entire data root. Keep one active writer. Pass JSON as UTF-8 on standard input, using a quoted here-document with a delimiter absent from the payload if using a shell. Keep temporary payloads out of the checkout and lesson folder.

## Profile

`history` returns the profile, its revision and every session in chronological order. A missing profile and empty history mean a new learner. To create the profile, send an object of this shape to `profile --expected new`. The values below illustrate the shape. Use the learner's actual information.

```json
{
  "schema_version": 1,
  "learner_id": "learner-01",
  "language": "es",
  "variety": "es-ES",
  "goals": ["Use buses and trains"],
  "explanation_language": "English",
  "time_zone": "Europe/Madrid",
  "interaction_preferences": {"pace": "slow", "experience": "new to Spanish"}
}
```

At close, send only changed profile fields to `profile --expected <profile_revision>`. Individual preference keys merge. Send the whole intended list when changing goals. If another edit changed the revision, read again and preserve the learner's edit before retrying. Save the profile before the session. If the note fails after a profile update, identify which write succeeded. Reuse the note ID on retry.

## Session

Generate one ID for the lesson (for example, a lowercase UUID). Retain it, the timestamp and the exact payload on retries. Use the actual observation time with its numeric UTC offset. Pass `{"record": {...}, "note": "optional short human context"}` to `session`. The helper creates `sessions/<session_id>.md` with authoritative fenced JSON first, followed by the optional prose. The human can edit these files. Conflicting saves leave the earlier file intact.

Illustrative input for a learner who explicitly ended a lesson after one supported question:

```json
{
  "record": {
    "schema_version": 1,
    "session_id": "example-001",
    "observed_at": "2026-11-29T17:10:00+01:00",
    "language": "es",
    "variety": "es-ES",
    "tutor_version": "0.1.0",
    "session_status": "ended_early",
    "observations": [{
      "observation_id": "o1",
      "task_id": "check_exception",
      "task_version": "1",
      "variant_id": "bus_saturday",
      "ability_id": "formulate_exception_question",
      "attempt": "practice",
      "result": "achieved",
      "teaching_support": ["opening_cue"],
      "interaction_conditions": ["reply captions visible", "no replay"],
      "context": "changed_instance",
      "evidence_basis": "transcript",
      "evidence_quality": "interpretable",
      "evidence": "Asked about Saturday departures after the clerk supplied the opening word.",
      "next_action": "Try asking about a different day before hearing a cue.",
      "review_on": null
    }],
    "next_activity": "Start with a fresh timetable. Wait for the learner to ask about the day they need.",
    "learner_note": null
  }
}
```

## Field choices

| Field | Contract |
| --- | --- |
| IDs | Lowercase ASCII letters, digits, underscores and hyphens, initial letter or digit, up to 80 characters. Observation IDs are unique within a session. Use the card's task, version, ability and variant. |
| `session_status` | `completed` or `ended_early`. An early finish can have zero observations. Keep the real next activity and any learner comment. |
| `attempt` | `practice`, `immediate_probe` or `delayed_probe`. For a delayed probe include `prior_session_id` pointing to a relevant saved session on an earlier local day. The two actual timestamps preserve the elapsed interval. |
| `result` | `achieved`, `partly_achieved`, `not_yet_achieved` or JSON null. |
| `teaching_support` | A list. Empty means no teaching help on this attempt. Use `opening_cue`, `model`, `translation`, `visible_target_wording`, `tutor_completion`, or `other: <what happened>`. List all help that affected the named ability. |
| `interaction_conditions` | Short strings specifying actual replay count, slower delivery, caption visibility, target answer visibility and any other relevant conditions. Record unknowns explicitly. Ordinary conversational repair can leave teaching support empty. |
| `context` | `practised_instance` or `changed_instance`. Describe the instance and what changed in `evidence`. |
| `evidence_basis` | `live_audio`, `transcript`, `typed_answer`, `multimodal` or `self_report`. Use multimodal for comprehension with visible reply captions. Identify in the evidence what was available to the learner and to the assessor. Self-report is always practice. |
| `evidence_quality` | `interpretable` needs a result. `uncertain` requires null and a reason in the evidence. |
| `evidence` | One concrete observed action or learner report, including important conditions. Use a short paraphrase. |
| `next_action`, `review_on` | A concrete exercise for this ability and a date in YYYY-MM-DD or null for the next suitable session. |
| `next_activity`, `learner_note` | One actionable continuation for the lesson. Preserve a learner correction or preference in their own terms, or use null. |

For a correction after save, use a **new session ID**, carry forward the earlier task and ability IDs, and set `"supersedes": {"session_id": "earlier-id", "observation_id": "o1"}` on the replacement observation. Name the correction in `learner_note`; a correction alone supplies no new performance. If the learner only reports what happened elsewhere, retain that basis. Amend the latest correction in a chain. Readable originals remain on disk. Omit independent-success flags or scores; derive descriptions from the evidence rules.

Only store short learning-relevant observations, preferences and corrections. Never retain raw audio, full transcripts or unrelated personal details. The helper receives JSON text and cannot listen, grade pronunciation or verify a pedagogical judgement.
