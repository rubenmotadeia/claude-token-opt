"""Rule-based prompt compression.

Runs locally with zero API calls. Strips noise from prompts and context
files while preserving meaning. All rules are configurable.
"""

from __future__ import annotations

import re

from claude_token_opt.config import CompressorConfig


def compress(text: str, config: CompressorConfig | None = None) -> str:
    """Apply all enabled compression rules to the input text.

    Returns the compressed text. Does not call any external API.
    """
    if not text:
        return text

    cfg = config or CompressorConfig()
    result = text

    if cfg.strip_whitespace:
        result = _strip_whitespace(result)

    if cfg.collapse_redundant_phrases:
        result = _collapse_redundant_phrases(result, cfg.redundant_phrases)

    if cfg.remove_filler_words:
        result = _remove_filler_words(result, cfg.filler_words)

    if cfg.strip_code_comments:
        result = _strip_code_comments(result)

    if cfg.minify_code_blocks:
        result = _minify_code_blocks(result)

    return result


def _strip_whitespace(text: str) -> str:
    lines = text.splitlines()
    cleaned = []
    prev_blank = False

    for line in lines:
        stripped = line.rstrip()
        is_blank = not stripped

        if is_blank and prev_blank:
            continue

        cleaned.append(stripped)
        prev_blank = is_blank

    return "\n".join(cleaned).strip() + "\n"


def _collapse_redundant_phrases(text: str, phrases: dict[str, str]) -> str:
    result = text
    for phrase, replacement in phrases.items():
        pattern = re.compile(re.escape(phrase), re.IGNORECASE)
        if replacement:
            result = pattern.sub(replacement, result)
        else:
            result = pattern.sub("", result)
    return result


def _remove_filler_words(text: str, filler_words: list[str]) -> str:
    """Remove filler words only when they appear as standalone words at sentence starts
    or surrounded by spaces. Preserves words inside other words."""
    result = text
    for word in filler_words:
        result = re.sub(
            rf"(?i)(?<=\s){re.escape(word)}\s+",
            "",
            result,
        )
        result = re.sub(
            rf"(?im)^{re.escape(word)}\s+",
            "",
            result,
        )
    return result


def _strip_code_comments(text: str) -> str:
    """Remove single-line comments from code blocks (// and #).
    Only operates inside fenced code blocks to avoid stripping markdown headers."""
    parts = re.split(r"(```[\s\S]*?```)", text)
    result = []

    for i, part in enumerate(parts):
        if part.startswith("```"):
            lines = part.splitlines()
            cleaned = [lines[0]]
            for line in lines[1:-1]:
                stripped = line.strip()
                if stripped.startswith("//") or stripped.startswith("#"):
                    continue
                line = re.sub(r"\s*//.*$", "", line)
                line = re.sub(r"\s*#(?!!).*$", "", line)
                if line.strip():
                    cleaned.append(line)
            if lines:
                cleaned.append(lines[-1])
            result.append("\n".join(cleaned))
        else:
            result.append(part)

    return "".join(result)


def _minify_code_blocks(text: str) -> str:
    """Collapse unnecessary blank lines inside code blocks."""
    parts = re.split(r"(```[\s\S]*?```)", text)
    result = []

    for part in parts:
        if part.startswith("```"):
            lines = part.splitlines()
            cleaned = [lines[0]]
            for line in lines[1:-1]:
                if line.strip():
                    cleaned.append(line)
            if lines:
                cleaned.append(lines[-1])
            result.append("\n".join(cleaned))
        else:
            result.append(part)

    return "".join(result)
