"""Token counting and comparison using tiktoken (cl100k_base).

cl100k_base is the closest publicly available encoding to Claude's tokenizer.
Counts will be approximate but directionally accurate for measuring savings.
"""

from __future__ import annotations

import tiktoken

from claude_token_opt.config import TIKTOKEN_ENCODING

_encoder: tiktoken.Encoding | None = None


def _get_encoder() -> tiktoken.Encoding:
    global _encoder
    if _encoder is None:
        _encoder = tiktoken.get_encoding(TIKTOKEN_ENCODING)
    return _encoder


def count_tokens(text: str) -> int:
    """Count the number of tokens in a string."""
    if not text:
        return 0
    return len(_get_encoder().encode(text))


def compare_tokens(original: str, optimized: str) -> dict:
    """Compare token counts between original and optimized text.

    Returns a dict with before/after counts, savings, and percentage.
    """
    before = count_tokens(original)
    after = count_tokens(optimized)
    saved = before - after
    pct = (saved / before * 100) if before > 0 else 0.0

    return {
        "before": before,
        "after": after,
        "saved": saved,
        "percent_saved": round(pct, 1),
    }
