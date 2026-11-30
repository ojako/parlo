This proposal describes the original Spanish prototype. The [current tutor](README.md) uses [shared tasks](skills/parlo/references/tasks.md) across languages.

**Scope (updated 30 November 2026).** Parlo is a small personal project for one developer. Jak will try it in daily use and can ask friends about Spanish wording when useful. The code and lesson materials can be shared in a public repository. Learner records stay in a separate personal folder.

**Build target:** an experimental Spanish voice tutor with a small, research-informed teaching programme and learner-owned progress records.

Build one installable tutor skill for Codex desktop voice. Give it six practical task cards and a small file-saving helper. A learner practises something useful, receives proportionate help, leaves an accurate record, and returns to a sensible next exercise in a fresh chat.

The main investment is the teaching design and the quality of its evidence. The implementation should remain easy for one engineer to understand and change. The build should make it easy to practise once and pick up again in a fresh chat.

# 1 What the tutor does

A typical lesson works like this.

1. Open the dedicated learner folder and start the tutor in voice.

2. Choose a practical goal, or continue the last one.

3. Complete a short lesson with a clear communicative outcome.

4. See a brief, accurate account of what worked and what required help.

5. Return in a fresh chat and practise a relevant next task.

The learner should be able to say “slower”, “repeat that”, “give me a hint”, “explain in English”, “less correction”, “change the goal” or “finish and save”. These are conversational requests, not a command syntax to memorise.

| Area | V1 decision |
| - | - |
| Audience | Adults comfortable using the chosen desktop host |
| Language | Beginner Spanish for selected everyday tasks |
| Variety | Spanish from Spain |
| Interface | Native Codex desktop voice with optional text support |
| Typical session | About 10–15 minutes, with a shorter continuation when useful |
| Curriculum | Six functional task cards with worked examples and unseen variants |
| Progress | Task observations with support and uncertainty recorded |
| Storage | One dedicated local learner folder and one active session |
| Scope | Personal tutoring workflow with provisional ability observations |

Session length, pack size and review intervals are prototype defaults. They are not claims about scientifically optimal quantities. The learner can finish early or change the goal. New learning remains available while earlier skills wait for a delayed check.

# 2 Research principles translated into behaviour

The teaching approach combines findings from research syntheses and direct studies. It does not rely on a single branded method. Findings about classroom instruction, vocabulary experiments and AI conversation have different scopes; the design uses them where they are relevant and tests the remaining assumptions.

## Understand meaning and produce language

A learner needs both understandable input and opportunities to formulate an answer. Shintani, Li and Ellis reviewed 35 projects directly comparing comprehension-based and production-based grammar instruction. Both helped, with relative advantages depending on the outcome and timing. Production practice had an advantage on delayed productive measures. This supports including both understanding and production, rather than assuming one substitutes for the other. [Shintani et al 2013](https://onlinelibrary.wiley.com/doi/10.1111/lang.12001)

**Tutor behaviour:** provide a short, understandable example when needed; check its meaning; then ask the learner to communicate something themselves. Keep listening and spoken formulation as separate observations. Choose a small information gap, such as an opening time that the learner must ask for, so there is a reason to use the language.

## Include brief explicit explanation

A meta-analysis comparing explicit and implicit instructional treatments across 34 samples found an overall advantage for explicit instruction. That supports focused explanation; it does not prescribe lengthy grammar lessons. [Goo et al 2015](https://www.benjamins.com/catalog/sibil.48.18goo)

**Tutor behaviour:** explain one useful pattern when it helps the current task, using the expression just encountered. Return immediately to an attempt. For example, explain a compact follow-up question without requiring the learner to study an entire conjugation table first.

## Retrieve and revisit after a gap

Vocabulary experiments support trying to recall language without the answer present. They do not make listening again or restudying worthless. [Karpicke and Roediger 2008](https://pubmed.ncbi.nlm.nih.gov/18276894/) and [Soderstrom et al 2016](https://pubmed.ncbi.nlm.nih.gov/26674128/)

Kim and Webb’s synthesis of 48 experiments supports spacing in second-language learning, while finding equal and expanding schedules statistically equivalent overall. This supports delayed practice without requiring a sophisticated scheduling algorithm. [Kim and Webb 2022](https://onlinelibrary.wiley.com/doi/10.1111/lang.12479)

**Tutor behaviour:** let a returning learner attempt familiar language before supplying a reminder. Revisit it on another day and vary a meaningful detail. Give a model promptly when the learner has not encountered the expression or is clearly stuck. Record the actual gap rather than pretending a planned review happened.

## Use feedback to create another attempt

A meta-analysis of 15 classroom studies found durable benefits from oral corrective feedback, with prompts outperforming recasts on average. It does not establish that every learner should be prompted to discover every correction. [Lyster and Saito 2010](https://doi.org/10.1017/S0272263109990520)

Research on feedback timing is mixed across settings. [Xu and Zeng 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9995700/)

**Tutor behaviour:** respond to the meaning, address one or two relevant issues, and invite another attempt. Use a cue when the learner can probably repair the response; give a clear model when they cannot. Repair communication breakdowns as they occur. Leave unrelated minor issues until a natural pause.

## Practise familiar language more smoothly

A small classroom experiment with 24 ESL learners found that repeated speeches produced fluency improvements maintained on posttests. Its timed-speech procedure does not establish the right pace for beginner dialogue. [de Jong and Perfetti 2011](https://doi.org/10.1111/j.1467-9922.2010.00620.x)

**Tutor behaviour:** occasionally repeat an already familiar exchange with a changed detail and less preparation. Keep pressure low. Do not add new vocabulary to every turn or impose a shrinking timer.

Nation’s Four Strands provides a useful curriculum check: meaningful input, meaningful output, focused attention to language, and fluency practice. Use it to inspect the balance across lessons. Do not implement mandatory equal time slices inside each short session. [Nation 2007](https://doi.org/10.2167/illt039.0)

## Assess the ability that was actually sampled

The Council of Europe recommends using task-relevant CEFR descriptors with observations to inform teaching. The focus can be the action described, rather than a level label. Its revised phonological guidance emphasises intelligibility over imitation of a native accent. [CEFR classroom assessment](https://www.coe.int/en/web/common-european-framework-reference-languages/classroom-assessment) and [phonological competence](https://www.coe.int/en/web/common-european-framework-reference-languages/phonological-competence)

**Tutor behaviour:** record “asked for the missing time without supplied wording” rather than “is an A2 speaker”. Treat understanding, speaking and interaction separately. Pronunciation scoring is outside v1.

Speech-enabled LLM research now reports favourable average learning outcomes, but that does not validate this particular tutor or its record format. The prototype must still check its own feedback and evidence quality. [Lee et al 2026](https://doi.org/10.1515/iral-2026-0172)

# 3 Onboarding and provisional placement

Collect only what changes the first lesson: the learner’s goal, target variety, preferred explanation language, rough prior experience and desired pace. Use Spanish from Spain for the six cards. Identify practice in other varieties as exploratory. The chosen folder is established during setup. Other preferences can emerge naturally.

If the learner says they are a complete beginner, begin with a useful model and supported exchange. Do not turn an inability to answer an unfamiliar question into a placement exercise.

For a learner with some experience, use a short diagnostic in the chosen context:

1. Present a brief spoken message and check the important meaning.

2. Ask for a relevant spoken response.

3. Add one small complication or missing detail.

4. Adjust support and note where it was required.

The result is a provisional task profile. It might show that a learner understands a short reply after repetition but needs help formulating a question. This determines the next useful exercise without assigning an overall CEFR level.

Text, translations, replays and slower delivery can be useful support. Record their use. If captions or translations are visible, do not describe the result as a controlled listening-only assessment.

# 4 The lesson protocol

Use one protocol, with flexible branches. The learner sees a conversation; the tutor follows the structure below.

## Choose a useful outcome

Start with one sentence about the task. On a return visit, connect it to a concrete earlier observation: “Last time you needed a cue to ask about another day. Let’s try that again.”

Choose at most one main new target and one or two short reviews. These limits keep the prototype manageable. Adjust them as the learner’s needs change.

## Try familiar language before helping

Where prior knowledge is plausible, invite an attempt without supplying the target formulation. Keep the task conditions clear. A known beginner can move directly to the worked example.

If the learner requests help, provide it. The attempt becomes supported practice; the lesson continues.

## Provide understandable input

Give a short natural example, then check the relevant meaning. Use familiar surrounding vocabulary and avoid introducing several difficulties at once.

For an oral exercise, let the learner hear the expression before optional explanatory text when the host permits it. If text is automatically visible, use it honestly as support.

## Rehearse with support

Offer a model or a cue according to need. Change one meaningful detail so the learner must do more than echo the exact utterance. Teach a complete useful expression, then show how it can vary.

Support should fade when the learner can continue. It should return when a new difficulty would otherwise derail the task.

## Explain and repair

Correct a communication-blocking issue or the chosen language target. Use a short explanation where helpful, then ask for another attempt.

Do not turn a valid alternative into an error because it differs from the model. Distinguish “incorrect for this meaning” from “another natural way to say it”.

## Attempt an unseen variation

Remove supplied target wording and present a new instance of the task. The learner must obtain or convey information. The tutor must not quietly fill in a missing required detail.

If the answer was just displayed or spoken, label immediate imitation as rehearsal. A genuinely fresh attempt later in the same session can show independent immediate performance, but recent practice remains part of the evidence.

## Consolidate and close

When the exchange is sufficiently familiar, offer a brief smoother repetition or optional everyday use suggestion. Self-reported real-world practice is recorded as self-report, not independently verified performance.

End with three short points: what the learner managed, what still needed support, and the next task. Save before announcing that the record is stored.

# 5 The first curriculum

The six cards are a small map of useful functions, not six compulsory levels. Start where the learner’s goal makes sense. Communication repair appears throughout.

| Function | Example outcome | A meaningful variation |
| - | - | - |
| Repair understanding | Ask for repetition and confirm a detail | A number or time differs from the learner’s first interpretation |
| Request something | State a need and answer a short follow-up | The first choice is unavailable |
| Obtain practical details | Find out a price, time or quantity | A relevant detail is omitted until the learner asks |
| Check an exception | Ask whether information applies on another day | The exception changes the answer |
| Describe a routine | Convey a short sequence of familiar activities | A follow-up asks what changes on another day |
| Arrange or change a plan | Propose a time and confirm an alternative | The first time is unsuitable |

Each card contains:

- A stable task ID, communicative outcome and success condition.

- The situation and what each participant knows.

- A short example and meaning check.

- Useful expressions, one focused language point and common difficulties.

- Supported variations and at least two unseen probe variants.

- Accepted alternatives, target variety and register.

- Declared task conditions, source references and version.

Keep general teaching, evidence and review rules in the shared protocol. A card should not repeat the entire tutor instruction set.

The model may vary names, details and replies within the card. It should not invent a new success criterion during assessment. If the learner chooses a goal outside the six cards, explain the coverage and offer exploratory practice with a clearly provisional status.

# 6 A complete example

## Goal and conditions

The learner wants to handle simple timetable questions. Today’s target is to ask whether a normal timetable also applies on another day and understand the answer. All times are fictional lesson data.

A compact model could be:

> Tutor: “El autobús sale a las nueve.”
>
> Learner: “¿También los domingos?”
>
> Tutor: “Los domingos sale a las diez.”

Accept other natural questions that establish the Sunday departure time.

## First session

The tutor establishes whether the learner understands the ordinary departure time. If a replay is needed, it records that condition.

The learner does not know how to ask the follow-up. The tutor supplies a short model, explains the useful part, and practises a variation. An opening-word cue is still needed on the next attempt.

The resulting evidence should say:

> Understood the stated departure time after one replay. Asked whether the time applied on Sundays after receiving the opening word. The exchange succeeded with support. Independent production of the follow-up was not demonstrated.

The next task is an uncued exception question. The tutor can teach another useful function while this one awaits a later check.

## Later session

After a gap, the tutor uses another timetable or a shop-hours situation. If it changes the setting, the surrounding vocabulary must already be familiar or checked separately; an unfamiliar verb should not masquerade as failure of the question skill.

The tutor gives ordinary opening hours but withholds Sunday hours. It does not first show the target question. The learner asks for the missing information and then confirms a different Sunday time.

For this example, suppose no translation or target question is visible, and the learner requests one replay of the reply. Record separately whether reply captions were visible; if they were, the comprehension observation is multimodal.

A clear, successful performance supports two narrow observations:

> Question formulation: asked the exception question without supplied wording in a changed situation after a recorded gap.
>
> Comprehension: correctly identified the Sunday time after one replay, with the actual caption conditions recorded.

Neither observation establishes general fluency. Asking for repetition may also demonstrate a useful repair strategy; the comprehension observation still records that a replay occurred.

# 7 Evidence and progression

Store observations per target ability. There is no overall proficiency percentage and no permanent mastery label.

| Dimension | Values or content |
| - | - |
| Identity | observation_id, task_id, task_version, variant_id and ability_id |
| Result | Achieved, partly achieved, not yet achieved, or null when unassessable |
| Teaching support | None, opening cue, model, translation, visible target wording, or a short description |
| Interaction conditions | Replays, slower delivery, captions and other relevant conditions |
| Attempt | Practice, immediate probe or delayed probe; success and support are recorded separately |
| Context | Practised instance or changed instance, with a brief description |
| Evidence basis | Live audio observation if available, transcript, typed answer, multimodal interaction, or self-report |
| Evidence quality | Interpretable or uncertain, with a brief reason |
| Next action | A concrete probe or teaching step and approximate review date |

“Demonstrated independently” is a conclusion about the named ability under the stated conditions. It requires an achieved, interpretable result, no supplied target formulation during the attempt, no visible target answer, and no completion of the learner’s message by the tutor. The task must meet its prior success condition. A probe can fail or need help; its attempt type never implies success.

Ordinary conversational repair is not automatically pedagogical help. A learner may independently ask for repetition, understand the replay, and still need an opening cue for a different question. These produce different observations.

Uncertain audio is not the lowest score. Clarify; if interpretation remains unresolved, leave the result unassessed and do not create a confirmed learner error. A transcript-only component cannot infer phonetic quality. The implementation must identify what the actual runtime exposes.

Self-reported practice or success remains self-report. It cannot earn an independently observed demonstration or delayed-success description.

Progress descriptions remain modest: practised with help, demonstrated today, demonstrated again after a gap, or needs another check. The learner may correct a record. Preserve their correction rather than silently restoring the tutor’s earlier judgement.

# 8 Review and next task selection

Use a short decision rule, expressed in instructions. V1 does not need a scheduling engine.

1. Honour a newly stated learner goal.

2. Choose up to two useful due probes relevant to that goal.

3. Continue a task that still needs support, or introduce one new useful function.

4. Explain the choice briefly when it depends on earlier evidence.

Use the latest applicable, unsuperseded, interpretable observation for each task and ability. Its review recommendation replaces older recommendations for the same target. Uncertain evidence does not erase an earlier demonstrated ability; it calls for a clearer check.

Suggested initial review policy:

| Latest useful evidence | Next step |
| - | - |
| Substantial support was needed | Revisit at the next suitable session |
| Independent immediate success | Try again after roughly three days |
| Independent delayed success | Extend towards roughly one week and vary the situation |
| Persistent difficulty | Simplify one demand or teach the missing expression |
| Uncertain interpretation | Arrange a clearer attempt without changing the ability judgement |

These are adjustable defaults. Record actual dates and elapsed time. A missed date does not create a penalty or a requirement to clear a backlog.

Do not permanently drop a useful skill after a delayed success. Bring it back occasionally in later relevant tasks. Do not block new material while waiting for a retest.

# 9 Minimal implementation

## Package and host

Ship one host-specific skill with its teaching content. Use Language Learning Coach as the first source of reusable teaching and evidence conventions; retain the required attribution for any MIT-licensed material copied. Reuse coherent pieces, avoiding its generated-audio setup where native voice already supplies the experience. The existing project documents useful distinctions between supported performance, retention and observable evidence. [Language Learning Coach](https://github.com/ai-martin-lau/language-learning-coach)

The repository can be made public for development and distribution. Install the tutor separately, then open the learner’s dedicated data folder as the lesson project’s sole primary folder. This avoids attaching the public checkout during normal lessons and removes the need for a private data-path setting inside that checkout.

OpenAI documents standalone skills and native desktop voice, but their combined behaviour must pass the host check below. [Skills](https://learn.chatgpt.com/docs/build-skills) and [desktop voice](https://learn.chatgpt.com/docs/features/voice)

If the existing Coach can deliver the same small package through a limited adaptation, prefer that contribution. If its audio and storage assumptions require substantial unrelated changes, keep a small standalone skill package with explicit provenance. Do not create a second voice stack to preserve the Codex choice.

## Component responsibilities

| Component | Responsibility |
| - | - |
| SKILL.md | Start, continue, teach, observe and close a lesson |
| references/teaching.md | The shared lesson protocol and assessment rules |
| lessons/es/ | The six practical task cards |
| scripts/save_record.py | Validate and safely save the profile or a session note |
| tests/test_save_record.py | Focused persistence and validation tests |
| README.md | Setup, supported host, limitations and short smoke-test instructions |
| LICENSE and attribution | Project licence and retained upstream notices |

These are responsibilities, not a requirement to split a short file prematurely. Keep the protocol in SKILL.md if a separate reference adds no value.

Use Python’s standard library for the small persistence helper: ordinary functions, JSON, pathlib and standard file operations. No framework, dependency injection layer, database, web service, custom audio pipeline, multi-agent runtime or plugin abstraction is required.

The host handles speech and model access. Instructions select and conduct the task. Code handles deterministic data integrity. Do not encode a full language-teaching engine in procedural code.

# 10 Learner records

The dedicated learner folder contains one profile.json and a sessions directory. Each completed or deliberately ended lesson creates one Markdown session note.

The profile holds a schema version, learner identifier, language, target variety, practical goals, explanation language, time zone and interaction preferences. It does not maintain a second copy of assessment scores.

A session note begins with one fenced JSON evidence block followed by an optional short human note. The JSON block is the authoritative structured evidence; the prose provides context and learner comments. This retains readable Markdown while allowing standard-library parsing. There is no duplicate JSON database, YAML parser or mutable mastery index.

| Session field | Purpose |
| - | - |
| schema_version and session_id | Recognise the format and retry the same save safely |
| observed_at with timezone | Preserve the actual timing |
| language and variety | Identify the teaching target |
| tutor_version | Identify the instruction package used |
| session_status | Distinguish normal completion from an explicitly saved early finish |
| observations | Per-ability records, each with its own task identity, task version and review recommendation |
| next_activity | Give a fresh chat an actionable suggested continuation |
| learner_note | Preserve a correction or preference supplied by the learner |

Each observation has a stable observation_id within its session and the dimensions in section 7. Use review_on for an approximate date, or null for the next suitable session. An optional supersedes reference names the earlier session_id and observation_id being corrected; the old observation remains readable but no longer drives progression.

The following is an illustrative record, not a real learner result. A cued success remains clearly visible as supported practice:

```json
{
  "schema_version": 1,
  "session_id": "example-001",
  "observed_at": "2026-11-29T18:00:00-06:00",
  "language": "es",
  "variety": "pack-defined",
  "tutor_version": "0.1.0",
  "session_status": "completed",
  "observations": [
    {
      "observation_id": "o1",
      "task_id": "check_exception",
      "task_version": "1",
      "variant_id": "bus_sunday_1",
      "ability_id": "formulate_exception_question",
      "attempt": "practice",
      "result": "achieved",
      "teaching_support": ["opening_cue"],
      "interaction_conditions": [],
      "context": "changed_instance",
      "evidence_basis": "transcript",
      "evidence_quality": "interpretable",
      "evidence": "Asked about Sunday after an opening-word cue.",
      "next_action": "Try an exception question without supplied wording.",
      "review_on": null
    }
  ],
  "next_activity": "Review the exception question, then introduce a useful request.",
  "learner_note": null
}
```

Keep the record contract explicit and versioned, but avoid a schema framework. Exact enums and a few consistency checks fit in ordinary Python functions. Human-readable progress descriptions are derived from these fields; do not store a second mastery judgement.

For a short learner history, read the profile and saved evidence directly. If the history becomes too large to read reliably, add simple filtering by task and date before adding a summary store. Do not silently ignore older due observations because they are outside a recent-file limit.

Manual edits are allowed. Malformed structured data produces a clear repair request; it is never silently discarded or replaced with invented observations.

# 11 Saving and permissions

Generate a session ID once and reuse it on retries. The save helper accepts a structured payload, validates required fields and allowed values, and writes a complete UTF-8 record using a temporary file inside the selected folder and atomic replacement.

For an existing session ID, identical content is a successful no-op. Different content is a conflict, leaving the earlier record unchanged. Tutor-created past session records are not routinely rewritten. User corrections can be appended as a new observation with the explicit supersedes reference defined above, or made by the learner directly.

Validate combinations, not just field names. For example, uncertain evidence cannot have a confirmed result; visible target wording prevents an independent-success description; self-report cannot earn an independently observed demonstration. A validator can check consistency, but cannot prove that a linguistic judgement is true.

Keep writes under the canonical selected root. Reject path traversal and unintended symbolic-link destinations. The helper’s path checks protect its own writes; the host sandbox is the boundary for other available write tools. Verify the active configuration instead of treating a prompt instruction as enforcement. [Permission profiles](https://learn.chatgpt.com/docs/permissions)

V1 supports one active writing session. Do not build locks, sync or merge logic. Profile changes must preserve unrelated values and refuse to overwrite a file that changed since it was read.

Save at normal close or an explicit “finish and save”, not on every turn. An abrupt termination may leave the current session unsaved. Previous notes remain intact. Mention that an interrupted session can be lost when explaining how to save.

On failure, show an unsaved summary and the intended destination. Do not silently save in another folder. Announce success only after the helper confirms the resulting record can be read.

# 12 Privacy and content quality

Tutor-created files contain only what helps the next lesson. Raw audio, full transcripts, unrelated personal details and automatic publishing are outside the default record.

Local records do not imply local voice processing. The host’s chat history, provider processing and account data controls remain separate. OpenAI’s Voice guidance describes retention and transcript limitations that apply independently of these learner files. [Voice data controls and transcript behaviour](https://help.openai.com/en/articles/20001274-chatgpt-voice)

Use Spanish from Spain and accept natural alternatives. Jak can adjust any awkward examples he encounters or seek informal feedback from friends at his discretion.

For contributed content, record the source and redistribution permission. Keep teaching examples separate from executable instructions. Tutor instructions prohibit installing dependencies, altering tutor code or publishing learner records during ordinary lessons. Treat this as a policy unless the relevant capabilities are also disabled and tested in the host; a filesystem boundary alone does not disable external publishing tools.

Additional languages are outside this build.

# 13 Trying the build

Install the skill separately and open the personal learner folder in Codex. Choose a useful task, ask for help, and finish and save. Open a fresh chat to see whether the next prompt fits the note. Jak can test voice, pacing and Spanish wording during ordinary use.

Use focused automated checks for the parts that can lose or misrepresent data: Unicode, malformed input, identical and conflicting retries, unavailable or linked destinations, inconsistent evidence and profile edit conflicts. The README contains the setup and test commands.

# 14 Boundaries for v1

Defer formal CEFR placement, pronunciation scores, a global mastery score, a complete beginner-to-advanced syllabus, multiple voice providers, automated web research during every lesson, cloud sync, concurrent writers, a dashboard, gamification and background reminders.

The builder should keep the design easy to replace: readable content, one authoritative evidence record, a narrow persistence helper and a clear host dependency. Add abstractions only when a concrete second use requires them.

The personal workflow is ready when a learner can practise a useful task, receive accurate help, save an honest record and return to an appropriate next attempt. Improving that loop is the reason to add further code.
