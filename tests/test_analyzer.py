from claude_token_opt.analyzer import analyze


def test_analyze_basic():
    text = "# Section A\nSome content here.\n\n# Section B\nMore content.\n"
    result = analyze(text)
    assert result.total_tokens > 0
    assert len(result.sections) >= 2


def test_analyze_single_section():
    text = "Just plain text without headers.\n"
    result = analyze(text)
    assert len(result.sections) == 1
    assert result.sections[0].title == "preamble"


def test_analyze_counts_match_total():
    text = "# One\nContent one.\n\n# Two\nContent two.\n"
    result = analyze(text)
    section_sum = sum(s.tokens for s in result.sections)
    assert abs(section_sum - result.total_tokens) <= 2


def test_analyze_detects_json_blocks():
    text = '# Data\n```json\n{"key": "value"}\n```\n'
    result = analyze(text)
    json_recs = [r for r in result.recommendations if "TOON" in r]
    assert len(json_recs) > 0


def test_analyze_recommends_compression_for_large_sections():
    big_section = "# Big\n" + ("This is a long sentence with many words. " * 100) + "\n"
    result = analyze(big_section)
    compress_recs = [r for r in result.recommendations if "compress" in r.lower()]
    assert len(compress_recs) > 0
