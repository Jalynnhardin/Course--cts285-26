# CTS-285 Module 5 — Minimal Flask Application

## Product slice carried forward
Memory Bank and Curator Retrieval: create a practice set of up to 10 problems, let a learner attempt each problem no more than twice, record each attempt, and let a curator retrieve the specific problems missed.

## Project structure
- `app.py`: Flask routes and HTTP request/response coordination.
- `business_logic.py`: reusable practice-set, attempt, retrieval, and session-summary rules; no Flask imports.
- `data_store.py`: JSON file persistence boundary.
- `templates/`: browser-facing pages.
- `tests/`: automated business-logic and Flask request-path tests.
- `data/dataman.json`: created automatically when the application saves its first practice set or session.

## Run in GitHub Codespaces
From the `m5-flask-app` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run --debug --host=0.0.0.0
```

Open forwarded port 5000.

## Use the prototype
1. Create a practice set. Enter one problem per line as `question|answer`.
2. Start practice and enter a learner name.
3. Submit answers. A wrong first answer permits one retry; a second wrong answer marks that problem missed. A correct answer completes the problem immediately.
4. After all problems are complete, the learner sees the number of correct answers and distinct problems attempted. The curator results page also shows these totals alongside missed problems and attempt history.

## Run tests
In a second terminal, activate the environment and run:

```bash
python -m unittest discover -s tests -v
```

## Module 5 feature extension — Memory Bank session results (connected to US-05 / FR-3)
The completed Memory Bank session displays two totals: correct answers and distinct problems attempted. The DataMan manual describes these score fields for Memory Bank, while the current backlog wording for US-05 / FR-3 says Answer Checker. That activity-name mismatch is recorded as an open product-owner/instructor question; do not claim exact traceability is settled until it is confirmed. `business_logic.py` calculates the totals, Flask routes pass them to the templates, and existing JSON session data remains the source of truth. See `docs/decisions/m5-feature-extension-decision.md` for the evidence, decision, and test status.

## State boundary
Practice sets, learner sessions, and individual attempt records are stored in `data/dataman.json`. This is a deliberately small local-file persistence choice for this stage, not a production multi-user database.

## Git evidence
After reviewing and testing the project, use meaningful commits such as:

```bash
git add m5-flask-app
git commit -m "Add Flask practice-set workflow"
git add docs/decisions/m5-implementation-finding.md
git commit -m "Document Flask migration findings"
git push
```

The commit history must be created in the student's own CTS-285 repository. This ZIP does not create or push Git commits.
