# DataMan Module 5A - Flask Interface

This project adapts the Module 4 DataMan prototype to the Module 5A Flask exercise. The existing business rules and JSON storage layer are preserved.

## Project structure

```text
DataMan_Module4/
├── app.py                 # New Flask web interface
├── menu.py                # Original Module 4 text menu
├── requirements.txt       # Flask and pytest dependencies
├── .gitignore
├── data/
│   └── dataman.json       # Existing JSON data
├── dataman/
│   ├── __init__.py
│   ├── logic.py            # Unchanged business rules
│   └── store.py            # Unchanged JSON storage
├── templates/              # Flask HTML templates
│   ├── base.html
│   ├── home.html
│   ├── sets.html
│   ├── bank.html
│   ├── practice_start.html
│   ├── practice.html
│   ├── report_list.html
│   └── report.html
├── tests/                  # Original Module 4 tests
└── docs/
    └── m4-design-investigation-record.md
```

## Run in GitHub Codespaces

Open a terminal in the `DataMan_Module4` project folder and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run --debug --host=0.0.0.0
```

Open the forwarded port when Codespaces prompts you. The home page has links to practice sets, the Memory Bank, learner practice, and curator reports.

## Run the original text menu

Stop Flask with Ctrl+C, then run:

```bash
python menu.py
```

The web app and text menu both use `dataman/logic.py`, `dataman/store.py`, and `data/dataman.json`. Do not run the text menu and Flask app at the same time because both can write the same JSON file.

## Run the tests

In an activated environment:

```bash
python -m unittest discover -s tests -v
```

The project originally uses `unittest`, so these are the tests to run. The Module 4 tests are preserved.

## Module 5A station mapping

1. **Hello route:** `/` returns the DataMan home page.
2. **Report:** `/report` lists saved sessions; selecting one displays the curator report produced by `logic.get_curator_report()`.
3. **Practice:** `/practice` starts a session; `/practice/<session_id>` handles one answer per POST and reads the next problem from saved attempt records.
4. **Memory Bank:** `/bank` adds problems to a practice set. The ten-problem rule and validation remain in `logic.py`.
5. **Menu page:** `/` links to the web pages using `url_for()`.
6. **Refresh fix:** form submissions use Post/Redirect/Get and flash messages, so refreshing the resulting page does not repeat the previous POST.

## Important implementation notes

- `dataman/logic.py` and `dataman/store.py` were not edited.
- The original `app.py` was renamed to `menu.py` and retained.
- The existing tests were not changed.
- The web interface follows this project's actual data model: practice sets, problems, sessions, and attempts. It does not use the different `PracticeSession`, `MemoryBank`, or `JsonFileStore` classes shown in the instructor's sample code.
- The Flask secret key in `app.py` is a development placeholder. It must be replaced with a secure environment-based secret before any real deployment.
- The app is an educational prototype, not a production system. It does not include user authentication or role-based access controls.
