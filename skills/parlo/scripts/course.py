"""Shared outing milestones, projected from the selected language's corrected evidence."""
# A milestone is demonstrated by an unaided probe in a situation that differs from an earlier attempt.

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
    mode = "preview"
    if selected == "outing":
        mode = "selected"
    elif selected is None and any(task == "arrange_plan" for task, _ in abilities):
        mode = "suggested"

    milestones = []
    for lesson, title, description, alternatives in OUTING:
        status, detail = milestone_result(alternatives, abilities)
        milestones.append({
            "title": title, "description": description, "status": status, "detail": detail,
            "lesson_path": f"lessons/outing/{lesson}.md",
        })

    next_index = None
    if mode != "preview":
        for wanted in ("practised", "upcoming"):
            next_index = next((i for i, step in enumerate(milestones) if step["status"] == wanted), None)
            if next_index is not None:
                break
    return {"title": "Arrange an outing", "mode": mode, "milestones": milestones, "next_index": next_index}
