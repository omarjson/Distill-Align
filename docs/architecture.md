# Architecture

<img src="assets/architecture.svg" alt="Distill-Align architecture: interfaces, pipelines, shared contracts, core and providers" width="100%">

Distill-Align is a **modular monolith**: one installable package (`distill_align`)
whose modules are wired by a small number of shared contracts (the Pydantic schemas
in `core/schemas.py` and the model catalog in `synthesis/models/catalog.py`).
Everything the CLI, the TUI and the library do runs through the same pipelines.

## The data path

```text
raw files ──▶ ingestion ──▶ DataChunk[] ──▶ synthesis ──▶ Conversation[] ──▶ exporter ──▶ dataset
   (PDF, MD,      (loaders +      (JSON)       (teacher LLM,     (JSON, with       (formatters,
    DOCX, HTML,    chunkers,                    worker pool,      judge scores)     validator,
    CSV, JSON,     tables)                       cache,                             splitter,
    code, web)                                   checkpoint)                        Unsloth)
```

Each stage is separate on purpose: the intermediate files are ordinary JSON, so
you can run a stage from the CLI, from Python, or hand-edit the file between
stages.

| Stage | Entry points | Output |
|---|---|---|
| Ingest | `distill-align ingest`, `ingestion.auto.AutoIngestionPipeline`, `ingestion.pipeline.IngestionPipeline` | `chunks.json` (`DataChunk`) |
| Synthesize | `distill-align synthesize`, `synthesis.pipeline.SynthesisPipeline.synthesize_batch` | `conversations.json` (`ConversationSchema`) |
| Evaluate | `distill-align evaluate`, `synthesis.eval.evaluate_conversations` | pass/fail report (CI gate) |
| Export | `distill-align export`, `exporter.pipeline.ExportPipeline.export` | formatter files + `train*.py` |

## Module map

```text
src/distill_align/
├── cli/            Typer commands — thin wrappers around the pipelines
├── tui/            Textual dashboard — reads the same registries, then calls the CLI helpers
│   ├── options.py   dropdown choices derived from registry / catalog / FORMATTER_MAP
│   ├── modes/       Simple/Expert mode + pipeline templates
│   └── widgets/     wizard, pre-flight modal, help overlay
├── core/
│   ├── schemas.py   DataChunk, ConversationSchema, IngestionConfig, SynthesisConfig, ExportConfig
│   ├── config.py    pydantic-settings (DISTILL_* env vars, .env)
│   ├── config_file.py  YAML/TOML config file, custom provider registration
│   ├── cache.py     content-addressed cache for synthesis responses
│   ├── checkpoint.py job checkpoints (resume a crashed run)
│   ├── pii_filter.py secret/PII detection and redaction
│   └── telemetry.py opt-in counters + OpenTelemetry/Langfuse span hooks
├── ingestion/
│   ├── loaders/     one loader per format (markdown, pdf, docx, html, csv, json,
│   │                jupyter, code, text, web) + optional Docling
│   ├── chunkers/    markdown, code, recursive, semantic, parent-child, late
│   ├── tables.py    table row-sentence serialization
│   └── pipeline.py  dispatch by file type, dedup, metadata
├── synthesis/
│   ├── pipeline.py  build clients, run the worker pool, attach judge scores
│   ├── worker.py    async pool with retries, rate limiting, checkpoints
│   ├── prompts/     Socratic / scaffold Jinja prompts
│   ├── judge.py     LLM-as-judge rubrics, dual-judge gate + audit
│   ├── eval.py      zero-LLM quality gate (CI `evaluate`)
│   ├── tokenizer.py tiktoken counts + cost from the catalog
│   └── models/      one client per wire protocol + the catalog
│       ├── catalog.py   model IDs, prices, context, lifecycle, aliases (source of truth)
│       ├── registry.py  provider metadata and defaults
│       ├── openai.py    OpenAI-compatible client
│       ├── anthropic.py Anthropic Messages client
│       ├── gemini.py    Gemini generateContent client
│       ├── azure.py     Azure OpenAI (API key or Entra ID)
│       ├── ollama.py    local Ollama
│       ├── vllm.py      local vLLM
│       └── gateway.py   gateways (OpenRouter, LiteLLM, Together, Groq, …)
└── exporter/
    ├── pipeline.py  format selection, file naming, Unsloth script generation
    ├── formatters/  one formatter per output format (sharegpt, alpaca, chatml, hf_messages,
    │                jsonl, parquet, preference, dpo, orpo, kto, grpo, agent, rag_qa)
    ├── validator.py structural checks, dedup, statistics
    ├── splitter.py  train/validation/test split
    ├── preference_generator.py DPO/ORPO/KTO/GRPO pairs from judge scores
    └── hub.py       HuggingFace Hub publishing
```

## Three contracts that keep it wired

1. **`core/schemas.py`** — every stage boundary is a Pydantic model
   (`DataChunk`, `ConversationSchema`) and every stage is configured by one
   (`IngestionConfig`, `SynthesisConfig`, `ExportConfig`). The CLI builds these
   from flags, the TUI from form widgets, Python callers directly.
2. **`synthesis/models/catalog.py`** — the only place model IDs, prices,
   context windows, lifecycle status and aliases live. `tokenizer.py` builds
   `MODEL_PRICING` from it, `registry.py` takes its defaults from it, the TUI
   pre-fills forms from it, and `token_limit_param()` decides whether a request
   sends `max_tokens` or `max_completion_tokens`.
3. **`exporter/formatters/base.py` + `FORMATTER_MAP`** — the set of export
   formats; the CLI validates against it and the TUI builds its dropdown from it.

## How a synthesis run works

```text
SynthesisPipeline.synthesize_batch(chunks)
  ├─ build the client for the configured provider (registry → client class)
  ├─ CostTrackingClient wraps it (counts tokens, prices them from the catalog)
  ├─ BatchWorker pool      max_concurrency workers, max_rpm limiter
  │    ├─ cache lookup     canonical key (provider/model/mode/chunk hash)
  │    ├─ retry w/ backoff on 429/5xx
  │    ├─ ConversationBuilder: Socratic / Evol-Instruct / RAG-QA / tool-call / …
  │    ├─ optional judge   gate score + audit score, stored on the conversation
  │    └─ checkpoint      every N completed items, so a crash resumes
  └─ ConversationSchema[] → exporter
```

Cache keys are canonical (`cache.make_canonical_key`), so re-running a stage with
the same inputs and model is free. Checkpoints live under the cache directory and
are listed by `distill-align jobs list`.

## Extending it

| Want to add | Do this |
|---|---|
| A model | Add a row to `MODEL_CATALOG` (and an alias if it replaces one) |
| A provider on an OpenAI-compatible endpoint | Register a `ProviderInfo` in `registry.py` or in a config file |
| A wire protocol | Subclass `BaseLLMClient`, then map `api_format` → class |
| A file format | Add a loader under `ingestion/loaders/` and register its suffix |
| A chunker | Add it to the `chunker` literal in `IngestionConfig` |
| An export format | Subclass `BaseFormatter` and add it to `FORMATTER_MAP` |
| A conversation mode | Add it to `ConversationMode` and route it in `ConversationBuilder` |

## Design rules

- **Stage boundaries are files.** Nothing carries state across stages except JSON.
- **Optional dependencies stay optional.** `fastapi`, `fastmcp`, `pyarrow`,
  `docling`, `presidio`, `litellm`, `deepeval`/`ragas` and `huggingface_hub`
  are extras; import them lazily and fail with a message naming the extra.
- **The catalog is the only price list.** Cost reporting never hard-codes a price.
- **The TUI is a client, not a second implementation.** It calls the same
  pipeline functions the CLI does.
- **A failing extra never breaks a run.** Telemetry, the update check and Hub
  publishing are best-effort and silent on failure.
