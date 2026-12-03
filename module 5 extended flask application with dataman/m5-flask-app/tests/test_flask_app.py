import tempfile
import unittest
from pathlib import Path

from app import create_app


class FlaskPathTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        data_file = Path(self.temp_dir.name) / "test-data.json"
        self.app = create_app(data_file)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    # Exercise the browser request path from set creation through curator retrieval.
    def test_complete_learner_path_and_curator_retrieval(self):
        response = self.client.post("/sets", data={
            "title": "Multiplication",
            "problems": "6 x 7|42\n9 x 4|36",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Multiplication", response.data)

        from data_store import load_data
        data = load_data(self.app.config["DATA_FILE"])
        set_id = next(iter(data["practice_sets"]))

        response = self.client.post(
            f"/sets/{set_id}/start",
            data={"learner_name": "Student"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"6 x 7", response.data)

        data = load_data(self.app.config["DATA_FILE"])
        session_id = next(iter(data["sessions"]))

        response = self.client.post(
            f"/sessions/{session_id}/answer",
            data={"problem_id": data["practice_sets"][set_id]["problems"][0]["id"],
                  "answer": "40"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"one more try", response.data)

        data = load_data(self.app.config["DATA_FILE"])
        first_problem_id = data["practice_sets"][set_id]["problems"][0]["id"]
        response = self.client.post(
            f"/sessions/{session_id}/answer",
            data={"problem_id": first_problem_id, "answer": "41"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"correct answer is 42", response.data)

        data = load_data(self.app.config["DATA_FILE"])
        second_problem_id = data["practice_sets"][set_id]["problems"][1]["id"]
        self.client.post(
            f"/sessions/{session_id}/answer",
            data={"problem_id": second_problem_id, "answer": "36"},
        )

        report = self.client.get(f"/curator/sessions/{session_id}")
        self.assertEqual(report.status_code, 200)
        self.assertIn(b"6 x 7", report.data)
        self.assertIn(b"Correct answers:", report.data)
        self.assertIn(b"<strong>1</strong>", report.data)
        self.assertIn(b"Problems attempted:", report.data)
        self.assertIn(b"<strong>2</strong>", report.data)

    # Check that the 10-problem rule is enforced through the Flask form route.
    def test_flask_rejects_an_eleventh_problem(self):
        problem_lines = "\n".join(f"Q{i}|{i}" for i in range(11))
        response = self.client.post(
            "/sets", data={"title": "Too many", "problems": problem_lines},
            follow_redirects=True,
        )
        self.assertIn(b"no more than 10", response.data)

    # US-05 / FR-3: a completed 10-problem session displays both required totals.
    def test_ten_problem_session_displays_results(self):
        problem_lines = "\n".join(f"Q{i}|{i}" for i in range(10))
        self.client.post("/sets", data={
            "title": "Ten Problem Review", "problems": problem_lines,
        })
        from data_store import load_data
        data = load_data(self.app.config["DATA_FILE"])
        set_id = next(iter(data["practice_sets"]))

        self.client.post(
            f"/sets/{set_id}/start",
            data={"learner_name": "Learner"},
        )
        data = load_data(self.app.config["DATA_FILE"])
        session_id = next(iter(data["sessions"]))
        problems = data["practice_sets"][set_id]["problems"]

        response = None
        for problem in problems:
            response = self.client.post(
                f"/sessions/{session_id}/answer",
                data={"problem_id": problem["id"], "answer": problem["answer"]},
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Correct answers:", response.data)
        self.assertIn(b"<strong>10</strong>", response.data)
        self.assertIn(b"Problems attempted:", response.data)


if __name__ == "__main__":
    unittest.main()
