# Examples

Runnable scripts for each stage, plus a small but realistic sample corpus you can
use without an API key.

## Scripts

| Script | Needs a key | What it shows |
|---|---|---|
| `01_basic_ingest.py` | no | ingest `sample_data/` and print chunk statistics |
| `02_synthesize_openai.py` | yes | synthesize conversations from `chunks.json` |
| `03_export_formats.py` | no* | export `conversations.json` to four formats with splits |
| `04_custom_prompts.py` | yes | custom Jinja prompts for the Socratic builder |
| `05_full_pipeline.py` | yes | init → ingest → synthesize → export end to end |
| `06_evaluate_and_export.py` | **no** | evaluate + export the bundled judged dataset |

\* needs the `conversations.json` produced by `02`.

## The offline tour (no API key)

Two scripts run on the bundled data:

```bash
# 1. Ingest the sample corpus (Markdown, Python, CSV, text)
python examples/01_basic_ingest.py

# 2. Evaluate, build preference pairs and export 12 formats
python examples/06_evaluate_and_export.py
```

`01` writes `chunks.json` next to the scripts. `06` reads
`sample_conversations.json`, prints the eval gate, and writes `examples/output/`
with a train/val/test split, a dataset card and the Unsloth scripts.

## Sample data

| File | Purpose |
|---|---|
| `sample_data/example.md` | short Markdown guide (headings, list, fence) |
| `sample_data/architecture_notes.md` | long technical note with a table and status model |
| `sample_data/retry_utils.py` | real Python module (classes, functions, docstrings) |
| `sample_data/model_matrix.csv` | 18-row teacher model table (prices, context, status) |
| `sample_chunks.json` | 4 `DataChunk` rows — output of ingestion, no model needed |
| `sample_conversations.json` | 8 judged conversations over 4 chunks (with a score gap for preference pairs) |

The corpus is deliberately mixed: a loader bug in Markdown, code or CSV shows up
when you run `01_basic_ingest.py`, and the judged conversations let you exercise
`evaluate`, `preference`, `dpo`, `kto` and `grpo` without spending a token.

## What the outputs look like

A chunk (`sample_chunks.json`):

```json
{
  "id": "chunk-ingest-001",
  "content": "## Request path\n\n1. `POST /v1/documents` validates size ...",
  "metadata": {
    "source_type": "markdown",
    "file_path": "examples/sample_data/architecture_notes.md",
    "file_name": "architecture_notes.md",
    "section_headers": ["Ingest service — architecture notes", "Request path"],
    "line_start": 6,
    "line_end": 15
  },
  "tokens": 96
}
```

A conversation (`sample_conversations.json`), trimmed:

```json
{
  "id": "conv-retry-001",
  "source_chunk_id": "chunk-retry-001",
  "turns": [
    {"role": "user", "content": "Explain `backoff_delay` and why it uses full jitter."},
    {"role": "assistant", "content": "`backoff_delay(attempt)` computes `ceiling = ...`"}
  ],
  "reasoning_trace": "The function body gives the formula; the docstring says full jitter.",
  "confidence_score": 0.94,
  "judge_scores": {"overall": 8.9, "faithfulness": 9.0, "safety": 10.0}
}
```

## Running against your own data

```bash
python examples/01_basic_ingest.py            # then point it at your folder
export OPENAI_API_KEY=sk-...
python examples/05_full_pipeline.py           # the whole path, start to finish
```

See [Getting Started](../docs/getting-started.md), [Use cases](../docs/use-cases.md)
and the [CLI reference](../docs/cli-reference.md) for the flags behind these
scripts.
