const languageNames = new Intl.DisplayNames("en", { type: "language" });
const abilities = {
  coordinate_outing: "Coordinate an outing", complete_order: "Order to fit a constraint",
  propose_time: "Suggest a time", agree_new_time: "Agree on a new time",
  sequence_activities: "Put activities in order", describe_change: "Describe a change",
  ask_for_detail: "Ask for a detail", identify_detail: "Use the answer",
  initiate_repair: "Ask for clarification", confirm_detail: "Confirm a detail",
  make_request: "Make a request", respond_to_offer: "Respond to an offer",
  formulate_exception_question: "Check a timetable exception", identify_exception_time: "Confirm the revised time",
};
const bases = {
  typed_answer: "Written reply", transcript: "Transcript", live_audio: "Spoken exchange",
  multimodal: "Mixed media", self_report: "Learner’s account",
};
const supports = {
  opening_cue: "opening cue", model: "example", translation: "translation",
  visible_target_wording: "answer wording visible", tutor_completion: "completed by tutor",
};
const byId = id => document.getElementById(id);
const picker = byId("language");
let etag = "";
let request;
let timer;
let displayedTrack = null;

function showLanguages(saved, active) {
  const selected = picker.value;
  const currentLabel = active ? "Current · " + languageNames.of(active) : "Current language";
  const codes = new Set(saved);
  if (selected) codes.add(selected);
  const tracks = Array.from(codes, code => new Option(languageNames.of(code), code));
  tracks.sort((a, b) => a.text.localeCompare(b.text, "en"));
  picker.replaceChildren(new Option(currentLabel, ""), ...tracks);
  picker.value = selected;
  picker.parentElement.hidden = tracks.length < 2 && !selected;
}

function node(tag, value, className) {
  const el = document.createElement(tag);
  if (value != null) {
    el.textContent = value;
    el.dir = "auto";
  }
  if (className) el.className = className;
  return el;
}

function titleFor(observation) {
  return Object.hasOwn(abilities, observation.ability_id)
    ? abilities[observation.ability_id] : "Conversation practice";
}

function resultFor(obs) {
  if (obs.evidence_basis === "self_report") return "Self-reported";
  if (obs.evidence_quality === "uncertain") return "Needs a clearer check";
  if (obs.result === "achieved") return obs.teaching_support.length ? "Achieved with support" : "Achieved";
  return obs.result === "partly_achieved" ? "Partly achieved" : "Needs practice";
}

function helpUsed(values) {
  return values.map(s => supports[s] || s.replace(/^other: /, "")).join(", ");
}

function describeObservation(obs) {
  const item = node("div", null, "entry");
  item.append(node("h3", titleFor(obs)), node("p", [bases[obs.evidence_basis], resultFor(obs)].join(" · "), "meta"));
  item.append(node("p", obs.evidence));
  if (obs.teaching_support.length) {
    item.append(node("p", "Help used · " + helpUsed(obs.teaching_support), "support"));
  }
  if (obs.interaction_conditions.length) {
    item.append(node("p", obs.interaction_conditions.join(" · "), "support"));
  }
  return item;
}

function addSummaryItem(list, event, day, date, expanded, needsPractice) {
  const obs = event.observation;
  const item = node("li");
  const detail = node("details");
  detail.dataset.key = event.session_id + "/" + obs.observation_id;
  detail.open = expanded.has(detail.dataset.key);
  const summary = node("summary", titleFor(obs));
  if (event.due) summary.append(node("span", "Due for review", "chip due"));
  else summary.append(node("span", resultFor(obs), needsPractice ? "chip" : "chip ok"));
  detail.append(summary, node("p", [date(event.observed_at), bases[obs.evidence_basis], resultFor(obs)].join(" · "), "meta"),
    node("p", obs.evidence));
  if (obs.teaching_support.length) detail.append(node("p", "Help used · " + helpUsed(obs.teaching_support), "support"));
  if (needsPractice) {
    let reason;
    if (obs.evidence_quality === "uncertain") reason = "The evidence was unclear. A fresh attempt can give Parlo a clearer picture.";
    else if (obs.result !== "achieved") reason = "The exchange left part of the task unfinished.";
    else reason = "Help was useful on this attempt. Parlo suggests trying a fresh example with less help.";
    detail.append(node("p", reason, "helper"));
  }
  const nextStep = event.due ? "Due for review" : obs.review_on ? "Review " + day(obs.review_on) : "Try next";
  detail.append(node("p", nextStep + " · " + obs.next_action, "helper"));
  item.append(detail);
  list.append(item);
}

function fillSummaries(rows, day, date, requested, sameTrack) {
  const panel = byId("evidence");
  const expanded = new Set(sameTrack ? Array.from(panel.querySelectorAll("details[open]"), el => el.dataset.key) : []);
  const focused = sameTrack && panel.contains(document.activeElement) && document.activeElement.closest("details")?.dataset.key;
  const strengths = byId("strengths");
  const focus = byId("focus");
  strengths.replaceChildren();
  focus.replaceChildren();
  const entries = rows.flatMap(row => [row.latest && { ...row.latest, due: row.due }, row.latest_uncertain]).filter(Boolean);
  entries.sort((a, b) => Date.parse(b.observed_at) - Date.parse(a.observed_at));
  for (const event of entries) {
    const obs = event.observation;
    if (obs.evidence_basis === "self_report") continue;
    const achieved = obs.result === "achieved" && obs.evidence_quality === "interpretable";
    const needsPractice = !achieved || obs.teaching_support.length > 0;
    addSummaryItem(needsPractice ? focus : strengths, event, day, date, expanded, needsPractice);
  }
  strengths.parentElement.hidden = !strengths.children.length;
  focus.parentElement.hidden = !focus.children.length;
  const requestedFocus = byId("requested-focus");
  requestedFocus.hidden = !requested;
  requestedFocus.querySelector("p").textContent = requested || "";
  panel.hidden = !strengths.children.length && !focus.children.length && !requested;
  if (focused) {
    for (const detail of panel.querySelectorAll("details")) {
      if (detail.dataset.key === focused) detail.querySelector("summary").focus({ preventScroll: true });
    }
  }
}

function showCourse(course, sameTrack, hasGoal) {
  const list = byId("timeline");
  const note = byId("course-note");
  list.replaceChildren();
  const toggle = byId("preview-toggle");
  const foldPreview = course?.mode === "preview" && hasGoal;
  if (!foldPreview || !sameTrack || toggle.hidden) {
    list.hidden = foldPreview;
    toggle.setAttribute("aria-expanded", String(!foldPreview));
  }
  toggle.hidden = !foldPreview;
  toggle.textContent = list.hidden ? "Explore milestones" : "Hide milestones";
  const labels = { selected: "Your course", suggested: "Suggested course", preview: "Course preview" };
  byId("course-label").textContent = labels[course?.mode] || "Course path";
  byId("course-title").textContent = course?.title || "Explore a learning path";
  byId("course").dataset.course = course?.id || "";
  const shown = course ? course.milestones.filter(step => step.status === "demonstrated").length : 0;
  byId("course-progress").hidden = !course || course.mode === "preview";
  byId("course-progress").textContent = shown + " of " + (course?.milestones.length || 0) + " stops stamped";
  const others = byId("other-courses");
  others.replaceChildren();
  for (const other of course?.available || []) {
    if (other.id === course.id) continue;
    const item = node("li");
    item.dataset.course = other.id;
    const dot = node("span", null, "line-dot");
    dot.setAttribute("aria-hidden", "true");
    item.append(dot, node("strong", other.title), node("span", other.demonstrated + " of " + other.stops + " stops stamped"),
      node("span", "To switch, say “Switch to the ‘" + other.title + "’ course”.", "say"));
    others.append(item);
  }
  others.hidden = !others.children.length;
  note.textContent = course && course.mode !== "selected" ? "To choose this path, tell Parlo “Let’s follow this course.”"
    : course ? "" : "Ask Parlo what you can work towards in your next lesson.";
  note.hidden = !note.textContent;
  if (!course) return;
  const statuses = { demonstrated: "Demonstrated", practised: "Practised", upcoming: "Upcoming" };
  for (const [index, step] of course.milestones.entries()) {
    const item = node("li", null, "milestone " + step.status);
    const current = course.next_index === index && course.mode !== "preview";
    if (current) item.setAttribute("aria-current", "step");
    const stop = node("span", step.status === "demonstrated" ? "✓" : String(index + 1), "stop");
    stop.setAttribute("aria-hidden", "true");
    const body = node("div", null, "step-text");
    const heading = node("div", null, "step-heading");
    heading.append(node("h3", step.title));
    if (current) heading.append(node("span", "Next stop", "current-label"));
    body.append(heading, node("p", step.description));
    if (step.status !== "upcoming" || (!current && course.mode !== "preview")) {
      const label = statuses[step.status];
      const statusText = step.detail && !step.detail.startsWith(label) ? label + " · " + step.detail : step.detail || label;
      body.append(node("span", statusText, "step-status"));
    }
    item.append(stop, body);
    list.append(item);
  }
}

function amendmentOnly(record) {
  return record.observations.length > 0 && record.observations.every(obs => obs.supersedes);
}

function showLessons(notes, date, sameTrack) {
  const lessons = byId("lessons");
  const oldDetails = Array.from(lessons.querySelectorAll("details"));
  const expanded = new Set(oldDetails.filter(el => el.open).map(el => el.dataset.session));
  const focused = lessons.contains(document.activeElement) && document.activeElement.closest("details")?.dataset.session;
  const replaced = new Set();
  for (const { record } of notes) {
    for (const obs of record.observations) {
      if (obs.supersedes) replaced.add(obs.supersedes.session_id + "/" + obs.supersedes.observation_id);
    }
  }
  lessons.replaceChildren();
  if (!notes.length) {
    lessons.append(node("p", "Your first saved lesson will appear here. You can also ask Parlo to keep notes as you go.", "empty"));
    return;
  }
  for (const { record } of notes.slice().reverse()) {
    const detail = node("details", null, "lesson");
    detail.dataset.session = record.session_id;
    detail.open = sameTrack && expanded.has(record.session_id);
    const summary = node("summary", date(record.observed_at));
    let status = { in_progress: "Unfinished lesson", completed: "Completed", ended_early: "Finished early" }[record.session_status];
    if (amendmentOnly(record)) status = "Amendment";
    summary.append(node("span", status, "meta"));
    const body = node("div", null, "lesson-body");
    for (const obs of record.observations) {
      if (replaced.has(record.session_id + "/" + obs.observation_id)) {
        body.append(node("p", titleFor(obs) + " · Revised in a later note", "helper"));
        continue;
      }
      if (obs.supersedes) body.append(node("p", "Correction to an earlier observation", "helper"));
      body.append(describeObservation(obs));
    }
    if (!record.observations.length) body.append(node("p", "No ability was sampled.", "empty"));
    if (record.learner_note) body.append(node("p", "Learner’s note · " + record.learner_note, "helper"));
    detail.append(summary, body);
    lessons.append(detail);
    if (sameTrack && focused === record.session_id) summary.focus({ preventScroll: true });
  }
}

function showProfile(profile, languageName, courses) {
  const container = byId("profile-data");
  container.replaceChildren();
  if (!profile) {
    container.append(node("p", "After setup, your interests and goals appear here. Tell Parlo “Focus on…” to choose a practice priority.", "empty"));
    return;
  }
  const shared = [
    ["Preferred name", profile.display_name],
    ["Interests", (profile.interests || []).join(", ")],
    ["Explanations in", profile.explanation_language],
  ];
  const track = [["Goals", profile.goals.join(" · ")]];
  const names = {
    practice_focus: "Requested focus", correction: "Correction timing", pace: "Pace",
    hints: "Hints", experience: "Experience", course: "Chosen course",
    lesson_notes: "Saving lessons", starting_check: "Starting check",
  };
  const values = {
    lesson_notes: { as_we_go: "As you practise", at_finish: "At the end" },
    starting_check: { skip: "Skip" },
    course: { none: "No course selected", ...Object.fromEntries(courses.map(course => [course.id, course.title])) },
  };
  for (const [key, value] of Object.entries(profile.interaction_preferences)) {
    const label = Object.hasOwn(names, key) ? names[key] : key.replaceAll("_", " ");
    const choices = Object.hasOwn(values, key) ? values[key] : null;
    track.push([label, choices && Object.hasOwn(choices, value) ? choices[value] : value]);
  }
  for (const [heading, items] of [["Across languages", shared], ["For " + (languageName || "this language"), track]]) {
    const list = node("dl");
    for (const [label, value] of items) {
      if (!value) continue;
      list.append(node("dt", label), node("dd", value));
    }
    if (list.children.length) container.append(node("h4", heading), list);
  }
  container.append(node("p", "Tell Parlo “Focus on…” to set or change your practice priority.", "helper"));
}

function showVocabulary(words, date, track) {
  const container = byId("words");
  const sameTrack = displayedTrack === track;
  const expanded = new Set(sameTrack ? Array.from(container.querySelectorAll("details[open]"), el => el.dataset.key) : []);
  const focused = sameTrack && container.contains(document.activeElement) && document.activeElement.closest("details")?.dataset.key;
  container.replaceChildren();
  if (!words.length) {
    container.append(node("p", "No words or phrases recorded for this language yet. They appear here when Parlo saves them with a lesson attempt.", "empty"));
    return;
  }
  container.append(node("p", "Open a term to see the lesson evidence. The count shows how many saved attempts included it.", "helper"));
  let list = node("ul", null, "word-list");
  container.append(list);
  for (const [index, word] of words.entries()) {
    if (index === 5) {
      const more = node("details", null, "more-words");
      more.dataset.key = "more";
      more.open = expanded.has("more");
      list = node("ul", null, "word-list");
      more.append(node("summary", "More words and phrases (" + (words.length - index) + ")"), list);
      container.append(more);
    }
    const detail = node("details");
    detail.dataset.key = JSON.stringify([word.variety, word.term.toLowerCase()]);
    detail.open = expanded.has(detail.dataset.key);
    const summary = node("summary");
    const term = node("strong", word.term);
    term.lang = track;
    summary.append(term, " ");
    if (word.meaning) summary.append(node("span", word.meaning, "word-meaning"), " ");
    summary.append(node("span", word.count + (word.count === 1 ? " attempt" : " attempts"), "word-count"));
    detail.append(summary, node("p", ["Last seen " + date(word.observed_at), bases[word.evidence_basis]].join(" · "), "meta"),
      node("p", word.evidence));
    if (word.teaching_support?.length) detail.append(node("p", "Help on this attempt · " + helpUsed(word.teaching_support), "support"));
    const item = node("li");
    item.append(detail);
    list.append(item);
  }
  if (focused) {
    for (const detail of container.querySelectorAll("details")) {
      if (detail.dataset.key === focused) detail.querySelector("summary").focus({ preventScroll: true });
    }
  }
}

function render(history) {
  const { profile, sessions, recent_next_activity: nextActivity } = history;
  const track = picker.value || history.active_language || "";
  const name = track && languageNames.of(track);
  const day = value => new Intl.DateTimeFormat(undefined, {
    day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
  }).format(new Date(value + "T12:00:00Z"));
  const date = value => new Intl.DateTimeFormat(undefined, {
    day: "numeric", month: "short", year: "numeric", timeZone: profile?.time_zone || "UTC",
  }).format(new Date(value));
  const title = name ? name + " progress" : "Your progress";
  document.title = title + " · Parlo";
  byId("title").textContent = name || "Your progress";
  const goals = profile?.goals || [];
  byId("goal").hidden = !goals.length;
  byId("goal").textContent = "Your goal · " + goals.join(" · ");
  showLanguages(history.saved_languages, history.active_language);
  const firstStep = name ? "Choose something you’d like to do in " + name + "."
    : "Tell Parlo which language you’d like to practise and what you’d like to do.";
  byId("next").textContent = nextActivity || (goals.length ? "Start a conversation about your goal." : firstStep);
  const visits = sessions.filter(({ record }) => !amendmentOnly(record));
  const latestVisit = visits[visits.length - 1]?.record;
  const openLesson = visits.find(({ record }) => record.session_status === "in_progress");
  const continuing = openLesson && openLesson.record === latestVisit;
  byId("next-title").textContent = continuing ? "Resume your lesson" : nextActivity ? "From your last lesson" : "Start a lesson";
  byId("open-lesson").hidden = !openLesson;
  if (openLesson) {
    byId("open-lesson").textContent = "Unfinished lesson · " + date(openLesson.record.observed_at) + ". Ask Parlo to pick up here.";
  }
  byId("counts").textContent = visits.length + (visits.length === 1 ? " lesson recorded" : " lessons recorded");
  const due = history.abilities.filter(row => row.due).map(row => titleFor(row.latest.observation));
  const tally = [[visits.length, "lesson", ""], [(history.vocabulary || []).length, "phrase", ""], [due.length, "review", "is-due"]];
  byId("tally").replaceChildren(...tally.filter(([count, , state]) => count || !state).map(([count, label, state]) => {
    const item = node("li", null, state);
    item.append(node("strong", String(count)), (count === 1 ? label : label + "s") + (state ? " due" : ""));
    return item;
  }));
  byId("due-note").hidden = !due.length;
  byId("due-note").textContent = "Due for review: " + due.join(", ");
  showCourse(history.course, displayedTrack === track, goals.length > 0);
  fillSummaries(history.abilities, day, date, profile?.interaction_preferences.practice_focus, displayedTrack === track);
  showVocabulary(history.vocabulary || [], date, track);
  showProfile(profile, name, history.course?.available || []);
  showLessons(sessions, date, displayedTrack === track);
  displayedTrack = track;
  byId("content").hidden = false;
}

function status(label, state) {
  const el = byId("status");
  if (el.textContent !== label) el.textContent = label;
  el.dataset.state = state;
}

async function refresh() {
  clearTimeout(timer);
  if (request) request.abort();
  const current = new AbortController();
  request = current;
  try {
    const url = "/api/progress" + (picker.value ? "?language=" + encodeURIComponent(picker.value) : "");
    const headers = etag ? { "If-None-Match": etag } : {};
    const response = await fetch(url, { headers, cache: "no-store", signal: current.signal });
    if (response.status !== 304) {
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "The learner records could not be read.");
      if (current !== request) return;
      render(data);
      etag = response.headers.get("ETag") || "";
    }
    byId("notice").hidden = true;
    status("Live updates", "ready");
  } catch (error) {
    if (current !== request || current.signal.aborted) return;
    status("Updates paused", "error");
    byId("notice").textContent = "Couldn’t refresh the learner records. " + error.message + " Retrying automatically.";
    byId("notice").hidden = false;
  } finally {
    if (current === request) {
      request = undefined;
      if (!document.hidden) timer = setTimeout(refresh, 3000);
    }
  }
}

byId("preview-toggle").addEventListener("click", event => {
  const list = byId("timeline");
  list.hidden = !list.hidden;
  event.currentTarget.setAttribute("aria-expanded", String(!list.hidden));
  event.currentTarget.textContent = list.hidden ? "Explore milestones" : "Hide milestones";
});
picker.addEventListener("change", () => {
  etag = "";
  byId("content").hidden = true;
  byId("goal").hidden = true;
  byId("title").textContent = picker.value ? languageNames.of(picker.value) : "Your progress";
  status("Loading", "loading");
  refresh();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) clearTimeout(timer);
  else refresh();
});
refresh();
