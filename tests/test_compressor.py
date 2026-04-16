from claude_token_opt.compressor import compress
from claude_token_opt.config import CompressorConfig


def test_compress_strips_trailing_whitespace():
    text = "hello   \nworld   \n"
    result = compress(text)
    for line in result.splitlines():
        assert line == line.rstrip()


def test_compress_collapses_blank_lines():
    text = "line1\n\n\n\n\nline2\n"
    result = compress(text)
    assert "\n\n\n" not in result
    assert "line1" in result
    assert "line2" in result


def test_compress_removes_redundant_phrases():
    text = "In order to build, due to the fact that it matters.\n"
    result = compress(text)
    assert "In order to" not in result
    assert "to build" in result
    assert "because" in result


def test_compress_removes_filler_words():
    text = "Please just simply run the command.\n"
    result = compress(text)
    assert "just" not in result.lower().split()
    assert "simply" not in result.lower().split()


def test_compress_preserves_words_inside_other_words():
    text = "The probability is clear.\n"
    result = compress(text)
    assert "probability" in result


def test_compress_no_filler_removal_when_disabled():
    cfg = CompressorConfig(remove_filler_words=False)
    text = "Please just do it.\n"
    result = compress(text, config=cfg)
    assert "just" in result


def test_compress_strip_code_comments():
    cfg = CompressorConfig(strip_code_comments=True)
    text = '```python\n# this is a comment\nprint("hello")\n```\n'
    result = compress(text, config=cfg)
    assert "this is a comment" not in result
    assert 'print("hello")' in result


def test_compress_empty():
    assert compress("") == ""
