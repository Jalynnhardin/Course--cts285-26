"""Reusable DataMan practice-set and two-attempt rules.

This module has no Flask imports. It can be tested or reused outside web routes.
"""
from uuid import uuid4


# These constants define the product rules in one place.
MAX_PROBLEMS = 10
MAX_ATTEMPTS = 2


def create_practice_set(title, problem_rows):
    """Create a validated practice set from (prompt, answer) pairs."""
    clean_title = (title or "").strip()
    if not clean_title:
        raise ValueError("Enter a name for the practice set.")

    # Ignore blank rows so an empty line does not count as a problem.
    rows = [(str(prompt).strip(), str(answer).strip())
            for prompt, answer in problem_rows
            if str(prompt).strip() and str(answer).strip()]

    if not rows:
        raise ValueError("Add at least one problem and answer.")
    if len(rows) > MAX_PROBLEMS:
        raise ValueError("A practice set can contain no more than 10 problems.")

    # Give the set and each problem an ID so sessions can refer to them.
    problems = [
        {"id": uuid4().hex[:8], "prompt": prompt, "answer": answer}
        for prompt, answer in rows
    ]
    return {
        "id": uuid4().hex,
        "title": clean_title,
        "problems": problems,
    }


def start_session(practice_set, learner_name):
    """Create learner progress separately from the reusable practice set."""
    name = (learner_name or "").strip()
    if not name:
        raise ValueError("Enter the learner's name.")

    # Each problem starts with zero attempts and a pending status.
    return {
        "id": uuid4().hex,
        "practice_set_id": practice_set["id"],
        "practice_set_title": practice_set["title"],
        "learner_name": name,
        "problem_states": {
            problem["id"]: {"status": "pending", "try_number": 0}
            for problem in practice_set["problems"]
        },
        "attempts": [],
        "completed": False,
    }


def submit_answer(session, problem, submitted_answer):
    """Apply the two-attempt rule and return an updated session and outcome."""
    if session["completed"]:
        raise ValueError("This practice session is already complete.")

    problem_id = problem["id"]
    state = session["problem_states"].get(problem_id)
    if state is None:
        raise ValueError("That problem is not part of this practice session.")
    if state["status"] in ("correct", "missed"):
        raise ValueError("This problem has no attempts remaining.")

    # Copy nested state before changing it, so the original session is unchanged.
    next_session = {
        **session,
        "problem_states": {
            key: dict(value) for key, value in session["problem_states"].items()
        },
        "attempts": list(session["attempts"]),
    }
    next_state = next_session["problem_states"][problem_id]
    try_number = next_state["try_number"] + 1

    # Compare answers as text without treating uppercase/lowercase as different.
    correct = str(submitted_answer).strip().casefold() == str(
        problem["answer"]
    ).strip().casefold()

    # Save one record for every try so the curator can review the history.
    next_session["attempts"].append({
        "problem_id": problem_id,
        "problem_prompt": problem["prompt"],
        "try_number": try_number,
        "learner_answer": str(submitted_answer).strip(),
        "correct": correct,
        "session_id": session["id"],
    })

    next_state["try_number"] = try_number
    if correct:
        # A correct answer completes this problem immediately.
        next_state["status"] = "correct"
        message = "Correct. This problem is complete."
    elif try_number < MAX_ATTEMPTS:
        # After the first wrong answer, the learner may try once more.
        next_state["status"] = "retry"
        message = "Not quite. You have one more try."
    else:
        # After the second wrong answer, mark it missed and reveal the answer.
        next_state["status"] = "missed"
        message = f"The correct answer is {problem['answer']}."

    # The session ends when every problem is either correct or missed.
    next_session["completed"] = all(
        item["status"] in ("correct", "missed")
        for item in next_session["problem_states"].values()
    )
    return next_session, {
        "message": message,
        "correct": correct,
        "try_number": try_number,
        "allow_retry": next_state["status"] == "retry",
        "reveal_answer": next_state["status"] == "missed",
        "session_complete": next_session["completed"],
    }


def get_missed_problems(session, practice_set):
    """Return the specific problems missed twice in this learner session."""
    # Use the saved problem status to find the IDs that were missed twice.
    missed_ids = {
        problem_id
        for problem_id, state in session["problem_states"].items()
        if state["status"] == "missed"
    }

    # Return full problem details for those IDs, not just a final score.
    return [
        {"id": problem["id"], "prompt": problem["prompt"], "answer": problem["answer"]}
        for problem in practice_set["problems"]
        if problem["id"] in missed_ids
    ]


def get_session_results(session):
    """Return the correct-answer and attempted-problem totals for a session."""
    correct_answers = sum(
        1 for state in session["problem_states"].values()
        if state["status"] == "correct"
    )
    attempted_problem_ids = {
        attempt["problem_id"] for attempt in session["attempts"]
    }
    return {
        "correct_answers": correct_answers,
        "problems_attempted": len(attempted_problem_ids),
    }
