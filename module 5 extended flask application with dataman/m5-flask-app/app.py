"""Flask routes coordinate HTTP requests; product rules live in business_logic."""
from pathlib import Path
from flask import Flask, flash, redirect, render_template, request, url_for

# Import reusable rules. These functions do not depend on Flask.
from business_logic import (
    create_practice_set,
    get_missed_problems,
    get_session_results,
    start_session,
    submit_answer,
)

# Import the functions that read and save the application's data.
from data_store import load_data, save_data


# Keep the JSON file in this project folder by default.
PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_FILE = PROJECT_DIR / "data" / "dataman.json"


def create_app(data_file=None):
    """Create the Flask app; accepting a file path makes routes easier to test."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "module-5-development-key"
    app.config["DATA_FILE"] = str(data_file or DEFAULT_DATA_FILE)

    # These small helpers keep file access out of the route logic.
    def read_store():
        return load_data(app.config["DATA_FILE"])

    def write_store(data):
        save_data(data, app.config["DATA_FILE"])

    # GET displays the home page and the practice sets already saved.
    @app.route("/", methods=["GET"])
    def index():
        data = read_store()
        practice_sets = list(data["practice_sets"].values())
        return render_template("index.html", practice_sets=practice_sets)

    # POST receives the curator's form and asks business logic to validate it.
    @app.route("/sets", methods=["POST"])
    def create_set():
        title = request.form.get("title", "")
        raw_problems = request.form.get("problems", "")
        problem_rows = []

        # Each non-empty line uses the format: question|answer.
        for line in raw_problems.splitlines():
            if "|" in line:
                prompt, answer = line.split("|", 1)
                if prompt.strip() and answer.strip():
                    problem_rows.append((prompt, answer))

        try:
            practice_set = create_practice_set(title, problem_rows)
        except ValueError as error:
            # Show validation feedback without saving invalid data.
            flash(str(error), "error")
            return redirect(url_for("index"))

        data = read_store()
        data["practice_sets"][practice_set["id"]] = practice_set
        write_store(data)
        flash("Practice set created.", "success")
        return redirect(url_for("index"))

    # Start a new learner session linked to the chosen practice set.
    @app.route("/sets/<set_id>/start", methods=["POST"])
    def begin_practice(set_id):
        data = read_store()
        practice_set = data["practice_sets"].get(set_id)
        if practice_set is None:
            return "Practice set not found.", 404

        try:
            session = start_session(practice_set, request.form.get("learner_name", ""))
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("index"))

        data["sessions"][session["id"]] = session
        write_store(data)
        return redirect(url_for("practice", session_id=session["id"]))

    # GET shows the next problem that still needs an answer.
    @app.route("/sessions/<session_id>", methods=["GET"])
    def practice(session_id):
        data = read_store()
        session = data["sessions"].get(session_id)
        if session is None:
            return "Practice session not found.", 404
        practice_set = data["practice_sets"].get(session["practice_set_id"])
        if practice_set is None:
            return "Practice set not found.", 404

        # Find the first problem that is pending or waiting for a retry.
        current_problem = next(
            (problem for problem in practice_set["problems"]
             if session["problem_states"][problem["id"]]["status"]
             in ("pending", "retry")),
            None,
        )
        results = get_session_results(session) if session["completed"] else None
        return render_template(
            "practice.html",
            session=session,
            practice_set=practice_set,
            current_problem=current_problem,
            results=results,
        )

    # POST passes the learner's answer to the reusable two-attempt rule.
    @app.route("/sessions/<session_id>/answer", methods=["POST"])
    def answer(session_id):
        data = read_store()
        session = data["sessions"].get(session_id)
        if session is None:
            return "Practice session not found.", 404
        practice_set = data["practice_sets"].get(session["practice_set_id"])
        problem_id = request.form.get("problem_id", "")

        # Only accept a problem that belongs to this practice set.
        problem = next(
            (item for item in practice_set["problems"] if item["id"] == problem_id),
            None,
        )
        if problem is None:
            return "Problem not found in this practice set.", 404

        try:
            updated_session, outcome = submit_answer(
                session, problem, request.form.get("answer", "")
            )
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("practice", session_id=session_id))

        # Save the updated session after business logic decides the outcome.
        data["sessions"][session_id] = updated_session
        write_store(data)

        # Display the next unfinished problem, or the completed-session message.
        next_problem = next(
            (item for item in practice_set["problems"]
             if updated_session["problem_states"][item["id"]]["status"]
             in ("pending", "retry")),
            None,
        )
        results = (
            get_session_results(updated_session)
            if updated_session["completed"] else None
        )
        return render_template(
            "practice.html",
            session=updated_session,
            practice_set=practice_set,
            current_problem=next_problem,
            outcome=outcome,
            results=results,
        )

    # Curator report uses saved attempt records to show which problems were missed.
    @app.route("/curator/sessions/<session_id>", methods=["GET"])
    def curator_report(session_id):
        data = read_store()
        session = data["sessions"].get(session_id)
        if session is None:
            return "Practice session not found.", 404
        practice_set = data["practice_sets"].get(session["practice_set_id"])
        if practice_set is None:
            return "Practice set not found.", 404

        missed = get_missed_problems(session, practice_set)
        results = get_session_results(session)
        return render_template(
            "curator.html",
            session=session,
            practice_set=practice_set,
            missed_problems=missed,
            results=results,
        )

    return app


# This app object is used when Flask starts the project from the command line.
app = create_app()

if __name__ == "__main__":
    # 0.0.0.0 allows the Codespaces forwarded port to reach the app.
    app.run(host="0.0.0.0", port=5000, debug=True)
