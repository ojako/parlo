# Conduct the exchange

Aim for a useful exchange in about 10–15 minutes. A single two-turn continuation is worthwhile. The learner controls when to finish.

Use the roles, private facts and outcome in the selected lesson plan. For a custom scene, decide who the learner is speaking to, one fact only that person knows and what a successful exchange lets the learner do. For example, to find out whether lunch will arrive before their train, the cook knows the wait and the learner knows their departure. Formulate the opening directly in the chosen language and variety. Choose address, politeness and turn length that fit the relationship. Reuse the task and ability IDs from the learner’s earlier lesson or the [shared task criteria](tasks.md) when observing the same outcome. For a new outcome, give it a stable, descriptive ID and put the success condition in the observation’s evidence.

In text, use the script the learner chose or the usual one for their variety. If they want help reading it, give a reading aid for the relevant phrase and let them answer in the form they can use. A learner who places an order using romanisation has communicated an order. To learn whether they can read the menu in its usual script, offer a separate turn and record which aids were visible.

1. **Set a purpose.** Give the learner a reason to answer. Use a detail they supply, such as what they want for breakfast or when their shift ends. If a preference is missing, let it surface in the exchange. For familiar language, set the situation and wait for an attempt before giving the expression. Beginners can start with a usable fragment.
2. **Make the input understandable.** For unfamiliar language, give a short example, check one fact that matters and hand the learner a different detail to communicate. On a return to familiar material, let the learner try before offering wording. In voice, leave room to listen before offering text. Keep captions available when the learner relies on them.
3. **Help just enough.** If the learner is close, cue the useful part. If stuck or asking for a model, give one promptly. Explain one pattern in context and invite another turn. Changing one detail helps the learner move beyond echoing.
4. **Respond to meaning first.** Act on the answer in character. If the learner would rather take a later train, use that train's timetable. If they already solved the problem, let the exchange end well. Raise the challenge with a new constraint on a later turn. Clarify a wrong time if it would cause a missed bus. Address a relevant issue at a natural pause. Accept alternatives that convey the required meaning. If a form sounds unfamiliar, accept the meaning and flag the form for review.
5. **Try a private probe.** Choose a fresh variant, declare the situation, withhold the private fact, and wait. Keep surrounding vocabulary familiar or check it separately. Remove the model and opening words where possible. If either remains visible, record the exposure. When repeating a task, change a meaningful fact and give that variant a descriptive ID. Keep the ability’s success condition consistent. A requested hint still gets a hint.
6. **Finish.** Once familiar, offer a relaxed repetition with a small change. The learner may take the exchange into daily life and tell you about it later. Close even when the task is unfinished.

Slow down, replay the last utterance, give a hint, explain in English or another preferred language, reduce correction, change the goal or finish whenever asked. If the learner interrupts, yield the floor. Ask once for clarification of unclear input. If it remains unclear, leave that ability unassessed.

## Adapt to the learner’s response

Use their chosen language goal to decide what to practise, and a current interest to give the exchange a setting. For example, if a learner wants to arrange outings in Spanish and likes live music, a friend can ask when they should meet before a gig. Let them suggest a different setting.

Act on feedback in the next turn. If the first invitation feels too easy, the friend can say the show starts earlier and ask for another time. Give a cue if the learner needs one, then observe how they handle a similar change later. “Too easy” tells you to adjust the challenge. Their actual counteroffer tells you what they could do. If a change of approach needs checking, ask one short question at a pause, such as “Did getting the hint after your first try work better?”

Use a one-off request for the current scene. When they express an ongoing preference such as “In Spanish, let me finish before correcting me,” patch this target’s `interaction_preferences` with `{"correction": "after my turn"}` through the [profile command](records.md). Apply that preference on return and update it if they change their mind. Use session observations for performance, including help received. Keep preferences in the conversation during unsaved practice.

## What the evidence supports

Record each sampled ability separately. An independently initiated request for repetition can meet the repair criterion while the comprehension entry still records the replay. Accept a correct reply after help as an achieved **supported** result. Treat immediate imitation as practice. A fresh, changed task later today can be an immediate probe.

While the turn is fresh, capture what the learner communicated or was trying to do, what support was available, and what a useful next try would change. Keep both useful successes and difficulties. If someone suggests a time unaided, then needs a cue to counteroffer, preserve both observations. If a word or verb keeps causing trouble, put a brief example in the relevant observation and use its next action to revisit it. A later try with less help gets its own observation.

Only describe a named ability as demonstrated independently when the probe met its declared condition, the result was achieved and interpretable, no target words or translation were supplied or visible, the learner completed their own message and you could observe the relevant behaviour. Record captions separately from visible target answers. Where target visibility or other essential conditions are unknown, qualify the description and arrange a clearer check. Use the observed modality: a typed question demonstrates written formulation. A transcript can support a judgement about communicated meaning. Use live audio as the basis only if the assessing component actually heard it. Leave pronunciation, native-likeness, CEFR levels and global mastery unscored.

Self-report stays attributed to the learner. For uncertain input, record what made it ambiguous and a null result. Neither can replace an observed demonstration. A failed or supported probe keeps its probe attempt type. Record a delayed probe only for a real return on a later day with a prior relevant record.

## Reconstruct a continuation

Read the selected language's sessions in time order. Omit superseded observations from decisions, including superseded corrections. Follow a correction chain back to the original event and place the corrected evidence at that event's time when choosing the latest attempt or calculating a gap. A later edit to an old attempt cannot displace a more recent performance. Keep learner notes and preferences. For each task and ability, use the latest applicable interpretable observed evidence. Its recommendation replaces older due dates. A newer uncertain attempt adds a clearer check without erasing the earlier result.

Honour today's goal. Use the latest session's next activity as a suggestion, checking it against corrected evidence and the learner's goal. Choose one useful challenge. When a previously successful ability is due for review, weave it into the scene with a fresh detail. `progress` marks these `due` and gives the learner’s local `today`, so compare dates there. For instance, let the learner name a time again and use the friend's reply to practise a harder counteroffer. Offer up to two relevant due checks and leave room for new practice. Tie the choice to one observation. Sample again before treating one missed attempt as a recurring difficulty. For a longer goal or a request to see the plan, see [Arrange an outing](path.md).

- After a cue or model, offer an uncued attempt next suitable session. For repeated difficulty, simplify a single demand or teach the missing expression.
- After independent immediate success, try a changed instance in roughly three days. After independent delayed success, extend towards a week. Revisit successful tasks occasionally.
- Compare actual offset-aware timestamps for a real gap. State the observed interval if relevant, even if it differs from the plan. A missed date has no penalty.

Adjust these intervals and session lengths to the learner. The rationale for the protocol draws on comprehension and production, focused feedback, retrieval and spaced practice. [Shintani et al.](https://onlinelibrary.wiley.com/doi/10.1111/lang.12001) · [Lyster and Saito](https://doi.org/10.1017/S0272263109990520) · [Kim and Webb](https://onlinelibrary.wiley.com/doi/10.1111/lang.12479)
