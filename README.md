# Parlo

Parlo is a personal beginner Spanish tutor for Codex desktop voice. Pick something you want to do in Spanish, practise it with a partner, then return to a fresh chat that can read what you tried and how much help you needed. The six cards use **Spanish from Spain**. You can also practise by typing.

## Start a lesson

You need a desktop account with Codex local skills and voice enabled, and Python 3.9+ with system time-zone data. Parlo uses the host's voice and model. The installed skill includes its own teaching materials and uses only Python's standard library. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Desktop voice](https://learn.chatgpt.com/docs/features/voice)

1. From this checkout, install a separate copy as a user skill. The copy command stops if a previous installation exists.

   ```sh
   mkdir -p "$HOME/.agents/skills"
   python3 -c 'from pathlib import Path; from shutil import copytree, ignore_patterns; copytree("skills/parlo", Path.home() / ".agents/skills/parlo", ignore=ignore_patterns(".DS_Store", "__pycache__"))'
   ```

2. Create a dedicated learner folder, for example with `mkdir -m 700 "$HOME/Parlo Spanish"`. Open **only that folder** as the Codex project. Keep the development checkout separate. Use a workspace-write permission profile that leaves the installed skill readable and the learner folder writable.
3. Start a fresh chat. Select **$parlo**, start voice chat and say **“I’m new to Spanish. I’d like to order breakfast.”** If the skill picker hasn't refreshed, restart the desktop app and open the learner project again. If voice is available only in a new voice chat, start there and explicitly ask to use Parlo. [Starting desktop voice](https://learn.chatgpt.com/docs/features/voice)
4. Ask for a replay, a hint, slower speech, an explanation in English or less correction whenever you need it. Say **“finish and save”** when you’re ready. Wait for confirmation of the session file.
5. Next time, open the same folder in a **new chat** and say **“Use Parlo. Let’s continue.”** You can also change the goal.

## What gets saved

One profile holds your goals and teaching preferences. One Markdown file per saved lesson contains a fenced JSON evidence block and optional short note. Read or edit either in an ordinary text editor. You can also ask the tutor to record a correction. The old observation stays readable and the amendment guides later lessons.

For example, asking about Sunday with an opening-word cue and understanding the reply after one replay are separate observations. The next lesson can try the question without a cue. The tutor records the actual medium, answer exposure and uncertainty. It gives no pronunciation score or overall level.

```text
Parlo Spanish/
├── profile.json
└── sessions/
    └── <session-id>.md
```

Use one active writing session per folder. Closing a chat abruptly can lose the current lesson. Completed saves survive. The helper validates records, checks the profile revision, writes atomically and reads the result back. A retry of an identical session succeeds. Conflicting content requires reconciliation. If saving fails, the tutor shows the unsaved summary and intended destination. [Record format](skills/parlo/references/records.md)

The learner folder contains short notes, with no raw recordings or full transcripts by default. Voice processing and the host's chat history are governed by account settings. The helper receives structured text. A filesystem permission profile controls sandboxed command writes. Connected apps, publication tools and escalations have their own controls. Keep lesson projects local and disable external capabilities you do not want available. [Voice data controls](https://help.openai.com/en/articles/20001274-chatgpt-voice) · [Codex permissions](https://learn.chatgpt.com/docs/permissions)

## Verify the prototype

From the checkout, run:

```sh
python3 -m unittest discover -s tests -v
```

The suite exercises the installed helper's command line using disposable learner folders. It covers Unicode, evidence validation, amendments, stale profile edits, conflicting retries, malformed history and write boundaries.

To try the full loop yourself, ask for a train time, request a hint, then say “finish and save”. Open the note to check what it says about the hint. In a fresh chat, ask to continue and see whether Parlo gives you a different timetable to try. The automated checks and a fresh-context text lesson have been exercised. Voice pacing, captions and microphone behaviour depend on the desktop session.

[Teaching protocol](skills/parlo/references/teaching.md) · [Task cards](skills/parlo/lessons/es) · [Provenance](skills/parlo/NOTICE.md) · [MIT licence](LICENSE) · [Design notes](prop.md)
