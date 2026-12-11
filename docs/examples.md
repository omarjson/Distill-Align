# Examples

Six runnable scripts and a realistic sample corpus. Two of them need no API key,
so you can see the whole dataset pipeline work before signing up for anything.

## The example set

| Script | Needs a key | Stage | What it shows |
|---|---|---|---|
| `01_basic_ingest.py` | no | ingest | mixed corpus → chunks, with per-file statistics |
| `02_synthesize_openai.py` | yes | synthesize | chunks → conversations with a real teacher |
| `03_export_formats.py` | no* | export | four formats + split + card + validation |
| `04_custom_prompts.py` | yes | synthesize | custom Jinja system/user prompts |
| `05_full_pipeline.py` | yes | all | init → ingest → synthesize → export |
| `06_evaluate_and_export.py` | **no** | evaluate + export | judged dataset → gate → pairs → 12 formats |

\* uses the `conversations.json` written by `02`.

```bash
# Offline: no key, no network
python examples/01_basic_ingest.py
python examples/06_evaluate_and_export.py

# With a provider
export OPENAI_API_KEY=sk-...
python examples/05_full_pipeline.py
```

## The sample corpus

| File | Lines / rows | Why it is there |
|---|---|---|
| `sample_data/example.md` | 59 | short guide: headings, list, code fence |
| `sample_data/architecture_notes.md` | 59 | technical note with a table and a status model |
| `sample_data/retry_utils.py` | 90 | real module: constants, class, async helpers |
| `sample_data/model_matrix.csv` | 18 | teacher table with prices, context, lifecycle |
| `sample_chunks.json` | 4 chunks | ingestion output, hand-checkable |
| `sample_conversations.json` | 8 conversations | judged, with a score gap per chunk |

The conversations cover four source chunks, each with a high-scoring and a
low-scoring answer. That gap is what the preference generator needs, so
`06_evaluate_and_export.py` can produce `preference`, `dpo`, `orpo`, `kto` and
`grpo` files without any model call.

## What a chunk looks like

```json
{
  "id": "chunk-ingest-002",
  "content": "## Parse workers\n\nWorkers pull from the `parse` queue ...",
  "metadata": {
    "source_type": "markdown",
    "file_path": "examples/sample_data/architecture_notes.md",
    "file_name": "architecture_notes.md",
    "section_headers": ["Ingest service — architecture notes", "Parse workers"],
    "line_start": 18,
    "line_end": 32
  },
  "tokens": 148
}
```

Chunks carry the heading path, the file, and line ranges, so a generated answer
can always be traced back to the source.

## What a conversation looks like

```json
{
  "id": "conv-workers-001",
  "source_chunk_id": "chunk-ingest-002",
  "turns": [
    {"role": "user", "content": "How should parse workers retry a job?"},
    {"role": "assistant", "content": "Retries depend on the stage:\n\n- **Download**: ..."}
  ],
  "reasoning_trace": "The retry table maps one-to-one onto the stages ...",
  "confidence_score": 0.95,
  "judge_scores": {"overall": 9.1, "faithfulness": 9.5, "safety": 10.0}
}
```

`confidence_score` is the teacher's own estimate; `judge_scores` comes from the
optional LLM-as-judge pass. `reasoning_trace` is kept when the mode captures it
(`--mode distill`) and is `null` otherwise.

## What example 06 writes

```text
examples/output/
├── sample_dataset_<format>.<ext>   # one file per requested format
├── train/ val/ test/               # split copies (90 / 5 / 5)
├── sample_dataset_README.md        # HuggingFace dataset card
└── model/train*.py                 # Unsloth SFT / DPO / ORPO / KTO / GRPO scripts
```

The script prints the exact path of every file it writes, and the validation step
checks each one, so you do not have to guess the naming.

## Adapting an example

- **Point at your data** — change `source_dir` in `01_basic_ingest.py`, or run
  the CLI: `distill-align ingest --source ./your-docs`.
- **Change the teacher** — `SynthesisConfig(model_name=...)`; valid IDs come from
  `distill-align models`.
- **Change the mode** — `--mode` / `conversation_mode` (`qa`, `debug`,
  `evol_instruct`, `rag_qa`, `tool_call`, `constitutional`, `distill`, ...).
- **Skip the key** — use Ollama (`provider="ollama"`, model `qwen3:30b`) or run
  the offline examples.
