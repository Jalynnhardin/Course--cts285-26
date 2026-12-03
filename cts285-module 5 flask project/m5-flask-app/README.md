# CTS-285 Module 5 — Minimal Flask Application

## Product slice carried forward
Memory Bank and Curator Retrieval: create a practice set of up to 10 problems, let a learner attempt each problem no more than twice, record each attempt, and let a curator retrieve the specific problems missed.

## Project structure
- `app.py`: Flask routes and HTTP request/response coordination.
- `business_logic.py`: reusable practice-set, attempt, and retrieval rules; no Flask imports.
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
4. After all problems are complete, open the curator results page to inspect missed problems and attempt history.

## Run tests
In a second terminal, activate the environment and run:

```bash
python -m unittest discover -s tests -v
```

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
