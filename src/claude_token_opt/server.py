"""FastAPI server with embedded companion UI for claude-token-opt."""

from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from claude_token_opt.compressor import compress
from claude_token_opt.config import CompressorConfig
from claude_token_opt.tokenizer import compare_tokens, count_tokens
from claude_token_opt.toon import convert_json_string, json_to_toon

app = FastAPI(title="claude-token-opt", version="0.1.0")


class TextInput(BaseModel):
    text: str


class OptimizeInput(BaseModel):
    text: str
    strip_comments: bool = False
    minify_code: bool = False
    convert_json: bool = True


class ToonInput(BaseModel):
    json_string: str


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML_UI


@app.post("/api/count")
def api_count(body: TextInput):
    return {"tokens": count_tokens(body.text)}


@app.post("/api/optimize")
def api_optimize(body: OptimizeInput):
    cfg = CompressorConfig(
        strip_code_comments=body.strip_comments,
        minify_code_blocks=body.minify_code,
    )
    result = compress(body.text, config=cfg)

    if body.convert_json:
        result = _convert_inline_json(result)

    stats = compare_tokens(body.text, result)
    return {"result": result, "stats": stats}


@app.post("/api/toon")
def api_toon(body: ToonInput):
    try:
        toon_text = convert_json_string(body.json_string)
    except (json.JSONDecodeError, Exception) as e:
        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid JSON: {e}"},
        )
    stats = compare_tokens(body.json_string, toon_text)
    return {"result": toon_text, "stats": stats}


@app.post("/api/analyze")
def api_analyze(body: TextInput):
    from claude_token_opt.analyzer import analyze

    result = analyze(body.text)
    sections = [
        {
            "title": s.title,
            "lines": f"{s.line_start}-{s.line_end}",
            "tokens": s.tokens,
            "percent": round(s.tokens / result.total_tokens * 100, 1)
            if result.total_tokens > 0
            else 0,
        }
        for s in sorted(result.sections, key=lambda x: x.tokens, reverse=True)
    ]
    return {
        "total_tokens": result.total_tokens,
        "sections": sections,
        "recommendations": result.recommendations,
    }


def _convert_inline_json(text: str) -> str:
    import re

    def _replace(match: re.Match) -> str:
        try:
            data = json.loads(match.group(1))
            return f"```toon\n{json_to_toon(data)}\n```"
        except Exception:
            return match.group(0)

    return re.sub(r"```json\s*\n([\s\S]*?)\n\s*```", _replace, text)


# ---------------------------------------------------------------------------
# Embedded HTML UI - single page, no build step, no external dependencies
# ---------------------------------------------------------------------------

HTML_UI = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>claude-token-opt</title>
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg: #1a1b26;
  --surface: #24283b;
  --surface2: #2f3348;
  --border: #3b3f54;
  --text: #c0caf5;
  --text-dim: #787c99;
  --accent: #7aa2f7;
  --accent-hover: #89b4fa;
  --green: #9ece6a;
  --yellow: #e0af68;
  --red: #f7768e;
  --radius: 8px;
  --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace;
}

body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font);
  font-size: 14px;
  line-height: 1.5;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
}

header h1 {
  font-size: 16px;
  font-weight: 600;
  color: var(--accent);
}

header .version {
  font-size: 12px;
  color: var(--text-dim);
}

main {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 16px 20px;
  gap: 12px;
  overflow: hidden;
}

.panels {
  flex: 1;
  display: flex;
  gap: 12px;
  min-height: 0;
}

.panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.panel-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-dim);
  font-weight: 600;
}

textarea {
  flex: 1;
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 12px;
  font-family: var(--font);
  font-size: 13px;
  line-height: 1.6;
  resize: none;
  outline: none;
  transition: border-color 0.2s;
}

textarea:focus {
  border-color: var(--accent);
}

textarea::placeholder {
  color: var(--text-dim);
}

.options {
  display: flex;
  gap: 16px;
  align-items: center;
  flex-wrap: wrap;
  flex-shrink: 0;
}

.option {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-dim);
  cursor: pointer;
  user-select: none;
}

.option input[type="checkbox"] {
  accent-color: var(--accent);
}

.option:hover { color: var(--text); }

.actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-shrink: 0;
}

button {
  padding: 8px 20px;
  border: none;
  border-radius: var(--radius);
  font-family: var(--font);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s;
}

.btn-primary {
  background: var(--accent);
  color: var(--bg);
}

.btn-primary:hover { background: var(--accent-hover); }

.btn-primary:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-secondary {
  background: var(--surface2);
  color: var(--text);
  border: 1px solid var(--border);
}

.btn-secondary:hover { background: var(--border); }

.btn-copy {
  background: var(--green);
  color: var(--bg);
}

.btn-copy:hover { opacity: 0.85; }

.stats {
  flex-shrink: 0;
  display: flex;
  gap: 20px;
  padding: 10px 16px;
  background: var(--surface);
  border-radius: var(--radius);
  border: 1px solid var(--border);
  font-size: 13px;
  align-items: center;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.stat-label {
  color: var(--text-dim);
}

.stat-value {
  font-weight: 600;
}

.stat-saved {
  color: var(--green);
  font-weight: 700;
}

.stat-neutral {
  color: var(--text-dim);
}

.hidden { display: none; }

.toast {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background: var(--green);
  color: var(--bg);
  padding: 8px 16px;
  border-radius: var(--radius);
  font-size: 13px;
  font-weight: 600;
  opacity: 0;
  transform: translateY(10px);
  transition: all 0.3s;
  pointer-events: none;
}

.toast.show {
  opacity: 1;
  transform: translateY(0);
}

.input-tokens {
  font-size: 11px;
  color: var(--text-dim);
  text-align: right;
  min-height: 16px;
}

@media (max-width: 700px) {
  .panels { flex-direction: column; }
}
</style>
</head>
<body>
<header>
  <h1>claude-token-opt</h1>
  <span class="version">companion</span>
</header>

<main>
  <div class="options">
    <label class="option">
      <input type="checkbox" id="optCompress" checked> Compress text
    </label>
    <label class="option">
      <input type="checkbox" id="optJson" checked> Convert JSON to TOON
    </label>
    <label class="option">
      <input type="checkbox" id="optComments"> Strip code comments
    </label>
    <label class="option">
      <input type="checkbox" id="optMinify"> Minify code blocks
    </label>
  </div>

  <div class="panels">
    <div class="panel">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span class="panel-label">Input</span>
        <span class="input-tokens" id="inputTokens"></span>
      </div>
      <textarea id="input" placeholder="Type or paste your message here..."></textarea>
    </div>
    <div class="panel">
      <span class="panel-label">Optimized</span>
      <textarea id="output" readonly placeholder="Optimized output will appear here..."></textarea>
    </div>
  </div>

  <div class="actions">
    <button class="btn-primary" id="btnOptimize" onclick="optimize()">Optimize</button>
    <button class="btn-copy hidden" id="btnCopy" onclick="copyResult()">Copy</button>
    <button class="btn-secondary" id="btnClear" onclick="clearAll()">Clear</button>
    <div style="flex:1"></div>
    <div class="stats hidden" id="stats">
      <div class="stat-item">
        <span class="stat-label">Before:</span>
        <span class="stat-value" id="statBefore">-</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">After:</span>
        <span class="stat-value" id="statAfter">-</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">Saved:</span>
        <span id="statSaved" class="stat-saved">-</span>
      </div>
    </div>
  </div>
</main>

<div class="toast" id="toast">Copied to clipboard</div>

<script>
const $ = id => document.getElementById(id);
let debounceTimer = null;

$('input').addEventListener('input', () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(countInputTokens, 400);
});

async function countInputTokens() {
  const text = $('input').value;
  if (!text.trim()) {
    $('inputTokens').textContent = '';
    return;
  }
  try {
    const r = await fetch('/api/count', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text})
    });
    const d = await r.json();
    $('inputTokens').textContent = d.tokens + ' tokens';
  } catch(e) {}
}

async function optimize() {
  const text = $('input').value;
  if (!text.trim()) return;

  const btn = $('btnOptimize');
  btn.disabled = true;
  btn.textContent = 'Processing...';

  try {
    const r = await fetch('/api/optimize', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        text,
        strip_comments: $('optComments').checked,
        minify_code: $('optMinify').checked,
        convert_json: $('optJson').checked
      })
    });
    const d = await r.json();

    $('output').value = d.result;
    $('statBefore').textContent = d.stats.before;
    $('statAfter').textContent = d.stats.after;

    const pct = d.stats.percent_saved;
    const savedEl = $('statSaved');
    savedEl.textContent = d.stats.saved + ' (' + pct + '%)';
    savedEl.className = pct > 0 ? 'stat-saved' : 'stat-neutral';

    $('stats').classList.remove('hidden');
    $('btnCopy').classList.remove('hidden');
  } catch(e) {
    $('output').value = 'Error: ' + e.message;
  } finally {
    btn.disabled = false;
    btn.textContent = 'Optimize';
  }
}

async function copyResult() {
  const text = $('output').value;
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);
    showToast('Copied to clipboard');
  } catch(e) {
    $('output').select();
    document.execCommand('copy');
    showToast('Copied to clipboard');
  }
}

function clearAll() {
  $('input').value = '';
  $('output').value = '';
  $('stats').classList.add('hidden');
  $('btnCopy').classList.add('hidden');
  $('inputTokens').textContent = '';
}

function showToast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2000);
}

$('input').addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault();
    optimize();
  }
});
</script>
</body>
</html>
"""
