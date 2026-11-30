const languageNames = { es: "Spanish", fr: "French" };
const abilities = {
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

function node(tag, value, className) {
  const el = document.createElement(tag);
  if (value != null) el.textContent = value;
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

function describeObservation(obs) {
  const item = node("div", null, "entry");
  item.append(node("h3", titleFor(obs)), node("p", [bases[obs.evidence_basis], resultFor(obs)].join(" · "), "meta"));
  item.append(node("p", obs.evidence));
  if (obs.teaching_support.length) {
    const descriptions = obs.teaching_support.map(s => supports[s] || s.replace(/^other: /, ""));
    item.append(node("p", "Help used · " + descriptions.join(", "), "support"));
  }
  if (obs.interaction_conditions.length) {
    item.append(node("p", obs.interaction_conditions.join(" · "), "support"));
  }
  return item;
}

function addSummaryItem(list, event, day) {
  const obs = event.observation;
  const item = node("li");
  const description = describeObservation(obs);
  const nextStep = obs.review_on ? "Try again " + day(obs.review_on) : "Next practice";
  description.append(node("p", nextStep + " · " + obs.next_action, "helper"));
  item.append(description);
  list.append(item);
}

function fillSummaries(rows, day) {
  const strengths = byId("strengths");
  const focus = byId("focus");
  strengths.replaceChildren();
  focus.replaceChildren();
  const entries = rows.flatMap(row => [row.latest, row.latest_uncertain]).filter(Boolean);
  entries.sort((a, b) => Date.parse(b.observed_at) - Date.parse(a.observed_at));
  for (const event of entries) {
    const obs = event.observation;
    if (obs.evidence_basis === "self_report") continue;
    const achieved = obs.result === "achieved" && obs.evidence_quality === "interpretable";
    addSummaryItem(achieved && !obs.teaching_support.length ? strengths : focus, event, day);
  }
  if (!strengths.children.length) strengths.append(node("li", "Skills you use successfully without a recorded hint will appear here.", "empty"));
  if (!focus.children.length) focus.append(node("li", "When a lesson records a useful cue or something to try again, you’ll see it here.", "empty"));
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
    detail.open = sameTrack && oldDetails.length ? expanded.has(record.session_id) : !lessons.children.length;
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

function render(history) {
  const { profile, sessions, recent_next_activity: nextActivity } = history;
  const track = picker.value || history.active_language || "";
  const name = languageNames[track];
  const day = value => new Intl.DateTimeFormat(undefined, {
    day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
  }).format(new Date(value + "T12:00:00Z"));
  const date = value => new Intl.DateTimeFormat(undefined, {
    day: "numeric", month: "short", year: "numeric", timeZone: profile?.time_zone || "UTC",
  }).format(new Date(value));
  const title = name ? name + " progress" : "Your progress";
  document.title = title + " · Parlo";
  byId("title").textContent = title;
  const goals = profile?.goals || [];
  byId("goal").hidden = !goals.length;
  byId("goal").textContent = "Working towards · " + goals.join(" · ");
  const activeName = languageNames[history.active_language];
  picker.options[0].textContent = activeName ? "Current · " + activeName : "Current language";
  byId("next").textContent = nextActivity || (goals.length
    ? "Start a conversation about your goal." : "Choose something you’d like to do" + (name ? " in " + name : " in French or Spanish") + ".");
  const openLesson = sessions.find(({ record }) => record.session_status === "in_progress");
  byId("open-lesson").hidden = !openLesson;
  if (openLesson) {
    byId("open-lesson").textContent = "Unfinished lesson · " + date(openLesson.record.observed_at) + ". Ask Parlo to pick up here.";
  }
  const visits = sessions.filter(({ record }) => !amendmentOnly(record));
  const stats = [
    [visits.length === 1 ? "lesson recorded" : "lessons recorded", visits.length],
    [history.abilities.length === 1 ? "ability observed" : "abilities observed", history.abilities.length],
  ];
  const counts = byId("counts");
  counts.replaceChildren();
  for (const [label, value] of stats) {
    const pair = node("div");
    pair.append(node("dt", label), node("dd", value));
    counts.append(pair);
  }
  fillSummaries(history.abilities, day);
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

picker.addEventListener("change", () => {
  etag = "";
  byId("content").hidden = true;
  byId("goal").hidden = true;
  byId("title").textContent = (languageNames[picker.value] || "Your") + " progress";
  status("Loading", "loading");
  refresh();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) clearTimeout(timer);
  else refresh();
});
refresh();
