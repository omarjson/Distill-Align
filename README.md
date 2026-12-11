<img src="docs/assets/logo.svg" alt="Distill-Align — the structured reasoning extraction factory" width="640">

[![Python 3.11–3.14](https://img.shields.io/badge/python-3.11%E2%80%933.14-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/omarjson/Distill-Align/actions/workflows/ci.yml/badge.svg)](https://github.com/omarjson/Distill-Align/actions/workflows/ci.yml)
[![Docs](https://github.com/omarjson/Distill-Align/actions/workflows/docs.yml/badge.svg)](https://omarjson.github.io/Distill-Align/)
[![Release](https://img.shields.io/github/v/release/omarjson/Distill-Align.svg)](https://github.com/omarjson/Distill-Align/releases/latest)
[![Security](https://github.com/omarjson/Distill-Align/actions/workflows/security-scan.yml/badge.svg)](https://github.com/omarjson/Distill-Align/actions/workflows/security-scan.yml)

**Turn the documents and code you already own into fine-tuning datasets.** Distill-Align
runs your material through frontier reasoning models as teachers, keeps the useful
reasoning, filters the guesses with a judge, and writes datasets in the formats
training tools expect — with the Unsloth training script next to them.

```bash
distill-align ingest    --source ./docs --output chunks.json
distill-align synthesize --input chunks.json --output conversations.json --judge
distill-align export    --input conversations.json --format hf_messages --split
```

🌐 **العربية**: [README.ar.md](README.ar.md) · 📖 **Docs**: [omarjson.github.io/Distill-Align](https://omarjson.github.io/Distill-Align/) · [Architecture](docs/architecture.md) · [Use cases](docs/use-cases.md) · [Comparison](docs/comparison.md) · [Benchmarks](docs/benchmarks.md) · [Testing](docs/testing.md) · [Models](docs/models.md)

---

![Distill-Align pipeline](docs/assets/pipeline.svg)

## Why Distill-Align

- **The three stages are files.** `chunks.json` and `conversations.json` sit
  between the stages, so you can inspect, diff, edit or replace any step with a
  script. Nothing is locked inside a Python object graph.
- **One catalog is the truth.** Model IDs, prices, context windows, lifecycle
  status and the token-limit parameter live in `synthesis/models/catalog.py`;
  the CLI, TUI, cost tracker and provider registry all read it. `distill-align
  models` prints it.
- **Provider parity without SDKs.** Every client is a small `httpx` wrapper with
  strict structured output mapped per provider (OpenAI `json_schema`, Anthropic
  `output_config`, Gemini `responseSchema`, Ollama `format`, vLLM `guided_json`).
- **Dataset engineering is included.** Cache, resumable checkpoints, dedup,
  validation, train/val/test split, contamination proxy, dual-judge and a
  dataset card are part of the pipeline, not notebook recipes.
- **The TUI is the CLI.** Forms, templates and the wizard pre-fill from the same
  registry and catalog the CLI uses, so the two cannot drift.

## At a glance

| | |
|---|---|
| **Version** | 1.0.0 (first GitHub Release; install from its wheel or from git) |
| **Distribution** | GitHub Releases only — wheel + sdist attached to each release (no PyPI package) |
| **Python** | 3.11, 3.12, 3.13, 3.14 (Linux, macOS, Windows) |
| **Providers** | 14 built-in (OpenAI, Anthropic, Gemini, Azure, Ollama, vLLM, Qwen, OpenRouter, LiteLLM, Together, Groq, Mistral, DeepSeek, Cohere) + custom |
| **Teacher models** | A single catalog with December-2026 IDs, prices, context windows and lifecycle status |
| **Export formats** | 14 (ShareGPT, Alpaca, ChatML, HF messages, JSONL, Parquet, preference, DPO, ORPO, KTO, GRPO, agent, RAG-QA, conversation) |
| **Tests** | Unit, property, integration, TUI pilot, benchmarks — 3 OS × Python 3.11–3.14 |
| **License** | MIT |

## What it does

| Stage | Command | What comes out |
|---|---|---|
| **Ingest** | `distill-align ingest` | One row per section: heading path, file, line range, table-serialised text, optional PII redaction |
| **Synthesize** | `distill-align synthesize` | Multi-turn Q&A (or instruction, RAG-QA, tool-call, safety, distillation traces) with confidence and judge scores |
| **Evaluate** | `distill-align evaluate` | A pass/fail gate with no LLM calls — valid rate, confidence, contamination |
| **Export** | `distill-align export` | 14 formats, splits, dataset card, Unsloth `train*.py` scripts |

### Ingestion

10 loaders (Markdown, PDF, DOCX, HTML, CSV, JSON, Jupyter, code in 11 language
families, text, web pages, plus optional Docling), 7 chunkers (markdown, code,
recursive, semantic, parent-child, late, auto), table row-sentence serialisation,
heading context, dedup and a PII/secret scanner.

### Synthesis

14 providers, 10 conversation modes (`default`, `teach`, `debug`, `review`,
`qa`, `explain`, `evol_instruct`, `rag_qa`, `tool_call`, `constitutional`,
`distill`), async worker pool with retry and rate limiting, content cache,
resumable checkpoints, optional LLM-as-judge with 7 rubrics and a dual-judge
gate + audit.

### Dataset engineering

Validation, dedup, quality scoring, train/val/test split, dataset card,
preference pair generation (DPO, ORPO, KTO, GRPO), streaming JSONL, Parquet, and
an optional HuggingFace Hub push.

## Use cases

| You want to… | Mode | Output |
|---|---|---|
| Answer questions about your docs | `qa` / `teach` / `explain` | `hf_messages`, `sharegpt` |
| Explain and debug your codebase | `debug` / `review` | `chatml`, `hf_messages` |
| Train a grounded RAG answerer | `rag_qa` | `rag_qa` (also a retrieval eval set) |
| Teach tool calling | `tool_call` | `agent` |
| Make safety behaviour explicit | `constitutional` | `sharegpt`, `preference` |
| Capture a teacher's reasoning | `distill` | `hf_messages` |
| Build DPO/ORPO/KTO/GRPO data | any + `--judge` | `preference`, `dpo`, `orpo`, `kto`, `grpo` |
| Redact before the teacher sees it | — + `--scan-pii` | redacted `chunks.json` |
| Distill a frontier model into 8B | `distill` | dataset + `train.py` |

Ten worked scenarios with commands and artifacts: [docs/use-cases.md](docs/use-cases.md).

## How it compares

| | Distill-Align | distilabel | synthetic-data-kit | Curator | alignment-handbook | Unsloth |
|---|---|---|---|---|---|---|
| Shape | end-to-end CLI + TUI + API | composable library | CLI, vLLM-centric | composable library | training recipes | training library |
| Document loaders/chunkers | ✓ built in | partial | partial | — | — | — |
| Hosted providers | 14 | many | vLLM-first | vLLM/LiteLLM | via TRL | — |
| LLM judge | ✓ | ✓ (steps) | ✓ (curate) | — | — | — |
| Preference formats | ✓ DPO/ORPO/KTO/GRPO | partial | partial | — | trains them | trains them |
| Unsloth scripts | ✓ generated | — | — | — | — | ✓ |
| License | MIT | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 |

Distill-Align is the opinionated, end-to-end option. For arbitrary DAGs, huge
vLLM clusters or pure training, one of the others is the better tool — the full
matrix and "when to use what" are in [docs/comparison.md](docs/comparison.md).

## Benchmarks

The suite measures the local half of the pipeline: loading, chunking,
formatting, validation and exporting every format from a 200-document synthetic
corpus. Teacher latency is deliberately excluded.

```bash
make bench
poetry run pytest tests/benchmarks --benchmark-only --benchmark-json bench.json --no-cov
```

Every push to `main` runs the suite; the job posts a Markdown table of
`min / mean / median / max` to its summary and uploads `benchmark-results`.
Methodology, corpus sizes and how to compare runs across machines:
[docs/benchmarks.md](docs/benchmarks.md).

## Examples

| Script | Needs a key | Shows |
|---|---|---|
| `01_basic_ingest.py` | no | ingest the sample corpus, print statistics |
| `02_synthesize_openai.py` | yes | chunks → conversations with a teacher |
| `03_export_formats.py` | no* | four formats + split + card + validation |
| `04_custom_prompts.py` | yes | custom Jinja prompts |
| `05_full_pipeline.py` | yes | init → ingest → synthesize → export |
| `06_evaluate_and_export.py` | **no** | eval gate → preference pairs → 12 formats |

\* uses the output of `02`.

```bash
# Offline tour — no key needed
python examples/01_basic_ingest.py
python examples/06_evaluate_and_export.py
```

Sample data included: 4 documents (Markdown, Python, CSV, text), 4 pre-built
chunks and 8 judged conversations with a score gap, so the offline examples
exercise evaluate, preference, DPO, KTO and GRPO without spending a token.
Details and output shapes: [docs/examples.md](docs/examples.md).

## Installation

Distill-Align is distributed through **GitHub Releases** (there is no PyPI
package). Install the wheel attached to the latest release, or straight from the
repository:

```bash
# From the release wheel (download it from the Releases page first)
pip install "distill_align-1.0.0-py3-none-any.whl"

# Or straight from the repository (latest main)
pip install "git+https://github.com/omarjson/Distill-Align.git"

# Optional extras travel with a direct reference
pip install "distill-align[parquet] @ git+https://github.com/omarjson/Distill-Align.git"
pip install "distill-align[all] @ git+https://github.com/omarjson/Distill-Align.git"
```

Extras: `parquet`, `hub`, `pii`, `embeddings`, `gateway`, `eval`, `docling`,
`serve`, `mcp`, and `all`.

### Update / uninstall / verify

```bash
pip install --upgrade "git+https://github.com/omarjson/Distill-Align.git"
pip uninstall distill-align

distill-align --version
distill-align --help
```

## Docker

```bash
docker build -t distill-align .

docker run --rm -v "$(pwd):/app" distill-align --help

docker run --rm \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/output:/app/output" \
  -e OPENAI_API_KEY="sk-..." \
  distill-align synthesize \
    --input /app/data/chunks.json \
    --output /app/output/conversations.json \
    --provider openai \
    --model gpt-6.1-terra
```

## Quick start

```bash
# Ingest and process data
distill-align ingest --source ./my-docs --output ./chunks.json

# List what this install knows (IDs, prices, context, lifecycle)
distill-align models
distill-align models --provider anthropic --legacy

# Synthesize conversations (with judge evaluation)
distill-align synthesize \
    --input ./chunks.json \
    --output ./conversations.json \
    --provider openai \
    --model gpt-6.1-terra \
    --judge \
    --judge-model gpt-6-luna

# Quality gate (no LLM, CI-friendly)
distill-align evaluate --input ./conversations.json --threshold 0.5

# Export to training format (with splits and a dataset card)
distill-align export \
    --input ./conversations.json \
    --format hf_messages \
    --output-dir ./dataset \
    --split --card

# Preference pairs for DPO/ORPO/KTO/GRPO
distill-align export \
    --input ./conversations.json \
    --format preference,dpo,kto,grpo \
    --output-dir ./preference

# Serve the REST API (requires the serve extra)
distill-align serve --port 8000

# Launch TUI
distill-align tui
```

## Configuration

Three layers, highest priority first: CLI arguments, `DISTILL_*` environment
variables, then a YAML/TOML file generated by `distill-align init`.

```bash
export DISTILL_LLM_PROVIDER=openai
export DISTILL_LLM_MODEL=gpt-6.1-terra
export DISTILL_LLM_API_KEY=sk-...
export DISTILL_LOG_LEVEL=INFO
```

| Variable | Required for | Description |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI / Azure | OpenAI API key |
| `ANTHROPIC_API_KEY` | Anthropic | Anthropic API key |
| `GOOGLE_API_KEY` / `GEMINI_API_KEY` | Google Gemini | Google AI Studio key (either name) |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI | Azure resource key |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI | Azure endpoint URL |
| `DASHSCOPE_API_KEY` | Qwen | Alibaba DashScope key |
| `DEEPSEEK_API_KEY` | DeepSeek | DeepSeek API key |
| `MISTRAL_API_KEY` | Mistral | Mistral La Plateforme key |
| `OPENROUTER_API_KEY` / `LITELLM_API_KEY` / `TOGETHER_API_KEY` / `GROQ_API_KEY` / `COHERE_API_KEY` | Gateways | Gateway keys |
| `DISTILL_LLM_API_KEY` | Any provider | Generic override (takes precedence) |

Ollama and vLLM need no key by default (add `DISTILL_LLM_API_KEY` for a vLLM
server behind auth). Full reference: [docs/configuration.md](docs/configuration.md).

## Supported providers

| Provider | SDK-free | Structured output | Auth |
|---|---|---|---|
| OpenAI | ✓ | ✓ (strict `json_schema`) | API key |
| Anthropic | ✓ | ✓ (`output_config`, GA) | API key |
| Google Gemini | ✓ | ✓ (`responseSchema`) | API key |
| Azure OpenAI | ✓ | ✓ | API key or Entra ID (OAuth2) |
| Alibaba Qwen | ✓ | ✓ (OpenAI-compatible) | `DASHSCOPE_API_KEY` |
| DeepSeek | ✓ | ✓ (OpenAI-compatible) | API key |
| Mistral | ✓ | ✓ (OpenAI-compatible) | API key |
| OpenRouter / LiteLLM / Together / Groq / Cohere | ✓ | ✓ (gateway) | API key |
| Ollama | ✓ | ✓ (schema `format`) | None (local) |
| vLLM | ✓ | ✓ (`guided_json`) | None / API key |

### Production defaults

| Provider | Default model | Provider | Default model |
|---|---|---|---|
| `openai` | `gpt-6.1-terra` | `deepseek` | `deepseek-flash` |
| `anthropic` | `claude-sonnet-5-5` | `mistral` | `mistral-small-latest` |
| `gemini` | `gemini-4-hydrogen` | `qwen` | `qwen3.8-flash` |
| `azure` | `gpt-6.1-terra` | `ollama` | `qwen3:30b` |
| `openrouter` | `qwen/qwen3-30b-a3b` | `vllm` | `meta-llama/Llama-4-Scout-17B-16E-Instruct` |
| `litellm` | `gpt-6.1-terra` | `together` | `meta-llama/Llama-4-Scout-17B-16E-Instruct` |
| `groq` | `llama-3.3-70b-versatile` | `cohere` | `command-r-plus` |

Every ID, price, context window and lifecycle status lives in
`synthesis/models/catalog.py`; [docs/models.md](docs/models.md) mirrors it and
`distill-align models` prints it.

## Export formats

| Format | Extension | Description |
|---|---|---|
| `hf_messages` | `.jsonl` | HuggingFace messages format (JSONL recommended) |
| `jsonl` | `.jsonl` | Generic JSON Lines (streaming-capable) |
| `parquet` | `.parquet` | Columnar format (requires `pyarrow`) |
| `sharegpt` | `.json` | ShareGPT conversation format |
| `alpaca` | `.json` | Alpaca instruction format |
| `chatml` | `.json` | ChatML markup format |
| `conversation` | `.json` | Raw conversation schema export |
| `preference` | `.json` | DPO preference pairs (requires judge scores) |
| `dpo` / `orpo` | `.json` | DPO / ORPO triples (score-aware when judged) |
| `kto` | `.json` | KTO unpaired rows (`prompt/completion/label`) |
| `grpo` | `.json` | GRPO groups (`prompt/completions/rewards`) |
| `agent` | `.json` | Agent / tool-call trajectories |
| `rag_qa` | `.json` | Grounded RAG-QA rows (doubles as retrieval eval) |

## Testing

The suite runs on Linux, macOS and Windows for Python 3.11–3.14, needs no API
key, and mocks every teacher call. See [docs/testing.md](docs/testing.md).

| Area | Command | What it proves |
|---|---|---|
| Unit | `pytest tests/unit` | loaders, chunkers, formatters, judge, worker, cache, CLI, catalog, MCP |
| Property | `pytest tests/property` | schema invariants with Hypothesis |
| Integration | `pytest tests/integration` | ingest → synthesize (mocked) → export on temp dirs |
| TUI pilot | `pytest tests/unit/test_tui_pilot.py` | presses the real Run buttons headlessly |
| Benchmarks | `make bench` | loading, chunking, every formatter, validation |
| Screenshots | `make screenshots` | regenerates the images in the docs from real runs |

```bash
poetry install --with dev,benchmark,property
poetry run pytest                  # everything CI runs
poetry run pytest tests/unit -k catalog
```

Coverage is enforced at 40 % by `pytest-cov`, and CI uploads the HTML/XML
report. Dependencies are refreshed weekly by Dependabot; the lockfile is
regenerated by the `Lockfile` workflow whenever `pyproject.toml` changes.

![Distill-Align TUI dashboard](https://raw.githubusercontent.com/omarjson/Distill-Align/main/docs/assets/screenshots/tui-dashboard.svg)

![distill-align CLI help](https://raw.githubusercontent.com/omarjson/Distill-Align/main/docs/assets/screenshots/cli-help.svg)

## Project structure

This project follows a **modular monolith** architecture; see
[docs/architecture.md](docs/architecture.md).

![Architecture](docs/assets/architecture.svg)

```text
distill-align/
├── src/distill_align/     # Core application package
│   ├── core/              # Config, schemas, logging, caching, checkpointing, PII
│   ├── ingestion/         # Data loaders and chunkers (PDF, DOCX, HTML, code, etc.)
│   ├── synthesis/         # LLM clients, worker pool, prompts, judge, cost tracking
│   │   └── models/        # Provider clients + catalog (single source of truth)
│   ├── exporter/          # Formatters, validator, splitter, preference generator
│   │   └── formatters/    # Output format converters (JSONL, Parquet, ShareGPT, ...)
│   ├── tui/               # Textual terminal UI (dashboard, wizard, pre-flight)
│   └── cli/               # Typer CLI entry points
├── tests/                 # unit / property / integration / benchmarks / screenshots
├── examples/              # runnable scripts + sample corpus and judged data
└── docs/                  # Documentation (MkDocs)
```

## Development

```bash
poetry install --with dev,benchmark,property

poetry run pytest          # tests (CI parity)
poetry run ruff check src/ tests/
poetry run ruff format src/ tests/
poetry run mypy src/

make test                  # same, via the Makefile
make bench                 # benchmarks
make screenshots           # regenerate docs/assets/screenshots
make lock                  # regenerate poetry.lock
```

`python = ">=3.11,<4.0"`; CI tests 3.11 to 3.14.

## Roadmap

- More loaders (EPUB, LaTeX) and a code repo walker that respects `.gitignore`.
- Prompt/template registry so teams can share modes without forking.
- Optional embedding-based dedup at export time (the `embeddings` extra exists).
- A compiled dataset diff view in the TUI.

Ideas and votes: [Discussions](https://github.com/omarjson/Distill-Align/discussions).

## Contributing & security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Everyone
interacting with the project is expected to follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

## License

MIT License — see [LICENSE](LICENSE) for details.