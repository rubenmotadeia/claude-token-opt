"""Context analyzer for CLAUDE.md and prompt files.

Scans a file, breaks it into sections, counts tokens per section,
and generates recommendations for reducing token usage.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from claude_token_opt.tokenizer import count_tokens


@dataclass
class Section:
    title: str
    content: str
    line_start: int
    line_end: int
    tokens: int = 0


@dataclass
class AnalysisResult:
    file_path: str
    total_tokens: int
    sections: list[Section] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


def analyze(text: str, file_path: str = "<stdin>") -> AnalysisResult:
    """Analyze text content and return token breakdown with recommendations."""
    sections = _split_sections(text)
    total = count_tokens(text)

    result = AnalysisResult(
        file_path=file_path,
        total_tokens=total,
        sections=sections,
    )

    result.recommendations = _generate_recommendations(sections, total)
    return result


def analyze_file(path: str | Path) -> AnalysisResult:
    """Analyze a file from disk."""
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    return analyze(text, file_path=str(p))


def _split_sections(text: str) -> list[Section]:
    """Split text into sections based on markdown headers or XML-style tags."""
    lines = text.splitlines()
    sections: list[Section] = []
    current_title = "preamble"
    current_lines: list[str] = []
    current_start = 1

    for i, line in enumerate(lines, start=1):
        header_match = re.match(r"^(#{1,6})\s+(.+)$", line)
        tag_match = re.match(r"^<(\w[\w-]*)(?:\s[^>]*)?>$", line)

        if header_match or tag_match:
            if current_lines:
                content = "\n".join(current_lines)
                sections.append(Section(
                    title=current_title,
                    content=content,
                    line_start=current_start,
                    line_end=i - 1,
                    tokens=count_tokens(content),
                ))

            current_title = header_match.group(2) if header_match else tag_match.group(1)
            current_lines = [line]
            current_start = i
        else:
            current_lines.append(line)

    if current_lines:
        content = "\n".join(current_lines)
        sections.append(Section(
            title=current_title,
            content=content,
            line_start=current_start,
            line_end=len(lines),
            tokens=count_tokens(content),
        ))

    return sections


def _generate_recommendations(sections: list[Section], total: int) -> list[str]:
    recs: list[str] = []

    if total > 2000:
        recs.append(
            f"Total context is {total} tokens. Consider splitting into smaller, "
            "focused files or using progressive disclosure."
        )

    sorted_sections = sorted(sections, key=lambda s: s.tokens, reverse=True)
    for s in sorted_sections[:3]:
        if s.tokens > 500:
            pct = round(s.tokens / total * 100, 1) if total > 0 else 0
            recs.append(
                f'Section "{s.title}" uses {s.tokens} tokens ({pct}% of total). '
                "Run `claude-token-opt compress` on this section to reduce it."
            )

    for s in sections:
        blank_lines = s.content.count("\n\n\n")
        if blank_lines > 2:
            recs.append(
                f'Section "{s.title}" has excessive blank lines - '
                "stripping whitespace will save tokens."
            )

        json_blocks = re.findall(r"```json\s*\n([\s\S]*?)\n\s*```", s.content)
        if json_blocks:
            recs.append(
                f'Section "{s.title}" contains JSON code blocks. '
                "Converting to TOON format could save ~40% of those tokens."
            )

    return recs
