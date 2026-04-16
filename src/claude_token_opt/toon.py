"""JSON to TOON conversion.

TOON (Token-Oriented Object Notation) uses ~40% fewer tokens than JSON
for structured data. Tabular arrays (lists of objects with the same keys)
get the biggest savings - up to 60-70%.

See https://toonformat.dev for the spec.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytoon


def json_to_toon(data: Any) -> str:
    """Convert a Python object (dict, list, etc.) to TOON format."""
    return pytoon.encode(data)


def toon_to_json(text: str) -> Any:
    """Parse a TOON string back into a Python object."""
    return pytoon.decode(text)


def convert_json_string(json_string: str) -> str:
    """Convert a JSON string to TOON."""
    data = json.loads(json_string)
    return json_to_toon(data)


def convert_json_file(path: str | Path) -> str:
    """Read a JSON file and return its content as TOON."""
    raw = Path(path).read_text(encoding="utf-8")
    return convert_json_string(raw)


def roundtrip_check(data: Any) -> bool:
    """Verify that data survives a TOON encode/decode roundtrip."""
    try:
        encoded = json_to_toon(data)
        decoded = toon_to_json(encoded)
        return json.dumps(data, sort_keys=True) == json.dumps(decoded, sort_keys=True)
    except Exception:
        return False
