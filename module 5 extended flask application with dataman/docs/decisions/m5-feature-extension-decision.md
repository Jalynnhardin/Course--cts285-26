# Module 5 Feature Extension Decision

## Selected feature and backlog connection

- **Backlog candidate:** US-05 — Display Answer Checker session results
- **Backlog requirement:** FR-3
- **Backlog acceptance criterion:** After a documented 10-problem Answer Checker session is complete, display the number of correct answers and the number of problems attempted.
- **Feature implemented in this prototype:** Display those two totals when a 10-problem Memory Bank practice session is complete.

## Evidence and traceability question

The revised DataMan backlog names an **Answer Checker** session for US-05 / FR-3. The current Flask product slice, however, is the **Memory Bank** workflow. The DataMan manual's Memory Bank operating notes (PDF page 23; printed page 21) say that after all stored problems have been answered, DataMan displays the number of right answers, the number of problems tried, and the time taken. This is direct support for displaying the two totals in the current Memory Bank workflow.

The manual therefore supports the feature's behavior in Memory Bank, but it does not by itself prove that the backlog's FR-3 Answer Checker wording and the Memory Bank workflow are interchangeable. This prototype records that mismatch as a **source/traceability ambiguity** instead of silently treating the two activity names as identical.

## Question tested

Can the existing Memory Bank session state support the two score totals without introducing another storage format or placing calculation rules in Flask routes?

## Implementation and responsibility changes

- **Flask/interface (`m5-flask-app/app.py`):** The learner practice route and curator report route call the summary function and pass the result to the templates. Routes coordinate requests and responses; they do not calculate totals.
- **Business logic (`m5-flask-app/business_logic.py`):** Added `get_session_results(session)`. It counts problem states marked `correct` and counts distinct problem IDs in the attempt history. A retry therefore does not count as a second problem attempted.
- **State/data (`m5-flask-app/data_store.py`):** No new fields or storage mechanism were added. The summary is derived from the existing `problem_states` and `attempts` saved in the session JSON.
- **Interface (`templates/practice.html`, `templates/curator.html`):** The completed learner session and curator report display both totals.

## Test evidence

- `tests/test_business_logic.py::test_session_results_count_correct_and_attempted_problems` verifies that a problem answered correctly after a retry counts once as correct and that retries do not inflate the distinct-problem count.
- `tests/test_business_logic.py::test_two_wrong_answers_record_missed_problem_for_curator` verifies the existing two-wrong-answer behavior and curator retrieval still work.
- `tests/test_flask_app.py::test_ten_problem_session_displays_results` exercises a complete 10-problem Flask session and checks that both result labels appear.
- `tests/test_flask_app.py::test_complete_learner_path_and_curator_retrieval` checks the learner path and confirms that the curator report still retrieves the missed problem and displays session totals.

**Execution status in the preparation environment:** All five business-logic tests passed during this preparation run. The Flask test module could not be run here because Flask is not installed and this environment could not reach the package index. Run `python -m pip install -r requirements.txt` and then `python -m unittest discover -s tests -v` in Codespaces. Do not report the Flask tests as passed until that command succeeds there.

## Evaluation and decision

The existing Memory Bank session state is sufficient to calculate the two requested totals. Keeping the calculation in `business_logic.py` preserves separation of concerns, while the existing JSON data remains the source of truth. Counting distinct problem IDs avoids treating a retry as another problem.

- **Kept:** Memory Bank practice-set workflow, JSON storage, attempt history, two-attempt rule, and curator missed-problem retrieval.
- **Added:** A reusable session-summary function and display of correct-answer and attempted-problem totals after completion.
- **Not implemented:** The manual's third Memory Bank score field (elapsed timer ticks). It is outside the two-total US-05 candidate acceptance criterion and would need a separate scope decision.
- **Deferred:** Authentication, cross-user progress retrieval, and long-term retention.

## Next product-owner / instructor question

Should the two result totals be accepted as the Memory Bank implementation of the session-results feature, with FR-3 / US-05 revised to name Memory Bank, or does the course expect a separate Answer Checker session flow? Until this is confirmed, describe the code as a Memory Bank results extension connected to US-05, not as proof that the Answer Checker wording has been fully satisfied.
