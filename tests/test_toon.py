import json

import pytest

from claude_token_opt.toon import (
    convert_json_string,
    json_to_toon,
    roundtrip_check,
)


def test_json_to_toon_simple_dict():
    data = {"name": "Alice", "age": 30}
    result = json_to_toon(data)
    assert isinstance(result, str)
    assert len(result) > 0


def test_toon_roundtrip_dict():
    data = {"key": "value", "count": 42, "active": True}
    assert roundtrip_check(data)


def test_toon_roundtrip_list_of_dicts():
    data = [
        {"id": 1, "name": "a", "score": 10},
        {"id": 2, "name": "b", "score": 20},
        {"id": 3, "name": "c", "score": 30},
    ]
    assert roundtrip_check(data)


def test_convert_json_string():
    json_str = '{"x": 1, "y": 2}'
    toon_str = convert_json_string(json_str)
    assert isinstance(toon_str, str)
    assert len(toon_str) > 0


def test_convert_json_string_invalid():
    with pytest.raises(Exception):
        convert_json_string("not valid json {{{")


def test_toon_is_shorter_for_tabular_data():
    data = [{"id": i, "name": f"item_{i}", "value": i * 10} for i in range(20)]
    json_str = json.dumps(data)
    toon_str = json_to_toon(data)
    assert len(toon_str) < len(json_str)
