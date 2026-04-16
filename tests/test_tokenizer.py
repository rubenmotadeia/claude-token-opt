from claude_token_opt.tokenizer import compare_tokens, count_tokens


def test_count_tokens_empty():
    assert count_tokens("") == 0


def test_count_tokens_nonempty():
    tokens = count_tokens("Hello, world!")
    assert tokens > 0


def test_count_tokens_longer_text_has_more_tokens():
    short = count_tokens("hi")
    long = count_tokens("This is a much longer sentence with many more words in it.")
    assert long > short


def test_compare_tokens_basic():
    original = "This is a really quite very long and verbose sentence."
    optimized = "Long verbose sentence."
    result = compare_tokens(original, optimized)

    assert result["before"] > result["after"]
    assert result["saved"] > 0
    assert result["percent_saved"] > 0


def test_compare_tokens_same_text():
    text = "Same text."
    result = compare_tokens(text, text)
    assert result["saved"] == 0
    assert result["percent_saved"] == 0.0


def test_compare_tokens_empty():
    result = compare_tokens("", "")
    assert result["before"] == 0
    assert result["after"] == 0
    assert result["saved"] == 0
