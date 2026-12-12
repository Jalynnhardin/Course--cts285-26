"""Flask web interface for the DataMan Memory Bank prototype.

The business rules remain in dataman/logic.py and JSON persistence remains
in dataman/store.py. This file handles web requests and page presentation.

Run with: python -m flask --app app run --debug --host=0.0.0.0
"""
from flask import Flask, flash, redirect, render_template, request, url_for

from dataman import logic, store

app = Flask(__name__)
app.secret_key = "development-key-change-before-deployment"


def load_current_data():
    """Load the latest saved data for each request."""
    return store.load_data()


def get_pending_problem(data, session_id):
    """Return the next problem that still needs an answer, or None."""
    session = next(
        (item for item in data["sessions"] if item["id"] == session_id), None
    )
    if session is None:
        return None

    problems = logic.get_set_problems(data, session["practice_set_id"])
    for problem in problems:
        attempts = [
            item for item in data["attempts"]
            if item["session_id"] == session_id
            and item["problem_id"] == problem["id"]
        ]
        if not attempts:
            return problem
        attempts.sort(key=lambda item: item["try_number"])
        if len(attempts) == 1 and not attempts[0]["correct"]:
            return problem
    return None


@app.route("/")
def home():
    """Show the web menu."""
    return render_template("home.html")


@app.route("/sets", methods=["GET", "POST"])
def practice_sets():
    """Create practice sets and list the existing sets."""
    data = load_current_data()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        try:
            item = logic.create_practice_set(data, name)
            store.save_data(data)
            flash(f"Created practice set {item['id']}: {item['name']}")
        except ValueError as error:
            flash(str(error))
        return redirect(url_for("practice_sets"))
    return render_template("sets.html", practice_sets=data["practice_sets"])


@app.route("/bank", methods=["GET", "POST"])
def bank():
    """Add a problem to a selected practice set."""
    data = load_current_data()
    if request.method == "POST":
        set_id = request.form.get("set_id", "").strip()
        problem_id = request.form.get("problem_id", "").strip().upper()
        question = request.form.get("question", "").strip()
        answer_text = request.form.get("answer", "").strip()
        try:
            answer = int(answer_text)
            logic.add_problem(data, set_id, problem_id, question, answer)
            store.save_data(data)
            flash(f"Problem {problem_id} added to {set_id}.")
        except ValueError as error:
            flash(f"Could not add problem: {error}")
        except KeyError as error:
            flash(f"Could not add problem: {error.args[0]}")
        return redirect(url_for("bank"))

    sets_with_problems = []
    for item in data["practice_sets"]:
        sets_with_problems.append({
            "set": item,
            "problems": logic.get_set_problems(data, item["id"])
        })
    return render_template("bank.html", practice_sets=sets_with_problems)


@app.route("/practice", methods=["GET", "POST"])
def practice_start():
    """Show the learner form and start a saved practice session."""
    data = load_current_data()
    if request.method == "POST":
        learner = request.form.get("learner", "").strip()
        set_id = request.form.get("set_id", "").strip()
        try:
            problems = logic.get_set_problems(data, set_id)
            if not problems:
                flash("This practice set has no problems yet.")
            elif not learner:
                flash("Learner name cannot be blank.")
            else:
                session_id = logic.start_session(data, learner, set_id)
                store.save_data(data)
                return redirect(url_for("practice_session", session_id=session_id))
        except KeyError:
            flash("Practice set not found.")
        return redirect(url_for("practice_start"))
    return render_template("practice_start.html", practice_sets=data["practice_sets"])


@app.route("/practice/<session_id>", methods=["GET", "POST"])
def practice_session(session_id):
    """Record one answer per POST and show the next problem."""
    data = load_current_data()
    session = next(
        (item for item in data["sessions"] if item["id"] == session_id), None
    )
    if session is None:
        flash("Practice session not found.")
        return redirect(url_for("practice_start"))

    if request.method == "POST":
        problem = get_pending_problem(data, session_id)
        answer_text = request.form.get("answer", "").strip()
        try:
            if session.get("status") == "completed" or problem is None:
                flash("This practice session is already complete.")
            else:
                answer = int(answer_text)
                attempts = [
                    item for item in data["attempts"]
                    if item["session_id"] == session_id
                    and item["problem_id"] == problem["id"]
                ]
                try_number = len(attempts) + 1
                outcome = logic.record_attempt(
                    data, session_id, problem["id"], try_number, answer
                )
                store.save_data(data)
                if outcome["correct"]:
                    flash("Correct!")
                elif try_number == 1:
                    flash("Not quite. Try once more. The correct answer is still hidden.")
                else:
                    flash(f"Two incorrect attempts. The correct answer is {problem['answer']}.")

                if get_pending_problem(data, session_id) is None:
                    summary = logic.finish_session(data, session_id)
                    store.save_data(data)
                    flash(
                        "Practice complete. "
                        f"First try: {summary['first_try_correct']}; "
                        f"second try: {summary['second_try_correct']}; "
                        f"missed: {summary['missed']}."
                    )
        except ValueError as error:
            if answer_text:
                flash(f"Please enter a whole number. {error}")
            else:
                flash("Please enter a whole number.")
        return redirect(url_for("practice_session", session_id=session_id))

    problem = get_pending_problem(data, session_id)
    return render_template(
        "practice.html", session=session, problem=problem,
        report_url=url_for("curator_report_detail", session_id=session_id)
    )


@app.route("/report", methods=["GET", "POST"])
def report():
    """List sessions and let a curator choose a report."""
    data = load_current_data()
    if request.method == "POST":
        session_id = request.form.get("session_id", "").strip()
        return redirect(url_for("curator_report_detail", session_id=session_id))
    return render_template("report_list.html", sessions=data["sessions"])


@app.route("/report/<session_id>")
def curator_report_detail(session_id):
    """Display the existing business-logic curator report."""
    data = load_current_data()
    try:
        report_data = logic.get_curator_report(data, session_id)
    except KeyError:
        flash("Session not found.")
        return redirect(url_for("report"))
    return render_template("report.html", report=report_data, session_id=session_id)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
