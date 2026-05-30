# claude-token-opt

Reduce token usage for Claude Code sessions.

Every message in a Claude session costs tokens - system prompts, tool responses, CLAUDE.md files, context injections. This tool helps you spend fewer tokens without losing meaning.

Three strategies, one CLI:

- **TOON conversion** - Convert JSON to Token-Oriented Object Notation (~40% fewer tokens)
- **Prompt compression** - Rule-based, runs locally, zero API calls
- **Context analysis** - Find where your tokens go and get recommendations

## Install

```bash
pip install claude-token-opt
```

Or install from source:

```bash
git clone https://github.com/rubenmotadeia/claude-token-opt.git
cd claude-token-opt
pip install -e ".[dev]"
```

## Quick start

### Count tokens

```bash
claude-token-opt count CLAUDE.md
```

### Convert JSON to TOON

```bash
claude-token-opt toon data.json
```

Before (JSON):

```json
[
  {"id": 1, "name": "Alice", "score": 95},
  {"id": 2, "name": "Bob", "score": 87},
  {"id": 3, "name": "Carol", "score": 92}
]
```

After (TOON):

```
[3]{id,name,score}:
  1,Alice,95
  2,Bob,87
  3,Carol,92
```

### Compress a prompt

```bash
claude-token-opt comp CLAUDE.md
claude-token-opt comp CLAUDE.md --strip-comments --minify-code
```

### Analyze token usage

```bash
claude-token-opt scan CLAUDE.md
```

Shows a breakdown by section with recommendations:

```
          Token Analysis - CLAUDE.md
 Section        | Lines  | Tokens | % of Total
 rules          | 12-84  | 1240   | 62.3%
 context        | 85-110 | 430    | 21.6%
 preamble       | 1-11   | 320    | 16.1%

 Total: 1990 tokens

 Recommendations:
  - Section "rules" uses 1240 tokens (62.3% of total). Run compress on this section.
  - Section "context" contains JSON code blocks. Converting to TOON could save ~40%.
```

### Full optimization

```bash
claude-token-opt optimize CLAUDE.md -o CLAUDE.optimized.md
```

Applies compression + converts inline JSON blocks to TOON.

## Use as a library

```python
from claude_token_opt import count_tokens, compare_tokens, compress, json_to_toon, analyze

tokens = count_tokens("Your prompt here")

compressed = compress("Please just simply explain in order to help me understand.")
stats = compare_tokens(original, compressed)
print(f"Saved {stats['percent_saved']}%")

toon_str = json_to_toon({"users": [{"id": 1}, {"id": 2}]})

result = analyze(open("CLAUDE.md").read())
for section in result.sections:
    print(f"{section.title}: {section.tokens} tokens")
```

## Pipe support

Works with stdin so you can chain it:

```bash
cat CLAUDE.md | claude-token-opt count
echo '{"key": "value"}' | claude-token-opt toon
cat prompt.txt | claude-token-opt comp | claude-token-opt count
```

## What does the compressor do?

All rules run locally with no API calls:

- Strips trailing whitespace and collapses excessive blank lines
- Replaces verbose phrases ("in order to" -> "to", "due to the fact that" -> "because")
- Removes filler words at sentence starts (please, just, simply, basically, etc.)
- Optionally strips comments from code blocks (`--strip-comments`)
- Optionally minifies code blocks (`--minify-code`)

The compressor is conservative - it will not change your meaning. Filler words are only removed when standalone (not inside other words like "probability").

## Companion UI

A web-based companion window where you type or paste your message, optimize it, and copy the result into Claude Code.

### Install with UI support

```bash
pip install claude-token-opt[ui]
```

Or from source:

```bash
pip install -e ".[ui,dev]"
```

### Launch

```bash
claude-token-opt ui
```

Opens a local web app at `http://localhost:7878`. Use it side by side with Claude Code:

1. Type or paste your message in the input panel
2. Click **Optimize** (or press Ctrl+Enter / Cmd+Enter)
3. See the optimized output with token savings
4. Click **Copy** and paste into Claude Code

Options:

- `--port 7878` - use a different port
- `--no-open` - don't auto-open the browser

The UI runs entirely on your machine. No data leaves localhost.

### API endpoints

The companion server also exposes a JSON API if you want to integrate it into your own tools:

- `POST /api/count` - count tokens in text
- `POST /api/optimize` - compress text and convert JSON blocks to TOON
- `POST /api/toon` - convert a JSON string to TOON
- `POST /api/analyze` - get section-by-section token breakdown

## Contributing

```bash
git clone https://github.com/rubenmotadeia/claude-token-opt.git
cd claude-token-opt
pip install -e ".[dev]"
pytest
```

Open an issue or PR. All contributions welcome.

## License

MIT
