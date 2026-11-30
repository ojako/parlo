"""Shared course milestones, projected from the selected language's corrected evidence."""
# A milestone is demonstrated by an unaided probe in a situation that differs from an earlier attempt.
# Each milestone is (lesson file stem, title, description, {task: abilities}); a second task is an alternative route.

OUTING = (
    ("suggest-a-time", "Say when you can go", "Suggest a time that works for you.",
     {"arrange_plan": ("propose_time",)}),
    ("find-a-detail", "Find out one thing you need", "Ask about a time or price and use the answer.", {
        "obtain_details": ("ask_for_detail", "identify_detail"),
        "check_exception": ("formulate_exception_question", "identify_exception_time"),
        "explore_venue": ("ask_for_detail", "identify_detail"),  # Earlier venue lessons.
    }),
    ("change-the-plan", "Handle a change", "Agree on another plan when your friend’s schedule changes.",
     {"arrange_plan": ("agree_new_time",)}),
    ("put-it-together", "Put it together", "Find out a venue detail and use it to settle a plan with your friend.",
     {"arrange_outing": ("coordinate_outing",)}),
)

EATING_OUT = (
    ("order-what-you-want", "Order what you’d like", "Tell the server what to bring you.",
     {"request_something": ("make_request",)}),
    ("ask-before-you-choose", "Ask before you choose", "Find out a price, an ingredient or a wait and use the answer.",
     {"obtain_details": ("ask_for_detail", "identify_detail")}),
    ("handle-a-substitute", "Handle a substitute", "Settle what happens when your choice isn’t available.",
     {"request_something": ("respond_to_offer",)}),
    ("put-it-together", "Put it together", "Ask what you need to know and order something that fits your constraint.",
     {"order_meal": ("complete_order",)}),
)

# Lessons live in lessons/<course id>/. The first course is the preview for a learner with no evidence.
COURSES = {
    "outing": ("Arrange an outing", OUTING),
    "eating-out": ("Eat out", EATING_OUT),
}

BASIS = {
    "typed_answer": "a written exchange",
    "live_audio": "a voice exchange",
    "transcript": "a transcript",
    "multimodal": "a mixed-mode exchange",
}


def successful_check(obs):
    return (
        obs["attempt"] in ("immediate_probe", "delayed_probe")
        and obs["context"] == "changed_instance"
        and obs["evidence_quality"] == "interpretable"
        and obs["result"] == "achieved"
        and not obs["teaching_support"]
        and obs["evidence_basis"] in BASIS
    )


def milestone_result(routes, abilities):
    """A route is one task and the abilities that jointly show its outcome."""
    sampled = []
    for task, required in routes.items():
        rows = [abilities[(task, skill)] for skill in required if (task, skill) in abilities]
        sampled.extend(rows)
        checks = [row["latest"]["observation"] for row in rows if row["latest"]]
        fresh = all(row["fresh_variant"] for row in rows)
        if len(checks) == len(required) and fresh and all(successful_check(obs) for obs in checks):
            modes = {BASIS[obs["evidence_basis"]] for obs in checks}
            detail = "Shown in " + (modes.pop() if len(modes) == 1 else "more than one format") + "."
            if any(row["latest_uncertain"] for row in rows):
                detail += " A later attempt needs a clearer check."
            return "demonstrated", detail

    if not sampled:
        return "upcoming", ""
    if any(row["latest_uncertain"] for row in sampled):
        return "practised", "Try again for a clearer check."
    if any(row["latest"]["observation"]["teaching_support"] for row in sampled):
        return "practised", "Practised with a hint or example."
    return "practised", "Try this in a fresh situation."


def course_view(history, summary):
    profile = history["profile"] or {}
    abilities = {(row["task_id"], row["ability_id"]): row for row in summary["abilities"]}
    selected = profile.get("interaction_preferences", {}).get("course")
    course, mode = next(iter(COURSES)), "preview"
    if selected in COURSES:
        course, mode = selected, "selected"
    elif selected is None:
        # Suggest the course with the most stops already tried; the earlier course wins a tie.
        tried = {name: sum(milestone_result(stop[3], abilities)[0] != "upcoming" for stop in stops)
                 for name, (_, stops) in COURSES.items()}
        started = max(tried, key=tried.get)
        if tried[started]:
            course, mode = started, "suggested"

    title, stops = COURSES[course]
    milestones = []
    for lesson, stop_title, description, alternatives in stops:
        status, detail = milestone_result(alternatives, abilities)
        milestones.append({
            "title": stop_title, "description": description, "status": status, "detail": detail,
            "lesson_path": f"lessons/{course}/{lesson}.md",
        })

    next_index = None
    if mode != "preview":
        for wanted in ("practised", "upcoming"):
            next_index = next((i for i, step in enumerate(milestones) if step["status"] == wanted), None)
            if next_index is not None:
                break
    return {
        "id": course, "title": title, "mode": mode, "milestones": milestones, "next_index": next_index,
        "available": [{
            "id": name, "title": entry[0], "stops": len(entry[1]),
            "demonstrated": sum(milestone_result(stop[3], abilities)[0] == "demonstrated" for stop in entry[1]),
        } for name, entry in COURSES.items()],
    }
