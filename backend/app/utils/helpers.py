import json
from pathlib import Path
from typing import Any, Dict, List, Union

def load_json(file_path: Path, default_factory=list) -> Union[List[Any], Dict[str, Any]]:
    """Loads a JSON file, returning a default object if the file doesn't exist or is empty."""
    if not file_path.exists() or file_path.stat().st_size == 0:
        return default_factory()
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return default_factory()

def save_json(file_path: Path, data: Any) -> None:
    """Saves data to a JSON file with pretty formatting."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
