"""Replaceable JSON data boundary for the DataMan prototype."""
import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "dataman.json"


def empty_data():
    return {"practice_sets": [], "problems": [], "sessions": [], "attempts": []}


def load_data():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        data = empty_data()
        save_data(data)
        return data
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        raise RuntimeError(
            f"Could not read {DATA_FILE}. Check the JSON file before continuing."
        )
    for key in empty_data():
        data.setdefault(key, [])
    return data


def save_data(data):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = DATA_FILE.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
    temporary_file.replace(DATA_FILE)
