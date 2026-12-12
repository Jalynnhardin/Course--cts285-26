import tempfile
import unittest
from pathlib import Path
from dataman import store


class TestDataStore(unittest.TestCase):
    def test_saved_attempt_is_available_after_reload(self):
        original_path = store.DATA_FILE
        try:
            with tempfile.TemporaryDirectory() as folder:
                store.DATA_FILE = Path(folder) / "test_dataman.json"
                data = store.empty_data()
                data["practice_sets"].append(
                    {"id": "S1", "name": "Test Set", "problem_ids": ["P1"]}
                )
                data["problems"].append(
                    {"id": "P1", "question": "7 x 8", "answer": 56}
                )
                data["sessions"].append(
                    {"id": "R1", "learner": "Jordan",
                     "practice_set_id": "S1", "status": "in progress"}
                )
                data["attempts"].append(
                    {"session_id": "R1", "problem_id": "P1",
                     "try_number": 1, "learner_answer": 55, "correct": False}
                )
                store.save_data(data)
                reloaded = store.load_data()
                self.assertEqual(reloaded["attempts"][0]["try_number"], 1)
                self.assertEqual(reloaded["attempts"][0]["learner_answer"], 55)
                self.assertEqual(reloaded["sessions"][0]["status"], "in progress")
        finally:
            store.DATA_FILE = original_path


if __name__ == "__main__":
    unittest.main()
