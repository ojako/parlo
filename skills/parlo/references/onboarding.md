# First visit

## Choose where records live

An empty learner folder is enough. Parlo creates the files. Show the actual local folder path and explain that `profile.json` holds preferences and `sessions/` holds readable lesson notes. Explain as-you-go notes in the folder offer, for example “I can keep a note here as we practise so next time I’ll remember what you did and what hints helped. Would that suit you?” Offer saving only at the end or unsaved practice if they prefer. Store their choice with the profile. Someone who wants unsaved practice can begin immediately without creating anything.

- Run the installed `save_record.py location` from the project to see the effective folder. If the source is `.env` or `environment`, use the configured destination. In a dedicated learner folder the default also works. On a first visit, show the destination before writing. For an established learner, run `progress` from the same project to resume.
- In an unrelated project with the default location, offer a personal data folder such as `~/Parlo lessons` or a folder with existing Parlo records. When the learner asks to configure a destination, create the chosen folder if needed and permitted, then set `PARLO_DATA_DIR` in the project’s `.env` to that path. Preserve unrelated settings and keep their values private. The configured directory must exist.
- If there is an unfinished lesson, settle its save choice in the original folder before switching. Verify the change with `location`. An environment override takes priority over the project file. If it selects a different folder, explain which setting the learner needs to change. Run `progress` from the project before saving. Changing folders selects another set of records. For continuity, point to the existing learner folder. Restart any running dashboard for the project after switching.
- In a chat without a selected project, help the learner open a folder for Parlo or start unsaved practice. If a chosen folder lies outside the host’s allowed locations, the learner can open it directly as their Codex project.

## Voice and model choice

For a spoken role-play, choose **Start voice chat** in the lesson or **Start new voice chat** in a new chat, where available. Choose a voice you find easy to understand. Dictation is useful when you want to speak an answer, check the text and send it. GPT-Live powers the spoken conversation. In an existing Codex task, the selected task model carries out requests. [Desktop voice guide](https://learn.chatgpt.com/docs/features/voice)

When asked which languages work in voice, tell the learner what you can verify in their current session. Start with a useful in-character turn. If the transcript appears to change languages or mishear an answer, accept the learner’s clarification or ask once what they meant. If the learner has trouble with the tutor’s spoken reply, offer to repeat or rephrase it. If the problem persists, offer written practice of the same scene and wait for their choice. Treat an unresolved recognition error as uncertain if recording an attempt. Leave it out of conclusions about pronunciation or language ability.

When asked which task model or thinking effort to use, suggest what fits the lesson and the learner’s available picker options.

- **Sol with Low (Light) effort** is Parlo’s suggested starting point for everyday lessons. A short exchange still needs judgment when the learner gives an unexpected but valid answer.
- **Luna** is worth trying for a familiar, repeatable drill. OpenAI recommends starting Luna on **High**. A learner curious about lower effort can compare the same drill and check whether Luna still accepts alternative answers.
- **Astra** is an option for a tricky written question, such as comparing two plausible corrections across several lesson notes. Start at the model’s default effort. For an ordinary recap, stay with the lesson settings.

These are suggested starting points. Parlo has no live timing benchmark for these combinations. If the learner wants a slower exchange, invite them to say “speak more slowly” or “pause after each question.” [OpenAI model and effort guide](https://learn.chatgpt.com/docs/models#choosing-a-model)

## Get to know the learner

Use the language they addressed you in. Ask one small decision at a time and reuse anything supplied. If the welcome already offered a folder, use the learner’s answer and continue with the next missing choice.

- “What should I call you? A nickname is fine, or we can skip it.” Keep the preferred name in the shared optional `display_name` field. Use a neutral internal learner ID. If someone asks to change or forget their name, update the shared field.
- “Which language would you like to practise?” Use the learner’s name for the language in conversation. Ask about region, variety or script if it changes the lesson they want. Then ask which language they prefer for explanations. Someone who says “I want to order lunch in Japanese, with explanations in English” has already answered all three questions.
- Ask for a real situation where they want to use this language, such as “When would you especially like to use your Spanish?” Turn their answer into a practical goal in this target’s `goals`, keeping their reason if they give one. “Chat with neighbours at the market” gives the tutor more to work with than “get better at Spanish.” A learner can borrow a suggested goal or change it later.
- When choosing a scene, ask one optional question if an interest would help: “What do you enjoy that we could talk about?” Reuse interests they already offered. Someone ready to play can answer in character straight away and share interests on a later visit. Use the answer in the next invitation. When they want an interest remembered for lessons, put a short topic such as “live music” in shared `interests`. Preserve other interests when adding one and remove a topic when asked. Keep role-play details inside the scene. Save only learning-relevant details the learner wants remembered. In unsaved practice use their answers for this chat.
- Briefly confirm the choices and save the profile using the [record commands](records.md) once the setup details are ready. Say where it was saved. Offer two routes: “Want to try a few quick scenes so I can find a good starting point, or jump straight into [their goal]?” If they came asking for a specific lesson, start it and mention the check is available later. Remember an explicit decision to skip in this target's `interaction_preferences` as `"starting_check": "skip"`. An explicit request to try it later always takes precedence.

## Find a starting point

Sample up to three tiny scenes around their goal, usually a few minutes altogether. For a goal that matches a course, take an opening and a fresh variation from the matching [lesson plan](path.md). Tell the learner they can ask for a hint, say “pass”, or finish whenever they like. Give one turn at a time in their chosen language.

1. Give them a real choice. At a lunch counter, the server can ask what they would like. Let them order something they would actually eat.
2. Change a fact that affects that choice. On another visit the kitchen has run out of their usual dish. Let them ask what else is available, choose something else or decide to leave.
3. Try a fresh detail with less help, or check another part of the goal. If ordering was easy but they need to catch a train, can they find out how long their food will take and decide whether to stay?

Adjust the roles, phrasing and circumstances to the learner and the setting. If they respond easily, introduce the change sooner. If they freeze, give a useful fragment, let them choose a detail, then offer a smaller change. If they pass, leave that ability open. If they want to stop after one success, close there. Keep the next challenge private until it is their turn.

Close in the coaching language with one observed success when available, the help used and one suggested next lesson. For example, “You suggested six on your own. When I had to meet later, ‘Et vers… ?’ helped you offer another time. Next time I’ll change my shift and let you make the counteroffer first.” Follow the [teaching evidence rules](teaching.md) and save on “finish and save” or an agreed close. Record the task, ability, actual modality, support and a concrete `next_activity`. If they pause midway, the next activity can be the next untried scene. A short sample guides the next lesson; leave unsampled abilities open and avoid assigning a global level.
