"""Reusable DataMan business rules. This module does not handle input or files."""

MAX_PROBLEMS_PER_SET = 10
MAX_ATTEMPTS = 2


def _next_id(records, prefix):
    numbers = []
    for record in records:
        value = record["id"]
        if value.startswith(prefix) and value[len(prefix):].isdigit():
            numbers.append(int(value[len(prefix):]))
    return f"{prefix}{max(numbers, default=0) + 1}"


def create_practice_set(data, name):
    name = name.strip()
    if not name:
        raise ValueError("Practice set name cannot be blank.")
    item = {
        "id": _next_id(data["practice_sets"], "S"),
        "name": name,
        "problem_ids": []
    }
    data["practice_sets"].append(item)
    return item


def find_practice_set(data, set_id):
    return next((item for item in data["practice_sets"] if item["id"] == set_id), None)


def add_problem(data, set_id, problem_id, question, answer):
    practice_set = find_practice_set(data, set_id)
    if practice_set is None:
        raise KeyError("Practice set not found.")
    if len(practice_set["problem_ids"]) >= MAX_PROBLEMS_PER_SET:
        raise ValueError("A practice set cannot contain more than 10 problems.")
    if any(item["id"] == problem_id for item in data["problems"]):
        raise ValueError("Problem ID already exists.")
    if not question.strip():
        raise ValueError("Problem question cannot be blank.")
    if not isinstance(answer, int):
        raise ValueError("Answer must be a whole number.")

    problem = {"id": problem_id, "question": question.strip(), "answer": answer}
    data["problems"].append(problem)
    practice_set["problem_ids"].append(problem_id)
    return problem


def get_set_problems(data, set_id):
    practice_set = find_practice_set(data, set_id)
    if practice_set is None:
        raise KeyError("Practice set not found.")
    return [
        problem for problem in data["problems"]
        if problem["id"] in practice_set["problem_ids"]
    ]


def start_session(data, learner, set_id):
    if find_practice_set(data, set_id) is None:
        raise KeyError("Practice set not found.")
    session = {
        "id": _next_id(data["sessions"], "R"),
        "learner": learner.strip(),
        "practice_set_id": set_id,
        "status": "in progress"
    }
    if not session["learner"]:
        raise ValueError("Learner name cannot be blank.")
    data["sessions"].append(session)
    return session["id"]


def record_attempt(data, session_id, problem_id, try_number, learner_answer):
    session = next((item for item in data["sessions"] if item["id"] == session_id), None)
    problem = next((item for item in data["problems"] if item["id"] == problem_id), None)
    if session is None or problem is None:
        raise KeyError("Session or problem not found.")
    if try_number not in (1, 2):
        raise ValueError("Attempt number must be 1 or 2.")
    if problem_id not in find_practice_set(data, session["practice_set_id"])["problem_ids"]:
        raise ValueError("Problem does not belong to this practice set.")
    if any(
        item["session_id"] == session_id and item["problem_id"] == problem_id
        and item["try_number"] == try_number
        for item in data["attempts"]
    ):
        raise ValueError("This attempt has already been recorded.")
    previous_attempt = next(
        (
            item for item in data["attempts"]
            if item["session_id"] == session_id
            and item["problem_id"] == problem_id
            and item["try_number"] == 1
        ),
        None,
    )
    if try_number == 2 and previous_attempt is None:
        raise ValueError("Attempt 1 must be recorded before attempt 2.")
    if try_number == 2 and previous_attempt["correct"]:
        raise ValueError("Attempt 2 is not allowed after a correct first attempt.")

    attempt = {
        "session_id": session_id,
        "problem_id": problem_id,
        "try_number": try_number,
        "learner_answer": learner_answer,
        "correct": learner_answer == problem["answer"]
    }
    data["attempts"].append(attempt)
    return attempt


def finish_session(data, session_id):
    session = next((item for item in data["sessions"] if item["id"] == session_id), None)
    if session is None:
        raise KeyError("Session not found.")
    report = get_curator_report(data, session_id)
    session["status"] = "completed"
    session["first_try_correct"] = len(report["first_try_successes"])
    session["second_try_correct"] = len(report["second_try_successes"])
    session["missed"] = len(report["missed_problems"])
    return {
        "first_try_correct": session["first_try_correct"],
        "second_try_correct": session["second_try_correct"],
        "missed": session["missed"]
    }


def get_curator_report(data, session_id):
    session = next((item for item in data["sessions"] if item["id"] == session_id), None)
    if session is None:
        raise KeyError("Session not found.")
    problems = get_set_problems(data, session["practice_set_id"])
    report = {
        "learner": session["learner"],
        "practice_set_id": session["practice_set_id"],
        "first_try_successes": [],
        "second_try_successes": [],
        "missed_problems": []
    }

    for problem in problems:
        attempts = sorted(
            [
                item for item in data["attempts"]
                if item["session_id"] == session_id and item["problem_id"] == problem["id"]
            ],
            key=lambda item: item["try_number"]
        )
        if not attempts:
            continue
        if attempts[0]["correct"]:
            report["first_try_successes"].append(
                {"problem_id": problem["id"], "question": problem["question"]}
            )
        elif len(attempts) >= 2 and attempts[1]["correct"]:
            report["second_try_successes"].append(
                {"problem_id": problem["id"], "question": problem["question"]}
            )
        elif len(attempts) >= 2 and not attempts[1]["correct"]:
            report["missed_problems"].append(
                {"problem_id": problem["id"], "question": problem["question"]}
            )
    return report
