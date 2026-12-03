"""JSON-backed persistence boundary for the small Flask implementation."""
import json
from pathlib import Path


def load_data(path):
    """Load all practice sets and sessions, returning an empty store if new."""
    file_path = Path(path)

    # First run: the data file does not exist yet, so start with empty collections.
    if not file_path.exists():
        return {"practice_sets": {}, "sessions": {}}

    # Read saved JSON and make sure both expected collections are available.
    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    data.setdefault("practice_sets", {})
    data.setdefault("sessions", {})
    return data


def save_data(data, path):
    """Write the complete state to disk using a replace to avoid partial writes."""
    file_path = Path(path)

    # Create the data folder automatically if it has not been created yet.
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = file_path.with_suffix(file_path.suffix + ".tmp")

    # Write to a temporary file first, then replace the old file.
    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    temporary_path.replace(file_path)
