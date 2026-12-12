import unittest
from dataman import logic


def sample_data():
    return {
        "practice_sets": [{"id": "S1", "name": "Starter Set", "problem_ids": ["P1"]}],
        "problems": [{"id": "P1", "question": "7 x 8", "answer": 56}],
        "sessions": [],
        "attempts": []
    }


class TestDataManLogic(unittest.TestCase):
    def test_practice_set_rejects_eleventh_problem(self):
        data = sample_data()
        for number in range(2, 11):
            logic.add_problem(data, "S1", f"P{number}", f"{number} + 1", number + 1)
        with self.assertRaises(ValueError):
            logic.add_problem(data, "S1", "P11", "11 + 1", 12)
        self.assertEqual(len(data["practice_sets"][0]["problem_ids"]), 10)

    def test_curator_report_identifies_two_misses(self):
        data = sample_data()
        logic.add_problem(data, "S1", "P2", "9 x 4", 36)
        session_id = logic.start_session(data, "Maya", "S1")
        logic.record_attempt(data, session_id, "P1", 1, 56)
        logic.record_attempt(data, session_id, "P2", 1, 30)
        logic.record_attempt(data, session_id, "P2", 2, 35)
        report = logic.get_curator_report(data, session_id)
        self.assertEqual(
            [item["problem_id"] for item in report["first_try_successes"]], ["P1"]
        )
        self.assertEqual(
            [item["problem_id"] for item in report["missed_problems"]], ["P2"]
        )

    def test_second_attempt_can_be_correct(self):
        data = sample_data()
        session_id = logic.start_session(data, "Jordan", "S1")
        logic.record_attempt(data, session_id, "P1", 1, 55)
        logic.record_attempt(data, session_id, "P1", 2, 56)
        report = logic.get_curator_report(data, session_id)
        self.assertEqual(len(report["second_try_successes"]), 1)
        self.assertEqual(len(report["missed_problems"]), 0)

    def test_attempt_two_requires_attempt_one(self):
        data = sample_data()
        session_id = logic.start_session(data, "Jordan", "S1")
        with self.assertRaises(ValueError):
            logic.record_attempt(data, session_id, "P1", 2, 56)

    def test_attempt_two_is_rejected_after_correct_first_attempt(self):
        data = sample_data()
        session_id = logic.start_session(data, "Jordan", "S1")
        logic.record_attempt(data, session_id, "P1", 1, 56)
        with self.assertRaises(ValueError):
            logic.record_attempt(data, session_id, "P1", 2, 56)


if __name__ == "__main__":
    unittest.main()
