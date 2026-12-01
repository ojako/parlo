# Parlo

Choose a language and a conversation you want to have. Order breakfast in Japanese, ask about a train in Italian or arrange coffee with a friend in French. Parlo plays the other person, responds to what you actually say and remembers a useful next step for each language.

Parlo builds each conversation around something you want to accomplish. The same task can work across languages. When ordering breakfast, for instance, success means the server knows what to bring you. Codex adapts the food, wording and level of formality to the setting. Text lessons are open to any language Codex can use for the exchange. For voice, try a turn in your chosen language. If speech is repeatedly misheard or the spoken reply is hard to follow, you can continue the same scene in writing.

Use text or your desktop session's available voice mode. The lesson uses your existing Codex model and voice access. The local helper needs Python 3.9+ with system time-zone data. There are no API keys, extra speech services or runtime packages to install. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Desktop voice](https://learn.chatgpt.com/docs/features/voice)

## Start a lesson

1. Install the skill from this checkout, or run the same command to update an unmodified installation.

   ```sh
   python3 scripts/install.py
   ```

   The installer copies the skill to `~/.agents/skills/parlo`. If you are developing Parlo, run `python3 scripts/install.py --link` instead: it links that folder to this checkout, so Codex always uses your latest files, and moves any previous copy to `~/.agents/parlo-backups/`. Running the plain command again switches back to a copy. On upgrade from the original French or Spanish bundle, it moves the old `lessons/` folder, including any custom lessons inside it, to `~/.agents/parlo-backups/` and prints the exact location.

2. Open a fresh Codex chat and select **$parlo**. Parlo introduces itself and offers setup or a return to your saved lessons. It can help you choose a local learner folder. You can create an empty folder such as `~/Parlo lessons` and open it as your Codex project, use an existing learner folder, or practise without saving.
3. Tell Parlo which language you want to practise, which language you prefer for explanations, and something you want to do. You can give a preferred name or skip it. Parlo offers a few short scenes to find a starting point. You can ask for a hint, pass, or skip straight to your lesson.
4. Say **“finish and save.”** Next time, open the same project and send **$parlo**. Ask **“my progress”** for what you’ve managed, which hints helped and one thing to try next. Say **“how do I use Parlo?”** to hear the instructions again. Try **“Spanish today”**, **“Back to French”**, **“change my setup”** or **“check my level”** at any time.

## Make the lessons yours

Tell Parlo where you’d like to use the language and, if you want, what interests you. For example, **“I want to use Spanish to make plans with neighbours. I like live music. Give me a chance to answer before offering a hint.”** Parlo can turn the next invitation into arranging a concert. If you say it feels too easy, the friend can change the meeting time and let you negotiate.

You can ask Parlo to remember or remove an interest, change a language goal, or adjust how it gives feedback. Remembered interests can inspire lessons across languages. Goals, teaching preferences and evidence of ability stay with the language you practised.

## Choose where records live

By default, Parlo stores your profile and lesson notes in the project folder you opened. To use a separate folder, say **“Keep my Parlo records in ~/Parlo lessons”**, or create that folder and add the following setting to the project’s `.env` file.

```dotenv
PARLO_DATA_DIR="~/Parlo lessons"
```

You can use an absolute path or a path relative to the project. Quote paths that contain spaces. Choose the folder containing your existing `profile.json` and `sessions/` to resume earlier lessons. Choosing a different folder switches which records Parlo uses. Moving existing records is a separate operation.

Run Parlo commands from the project folder. A `PARLO_DATA_DIR` set in the process environment takes priority over `.env`. Ask **“Where are my records?”** or run this command to see the resolved folder and which setting selected it.

```sh
python3 "$HOME/.agents/skills/parlo/scripts/save_record.py" location
```

## Voice and thinking effort

For a spoken lesson, open your learner chat and select **Start voice chat** when available. Try **Sol with Low (Light) thinking effort** for everyday lessons. GPT-Live handles the spoken exchange, and the selected Codex task model handles requests in that task. You can ask “Which model should I use?” at any time. [Parlo’s guide to Sol, Luna, Astra and dictation](skills/parlo/references/onboarding.md#voice-and-model-choice) · [Desktop voice](https://learn.chatgpt.com/docs/features/voice)

## Live progress dashboard

Say **“Parlo, open my dashboard”** from a chat in your Parlo project. Parlo starts a local server and opens the progress view in the in-app browser when available. Leave it open beside your voice lesson. With as-you-go notes, new evidence appears after a checkpoint. With finish-only notes it appears when you save.

The dashboard shows what you told Parlo about yourself, the words and phrases recorded in each language, and why the tutor suggests more practice. Open a vocabulary entry to see its lesson context. You can also say **“For Spanish, remember that I want to focus on asking follow-up questions”** to set a priority yourself. Older notes can still inform recommendations even when they contain no vocabulary tags.

To start the same dashboard yourself, run this from your **project folder**.

```sh
python3 "$HOME/.agents/skills/parlo/scripts/dashboard.py"
```

Open the local URL it prints. Press Ctrl-C in that terminal to stop it. The server listens on your computer’s loopback interface. It reads the same local profile and Markdown notes as the tutor. You can browse any saved language while continuing the active lesson. Restart the dashboard after changing the storage setting so it follows the newly selected folder.

## A plan across lessons

Open the dashboard to see the four-stop course timeline, or say **“Let’s follow the outing course”** or **“the eating-out course”** to select one in your current language. You can inspect a milestone, revisit an earlier step or continue with a different goal. Ask **“What’s my plan?”** to hear what you’re working towards, where an earlier success will come in handy and what to try next. One course builds towards arranging an outing. You might find out when the pool opens, propose a time and then handle a change of plan. The other builds towards ordering what you want at a café, including when you need to check a price or your choice has run out. The tutor uses each language’s own evidence to decide where to start, and the helper flags abilities whose planned review date has arrived. [Courses](skills/parlo/references/path.md)

## What gets saved

`profile.json` remembers your optional preferred name, selected target and explanation language. Each target has its own goals, variety and teaching preferences. Choose “remember as we go” to keep a readable lesson note in `sessions/` as useful evidence emerges. If the chat ends unexpectedly, open the same project to pick up from the last saved attempt. “Finish and save” completes the note. You can also save only at the end, practise unsaved, or discard the current unfinished note. Existing learners keep finish-only saving until they choose otherwise.

A learner who types « 18 h 30 ? » after a cue has made a workable suggestion. Next time Parlo can give them a different shift and let them choose the time unaided. A typed response supplies evidence about written interaction. Voice lessons record which audio, transcripts or captions were actually available.

Use one active writing session per learner folder. The helper checks the profile revision and confirms atomic saves by reading them back. Earlier Spanish notes keep their original contents and paths. You can also ask the tutor to record a correction. The learner folder holds short learning notes. The host manages chat history and voice processing according to your account settings. [Record format](skills/parlo/references/records.md) · [Voice data controls](https://help.openai.com/en/articles/20001274-chatgpt-voice)

## Check learner records

From the project folder run `python3 "$HOME/.agents/skills/parlo/scripts/save_record.py" lint`, or ask Parlo to **“check my records”**. It checks the profile, every session note and the references between visits. Failures identify the file and return a nonzero exit status. Lint is read-only, including for older profiles. The tutor checks the same record format when saving, and the dashboard checks it when reading.

## Improve a lesson

Author a course lesson once, in the repository, for use across languages. A more capable model can help the author work through the teaching decisions during development. Give the voice or text tutor a plan it can play immediately. Specify who knows what, how to open, what counts as success, how to respond to an unexpected choice, how much help to give and what to change on a later visit. Leave the choice of words, register and pace to the conversation. The [course lessons](skills/parlo/references/path.md) follow this pattern. A new course is a folder of four plans under `lessons/`, an entry in `scripts/course.py` and a section in the course outline. A new ability also needs its criterion in the shared tasks and a label in `dashboard/app.js`.

Hand the lesson to a fresh tutor and try it in a disposable learner folder. When testing a particular delivery model, run the exchange with that model. If the tutor has to invent a crucial fact, gives the answer away or misses a valid alternative, revise that part of the plan. Replay with a different answer or a request for help. Save and open a fresh chat to check the note and the next opening. Voice pacing and microphone behaviour need a live desktop voice session.

Run the same checks as CI from the checkout. Install the development linter in a virtual environment.

```sh
python3 -m pip install -r requirements-dev.txt
python3 -m ruff check .
python3 -m unittest discover -s tests -v
```

The tests use disposable folders and invoke the learner-facing record commands. Use semantic commit subjects and explain the learner impact and verification in the body.

[Teaching protocol](skills/parlo/references/teaching.md) · [Shared conversation tasks](skills/parlo/references/tasks.md) · [Provenance](skills/parlo/NOTICE.md) · [MIT licence](LICENSE) · [Original prototype design](prop.md)
