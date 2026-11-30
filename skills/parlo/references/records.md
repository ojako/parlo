# Learner records

Run the installed `scripts/save_record.py` and `scripts/dashboard.py` with the selected project as their working directory, including when data lives elsewhere. `save_record.py location` returns JSON with `data_dir` and `source`. The source is `environment` for a process-level `PARLO_DATA_DIR`, `.env` for the same key in the project’s `.env` file, or `working_directory` for the default, in that order. Relative paths resolve from the project, and `~` expands to the home directory. Keep one active writer. Pass JSON as UTF-8 on standard input, using a quoted here-document with a delimiter absent from the payload if using a shell. Keep temporary payloads out of the checkout and lesson folder.

## Check the data

Run `lint` from the project. It reads every supported profile and session format, checks observation fields and evidence rules, and verifies relationships between sessions, including corrections and delayed checks. Duplicate JSON keys, unknown fields and non-JSON numeric constants fail. Invalid notes produce file-level diagnostics and a nonzero exit status. An empty learner folder reports zero tracks and notes. Lint leaves all files as found.

## Efficient reads

Use `progress` for a compact, read-only summary of the active language, or `progress --language fr` to preview French. The tutor and dashboard use the same calculation. For each task and ability in that language it returns the latest interpretable observation, any more recent uncertain observation, and `fresh_variant`, which is true when an earlier attempt used a different variant ID. It also returns `profile_revision` and, for an unfinished lesson, `open_session` with its ID and revision. Each ability carries `due`, true when the latest observation’s `review_on` is on or before `today`, the learner’s local date from the profile time zone. A null `review_on` is never due by date and means the next suitable session. Write new `review_on` dates relative to `today`. The revisions mean a profile save or a further checkpoint in the same chat needs no `history` read. To continue or close an unfinished note from a fresh chat, read `history` once for its exact observations and timestamp. Corrections take the place of their source at the original time. Self-reports remain in the lesson history. The suggested next activity comes from the latest learning visit. The `course` view uses this language’s corrected evidence to describe progress along the [course](path.md) in play. That is the selected course, otherwise the one with the most stops already tried, otherwise a preview. `course.available` lists every course ID and title. A stop is demonstrated by an unaided, achieved probe in a situation that differs from an earlier attempt. Evidence stays with the language when the learner later chooses a region or script. Course selection is stored in the language’s `interaction_preferences.course`. Milestone statuses are calculated on read, so a correction also updates the timeline. Use full `history` to inspect individual sessions, read checkpoint revisions or compare attempts across dates.

The `vocabulary` view groups explicitly recorded terms from interpretable observed attempts within each variety, using the same corrected history. Each term carries its latest lesson context and the number of tagged attempts. Optional meanings are short coaching-language glosses. Historical sessions can omit terms.

The profile and Markdown sessions are the source of truth. The dashboard caches its response in memory and checks local file metadata for changes. A learner can back up, inspect or move their folder without synchronising another data store.

## Profile

`history` returns the active language's profile and sessions in chronological order, the revision of the whole profile, the active language code and the list of saved languages. `history --language ja`, for example, previews Japanese without changing the active target. An empty folder returns a null profile. An existing learner trying a new language sees their shared explanation language and empty goals for the new target.

To remember a first choice, send a profile like this to `profile --expected new`. Use the learner's actual choices. Use the standard lowercase primary language code as the track key, such as `ja` for Japanese, `pt` for Portuguese or `yue` for Cantonese. Use the usual two-letter code where one exists. The helper checks the two- or three-letter format. Put any chosen region or script in `variety`, for example `pt-BR` or `zh-Hant`. A new track without a chosen variety defaults to its primary code. Use the profile’s saved variety on its lesson notes.

```json
{
  "schema_version": 1,
  "learner_id": "learner-01",
  "display_name": "Sol",
  "interests": ["live music"],
  "language": "es",
  "variety": "es-ES",
  "goals": ["Use buses and trains"],
  "explanation_language": "English",
  "time_zone": "Europe/Madrid",
  "interaction_preferences": {"pace": "slow", "experience": "new to Spanish"}
}
```

The preferred name is optional and shared across languages. Omit it when skipped. A patch such as `{"display_name":"Luz"}` changes it and `{"display_name":null}` removes it. Keep the internal learner ID stable.

The optional shared `interests` list contains short topics the learner wants remembered. Send the complete revised list when adding or removing a topic, or `{"interests":[]}` to clear it. Keep the learner’s purpose in the target’s `goals`. Persistent feedback about how to teach belongs in that target’s `interaction_preferences`, for example `{"interaction_preferences":{"hints":"wait for my first try"}}`. Use `practice_focus` for the learner’s explicitly requested ongoing priority in this language. Keep an evidence-driven suggestion in the observation’s `next_action` and `review_on`. A patch value of null removes that individual preference.

Send subsequent choices to `profile --expected <profile_revision>` with only the changed fields. For example:

- First Japanese goal while Spanish is active — `{"language":"ja","goals":["Order the breakfast I want at a café"]}`.
- Return to saved Spanish — `{"language":"es"}`. This restores that track's goals, variety and teaching preferences.
- Change the coaching language — `{"explanation_language":"Português"}`. The learner ID, time zone and explanation language are shared.

Every profile save prints `Revision <value>` after its confirmation. Use that, or `profile_revision` from the latest `progress` or `history` read. Individual preference keys merge within a target. Send the intended list when changing goals. Read again after a stale edit and preserve the learner's changes. Save any current lesson in its original target before selecting another. If a note fails after a profile update, identify which write succeeded and retain the note payload.

On disk, version 2 of `profile.json` stores `active_language` and a `languages` object keyed by language code. Spanish-only version 1 profiles are read in place and upgrade on the next profile save. Lesson notes keep their original version, filenames and evidence. The helper validates history and filters the returned notes by target language. Amendments and delayed observations must refer to the same language.

## Session

Generate one ID for the lesson (for example, a lowercase UUID). Retain it, the timestamp and the exact payload on retries. Use the actual observation time with its numeric UTC offset and tutor version `0.6.0` for this build. Pass `{"record": {...}, "note": "optional short human context"}` to `session`. The helper creates `sessions/<session_id>.md` with authoritative fenced JSON first, followed by the optional prose. The human can edit these files. Conflicting saves leave the earlier file intact.

Illustrative input for a learner who explicitly ended a lesson after one supported question:

```json
{
  "record": {
    "schema_version": 1,
    "session_id": "example-001",
    "observed_at": "2026-11-29T17:10:00+01:00",
    "language": "es",
    "variety": "es-ES",
    "tutor_version": "0.6.0",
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
      "evidence": "Used los sábados to ask about Saturday departures after an opening cue.",
      "terms": [{"term": "los sábados", "meaning": "on Saturdays"}],
      "next_action": "Try asking about a different day before hearing a cue.",
      "review_on": null
    }],
    "next_activity": "Start with a fresh timetable. Wait for the learner to ask about the day they need.",
    "learner_note": null
  }
}
```

## During a lesson

Use checkpoints when the learner chooses notes as they go. The same Markdown note holds the whole lesson. Provide the `{record, note?}` payload described above, including a useful `next_activity` in case the learner leaves now.

1. At the first meaningful observation, use `checkpoint --expected new` with `session_status` set to `in_progress`. The first observation sets the lesson timestamp. Keep the same timestamp and ID for the rest of this note.
2. Each checkpoint prints `Revision <value>` after its confirmation. At the next pause with new evidence, use `checkpoint --expected <revision>` with that value with the complete earlier observations followed by the new ones. A later attempt with less help is additional evidence. Refresh the next activity if the new attempt changes it.
3. To finish, send the full record to `session --expected <revision>` with status `completed` or `ended_early`. To discard an unfinished lesson at the learner’s request, use `discard <session_id> --expected <revision>`. A switch or return on a later day can close the old record at its original time before starting a new dated lesson.
4. After an interruption, `progress` shows `open_session`. Read `history` once to recover the note’s exact observations and timestamp before continuing or closing it. An `in_progress` entry is evidence from the unfinished lesson and can supply the next step. If an update reports a stale revision, reread the note and reconcile it before writing. Never count a checkpoint as a separate visit.

For finish-only practice, send the complete record once using the existing session command. For wholly unsaved practice, keep evidence in chat.

## Field choices

| Field | Contract |
| --- | --- |
| IDs | Lowercase ASCII letters, digits, underscores and hyphens, initial letter or digit, up to 80 characters. Observation IDs are unique within a session. The [shared tasks](tasks.md) and [courses](path.md) give the IDs for their outcomes. Reuse the earlier task and ability IDs on a comparable return. Give a new situation its own variant ID. Start a new task at version `1`. |
| `session_status` | `in_progress` for a checkpoint, `completed` or `ended_early` for a closed session. An early finish can have zero observations. Keep the real next activity and any learner comment. |
| `attempt` | `practice`, `immediate_probe` or `delayed_probe`. A first try at a scene, or any try after a model, is practice. A probe is a fresh variant played without the model. For a delayed probe include `prior_session_id` pointing to a relevant saved session on an earlier local day. The two actual timestamps preserve the elapsed interval. |
| `result` | `achieved`, `partly_achieved`, `not_yet_achieved` or JSON null. |
| `teaching_support` | A list. Empty means no teaching help on this attempt. Use `opening_cue`, `model`, `translation`, `visible_target_wording`, `tutor_completion`, or `other: <what happened>`. List all help that affected the named ability. |
| `interaction_conditions` | Short strings specifying actual replay count, slower delivery, caption visibility, target answer visibility and any other relevant conditions. Record unknowns explicitly. Ordinary conversational repair can leave teaching support empty. |
| `context` | `practised_instance` or `changed_instance`. Describe the instance and what changed in `evidence`. |
| `evidence_basis` | `live_audio`, `transcript`, `typed_answer`, `multimodal` or `self_report`. Use multimodal for comprehension with visible reply captions. Identify in the evidence what was available to the learner and to the assessor. Self-report is always practice. |
| `evidence_quality` | `interpretable` needs a result. `uncertain` requires null and a reason in the evidence. |
| `evidence` | One concrete observed action or learner report, including important conditions. Use a short paraphrase. |
| `terms` (optional) | List of objects with a nonempty `term` and optional nonempty `meaning`. Include words or phrases directly practised in this attempt. Put the learner’s actual action and any supplied wording in the evidence. Omit tags when the wording is unclear. |
| `next_action`, `review_on` | A concrete exercise for this ability and a date in YYYY-MM-DD or null for the next suitable session. |
| `next_activity`, `learner_note` | One actionable continuation for the lesson. Preserve a learner correction or preference in their own terms, or use null. |

For a correction after save, use a **new session ID**, carry forward the earlier task and ability IDs, and set `"supersedes": {"session_id": "earlier-id", "observation_id": "o1"}` on the replacement observation. Name the correction in `learner_note`; a correction alone supplies no new performance. If the learner only reports what happened elsewhere, retain that basis. Amend the latest correction in a chain. Readable originals remain on disk. Omit independent-success flags or scores; derive descriptions from the evidence rules.

Only store short learning-relevant observations, preferences and corrections. Never retain raw audio, full transcripts or unrelated personal details. The helper receives JSON text and cannot listen, grade pronunciation or verify a pedagogical judgement.
