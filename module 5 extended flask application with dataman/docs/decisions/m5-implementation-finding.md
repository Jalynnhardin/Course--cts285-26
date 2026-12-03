# Module 5 Implementation Finding

## Product slice and traceability

This Flask implementation carries forward the Module 4 Memory Bank and Curator Retrieval slice. The relevant acceptance criteria are:

1. A curator can create a practice set containing up to 10 problems, and an 11th problem is rejected.
2. A learner may make up to two attempts on a problem. A correct first attempt ends attempts for that problem.
3. After practice, a curator can retrieve the specific problems the learner missed, supported by individual attempt records.

## Implementation evidence

- `app.py` contains the Flask routes for creating a set, starting a learner session, submitting an answer, and viewing curator results.
- `business_logic.py` contains the 10-problem limit, two-attempt rule, and missed-problem retrieval without importing Flask.
- `data_store.py` reads and writes practice sets, sessions, and attempt records to `data/dataman.json`.
- `tests/test_business_logic.py` checks the 10-problem boundary, rejection of 11 problems, first-try success, and retrieval after two incorrect answers.
- `tests/test_flask_app.py` exercises the HTTP path from creating a practice set through learner answers and curator retrieval, and checks rejection of an 11-problem set.

## Finding

The implementation structure supports keeping request handling separate from product rules: the Flask routes pass submitted values to functions in `business_logic.py`, then save returned state through `data_store.py`. The attempt record stores the problem ID, learner answer, try number, correctness, and session ID, so the curator view can identify the specific missed problem rather than relying only on a final score.

The JSON file is more durable than process-only memory because saved state can be loaded again after the Flask process restarts. It remains a deliberately limited single-file store; simultaneous writes, multiple application instances, authentication, and production data integrity are not addressed in this prototype.

## Test status and interpretation

The automated tests are included as executable evidence. Run them in the Codespace with `python -m unittest discover -s tests -v` and preserve the terminal output or screenshot in the repository if requested. The Flask test client verifies the route/request-response path, but it does not replace opening the forwarded Codespaces port and manually checking the browser workflow.

Before submission, record the actual Codespaces test date and result here:

- Codespaces browser run: **[complete after running]**
- Automated test command/result: **[paste actual result after running]**

Do not mark the browser run as passed until it has been performed in Codespaces.

## Next design question

For the next module, determine whether JSON file storage remains adequate when multiple learners or simultaneous sessions update progress. If not, define the database records and relationships needed to preserve practice sets, problem membership, sessions, attempts, and results.
