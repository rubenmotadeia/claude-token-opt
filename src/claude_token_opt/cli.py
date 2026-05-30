"""CLI entry point for claude-token-opt."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from claude_token_opt import __version__
from claude_token_opt.analyzer import analyze, analyze_file
from claude_token_opt.compressor import compress
from claude_token_opt.config import CompressorConfig
from claude_token_opt.tokenizer import compare_tokens, count_tokens
from claude_token_opt.toon import convert_json_string, json_to_toon

console = Console()


def _read_input(file: str | None) -> str:
    if file and file != "-":
        return Path(file).read_text(encoding="utf-8")
    return sys.stdin.read()


@click.group()
@click.version_option(version=__version__)
def main():
    """claude-token-opt - Reduce token usage for Claude sessions."""


@main.command()
@click.argument("file", required=False)
def count(file: str | None):
    """Count tokens in a file or stdin."""
    text = _read_input(file)
    tokens = count_tokens(text)
    console.print(f"Tokens: [bold]{tokens}[/bold]")


@main.command()
@click.argument("file", required=False)
@click.option("--output", "-o", help="Write TOON output to file instead of stdout.")
def toon(file: str | None, output: str | None):
    """Convert JSON to TOON format and show token savings."""
    raw = _read_input(file)

    try:
        toon_text = convert_json_string(raw)
    except (json.JSONDecodeError, Exception) as e:
        console.print(f"[red]Error:[/red] Could not parse JSON - {e}")
        raise SystemExit(1)

    stats = compare_tokens(raw, toon_text)

    if output:
        Path(output).write_text(toon_text, encoding="utf-8")
        console.print(f"Written to {output}")
    else:
        console.print(toon_text)

    _print_savings(stats)


@main.command()
@click.argument("file", required=False)
@click.option("--output", "-o", help="Write compressed output to file.")
@click.option("--strip-comments", is_flag=True, help="Remove comments from code blocks.")
@click.option("--minify-code", is_flag=True, help="Collapse blank lines in code blocks.")
def comp(file: str | None, output: str | None, strip_comments: bool, minify_code: bool):
    """Compress a prompt or context file (rule-based, no API calls)."""
    raw = _read_input(file)

    cfg = CompressorConfig(
        strip_code_comments=strip_comments,
        minify_code_blocks=minify_code,
    )
    result = compress(raw, config=cfg)

    stats = compare_tokens(raw, result)

    if output:
        Path(output).write_text(result, encoding="utf-8")
        console.print(f"Written to {output}")
    else:
        console.print(result)

    _print_savings(stats)


@main.command()
@click.argument("file", required=False)
def scan(file: str | None):
    """Analyze a file and show token breakdown with recommendations."""
    if file and file != "-":
        result = analyze_file(file)
    else:
        text = sys.stdin.read()
        result = analyze(text)

    table = Table(title=f"Token Analysis - {result.file_path}")
    table.add_column("Section", style="cyan")
    table.add_column("Lines", justify="right")
    table.add_column("Tokens", justify="right", style="bold")
    table.add_column("% of Total", justify="right")

    for s in sorted(result.sections, key=lambda x: x.tokens, reverse=True):
        pct = round(s.tokens / result.total_tokens * 100, 1) if result.total_tokens > 0 else 0
        table.add_row(
            s.title,
            f"{s.line_start}-{s.line_end}",
            str(s.tokens),
            f"{pct}%",
        )

    console.print(table)
    console.print(f"\n[bold]Total: {result.total_tokens} tokens[/bold]\n")

    if result.recommendations:
        console.print("[bold yellow]Recommendations:[/bold yellow]")
        for rec in result.recommendations:
            console.print(f"  - {rec}")


@main.command()
@click.argument("file", required=False)
@click.option("--output", "-o", help="Write optimized output to file.")
@click.option("--strip-comments", is_flag=True, help="Remove comments from code blocks.")
@click.option("--minify-code", is_flag=True, help="Collapse blank lines in code blocks.")
def optimize(
    file: str | None,
    output: str | None,
    strip_comments: bool,
    minify_code: bool,
):
    """Apply all optimizations (compress + TOON for JSON blocks)."""
    raw = _read_input(file)

    cfg = CompressorConfig(
        strip_code_comments=strip_comments,
        minify_code_blocks=minify_code,
    )
    result = compress(raw, config=cfg)
    result = _convert_inline_json_blocks(result)

    stats = compare_tokens(raw, result)

    if output:
        Path(output).write_text(result, encoding="utf-8")
        console.print(f"Written to {output}")
    else:
        console.print(result)

    _print_savings(stats)


@main.command()
@click.option("--port", default=7878, help="Port to serve on.")
@click.option("--no-open", is_flag=True, help="Don't auto-open the browser.")
def ui(port: int, no_open: bool):
    """Launch the companion web UI for optimizing messages."""
    try:
        import uvicorn
    except ImportError:
        console.print(
            "[red]Missing dependencies.[/red] Install with: "
            "[bold]pip install claude-token-opt\\[ui][/bold]"
        )
        raise SystemExit(1)

    url = f"http://localhost:{port}"
    console.print(f"Starting companion UI at [bold]{url}[/bold]")
    console.print("Press Ctrl+C to stop.\n")

    if not no_open:
        import threading
        import time
        import webbrowser

        def _open():
            time.sleep(1)
            webbrowser.open(url)

        threading.Thread(target=_open, daemon=True).start()

    uvicorn.run("claude_token_opt.server:app", host="127.0.0.1", port=port, log_level="warning")


def _convert_inline_json_blocks(text: str) -> str:
    """Find JSON code blocks in text and convert them to TOON."""
    import re

    def _replace_json_block(match: re.Match) -> str:
        json_str = match.group(1)
        try:
            data = json.loads(json_str)
            toon_str = json_to_toon(data)
            return f"```toon\n{toon_str}\n```"
        except Exception:
            return match.group(0)

    return re.sub(r"```json\s*\n([\s\S]*?)\n\s*```", _replace_json_block, text)


def _print_savings(stats: dict):
    saved = stats["saved"]
    pct = stats["percent_saved"]
    color = "green" if saved > 0 else "yellow"
    console.print(
        f"\n[{color}]Tokens: {stats['before']} -> {stats['after']} "
        f"(saved {saved}, {pct}%)[/{color}]"
    )
