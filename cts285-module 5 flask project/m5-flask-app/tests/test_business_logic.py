import unittest

from business_logic import (
    create_practice_set,
    get_missed_problems,
    start_session,
    submit_answer,
)


class BusinessLogicTests(unittest.TestCase):
    def setUp(self):
        self.practice_set = create_practice_set(
            "Basics", [("6 x 7", "42"), ("9 x 4", "36")]
        )
        self.session = start_session(self.practice_set, "Learner")

    # Acceptance criterion: a practice set may contain up to 10 problems.
    def test_practice_set_allows_ten_problems(self):
        result = create_practice_set("Ten", [(f"Q{i}", str(i)) for i in range(10)])
        self.assertEqual(len(result["problems"]), 10)

    # Acceptance criterion: an 11th problem must be rejected.
    def test_practice_set_rejects_eleven_problems(self):
        with self.assertRaises(ValueError):
            create_practice_set("Too many", [(f"Q{i}", str(i)) for i in range(11)])

    # Acceptance criterion: a correct first try completes the problem immediately.
    def test_first_correct_answer_completes_problem_without_second_try(self):
        problem = self.practice_set["problems"][0]
        updated, outcome = submit_answer(self.session, problem, "42")
        self.assertTrue(outcome["correct"])
        self.assertEqual(updated["problem_states"][problem["id"]]["status"], "correct")
        with self.assertRaises(ValueError):
            submit_answer(updated, problem, "42")

    # Acceptance criterion: two misses are recorded and retrievable by the curator.
    def test_two_wrong_answers_record_missed_problem_for_curator(self):
        problem = self.practice_set["problems"][0]
        first, first_outcome = submit_answer(self.session, problem, "40")
        self.assertTrue(first_outcome["allow_retry"])
        second, second_outcome = submit_answer(first, problem, "41")
        self.assertTrue(second_outcome["reveal_answer"])
        self.assertEqual(len(second["attempts"]), 2)
        missed = get_missed_problems(second, self.practice_set)
        self.assertEqual([item["id"] for item in missed], [problem["id"]])


if __name__ == "__main__":
    unittest.main()
