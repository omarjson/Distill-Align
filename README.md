# Distill-Align

[![Python 3.11–3.14](https://img.shields.io/badge/python-3.11%E2%80%933.14-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/omarjson/Distill-Align/actions/workflows/ci.yml/badge.svg)](https://github.com/omarjson/Distill-Align/actions/workflows/ci.yml)
[![Docs](https://github.com/omarjson/Distill-Align/actions/workflows/docs.yml/badge.svg)](https://omarjson.github.io/Distill-Align/)
[![Release](https://img.shields.io/github/v/release/omarjson/Distill-Align.svg)](https://github.com/omarjson/Distill-Align/releases/latest)
[![Security](https://github.com/omarjson/Distill-Align/actions/workflows/security-scan.yml/badge.svg)](https://github.com/omarjson/Distill-Align/actions/workflows/security-scan.yml)

> **Distill-Align: The Structured Reasoning Extraction Factory**
>
> A CLI/Python framework that automates the generation of high-quality, fine-tuning datasets from raw domain data. It utilizes high-context frontier reasoning models as teachers, captures their deep thinking traces, and filters/prunes those traces into highly structured instruction-following formats optimized for fine-tuning.

🌐 **العربية**: [README.ar.md](README.ar.md) — الترجمة العربية لهذا الدليل.

📖 **Documentation**: [omarjson.github.io/Distill-Align](https://omarjson.github.io/Distill-Align/) · [Architecture](docs/architecture.md) · [Testing](docs/testing.md) · [Models & Pricing](docs/models.md)

---

## At a glance

| | |
|---|---|
| **Version** | 1.0.0 (first GitHub Release; install from its wheel or from git) |
| **Distribution** | GitHub Releases only — wheel + sdist attached to each release (no PyPI package) |
| **Python** | 3.11, 3.12, 3.13, 3.14 (Linux, macOS, Windows) |
| **Providers** | 14 built-in (OpenAI, Anthropic, Gemini, Azure, Ollama, vLLM, Qwen, OpenRouter, LiteLLM, Together, Groq, Mistral, DeepSeek, Cohere) + custom |
| **Teacher models** | A single catalog (`synthesis/models/catalog.py`) with December-2026 IDs, prices, context windows and lifecycle status — `distill-align models` |
| **Export formats** | 14 (ShareGPT, Alpaca, ChatML, HF messages, JSONL, Parquet, preference, DPO, ORPO, KTO, GRPO, agent, RAG-QA, conversation) |
| **Tests** | Unit, property, integration, TUI pilot, benchmarks — 3 OS × Python 3.11–3.14 |

## What it does

```text
Raw Files  ──▶  Ingestion  ──▶  Synthesis  ──▶  Export
(PDF, MD,       (chunking)     (LLM teacher)   (ShareGPT,
 Code, HTML)                                   Alpaca, ...)
```

- **Smart Ingestion** — async chunking with semantic-aware splitting for Markdown
  and code (PDF, DOCX, HTML, CSV, JSON, Jupyter, web pages too), plus semantic,
  parent-child (small-to-big) and late-contextual chunkers, table row-sentence
  serialization and an optional Docling parser.
- **Multi-provider Synthesis** — 14 providers behind one async worker pool, with
  strict structured outputs per provider, retries, rate limiting, a content cache
  and resumable checkpoints.
- **Socratic Transformer** — turns raw reasoning into multi-turn Q&A, with
  Evol-Instruct, RAG-QA (grounded), tool-call/agent traces, Constitutional
  safety and distillation-trace modes.
- **Scaffold Action Pruner** — strips conversational filler to extract pure
  tool-calling or structural output.
- **LLM-as-Judge** (optional) — quality scoring with confidence normalised 0–1,
  faithfulness/groundedness rubrics, dual-judge (gate + audit) and a
  `distill-align evaluate` CI gate with contamination checks.
- **Preference Generation** — DPO pairs, KTO labels, ORPO triples and GRPO groups
  with verifiable-reward stubs.
- **Export** — 14 formats, streaming JSONL for datasets larger than memory,
  Apache Parquet, train/validation/test splits, validation and Unsloth
  `train.py` / `train_dpo.py` / `train_orpo.py` / `train_kto.py` / `train_grpo.py`.
- **Cost tracking** — every request is counted and priced from the catalog, so
  `distill-align cost-report` matches what the provider will bill.
- **Rich TUI** — dashboard, wizard, pre-flight checks, templates and a live log.

### New in 1.0.0

- The repository is **installable again** (the lockfile was stale since 0.1.x), and
  a `Lockfile` workflow keeps `poetry.lock` in step with `pyproject.toml`.
- Dependencies moved to the **current majors**: Textual 8.2, typer 0.29, pypdf 7.2,
  httpx 0.28, ruff 0.17, mypy 2.3, pytest 9.1, fastmcp 4.2, huggingface-hub 1.23.
- The model catalog was refreshed to **December 2026**, with capability flags
  (`tokens_param`, `supports_thinking`, `max_output`) and the retired IDs kept as
  aliases. See [CHANGELOG.md](CHANGELOG.md).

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
# Update from the repository (or install the newer release wheel)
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

## Configuration

Three layers, highest priority first:

1. **CLI arguments** — flags passed at runtime
2. **Environment variables** — prefixed with `DISTILL_`
3. **Config file** — YAML/TOML generated via `distill-align init`

```bash
distill-align init
```

> 📖 Full configuration reference: [docs/configuration.md](docs/configuration.md)

### Quick env-only setup

```bash
export DISTILL_LLM_PROVIDER=openai
export DISTILL_LLM_MODEL=gpt-6.1-terra
export DISTILL_LLM_API_KEY=sk-...
export DISTILL_LOG_LEVEL=INFO
```

## Environment variables (API keys)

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
| `OPENROUTER_API_KEY` | OpenRouter | OpenRouter gateway key |
| `LITELLM_API_KEY` | LiteLLM proxy | Proxy key (none for a local proxy) |
| `TOGETHER_API_KEY` / `GROQ_API_KEY` / `COHERE_API_KEY` | Together / Groq / Cohere | Gateway keys |
| `DISTILL_LLM_API_KEY` | Any provider | Generic override (takes precedence) |

Ollama and vLLM need no key by default (add `DISTILL_LLM_API_KEY` for a vLLM
server behind auth).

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

# Export to training format
distill-align export \
    --input ./conversations.json \
    --format hf_messages \
    --output ./dataset

# Generate preference pairs for DPO training
distill-align export \
    --input ./conversations.json \
    --format preference \
    --output ./dpo-pairs

# Zero-LLM quality gate (CI-friendly) with contamination check
distill-align evaluate \
    --input ./conversations.json \
    --threshold 0.5

# Serve the REST API (requires the serve extra)
distill-align serve --port 8000

# Launch TUI
distill-align tui
```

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

| Provider | Default model |
|---|---|
| `openai` | `gpt-6.1-terra` |
| `anthropic` | `claude-sonnet-5-5` |
| `gemini` | `gemini-4-hydrogen` |
| `azure` | `gpt-6.1-terra` |
| `deepseek` | `deepseek-flash` |
| `mistral` | `mistral-small-latest` |
| `qwen` | `qwen3.8-flash` |
| `ollama` | `qwen3:30b` |
| `vllm` | `meta-llama/Llama-4-Scout-17B-16E-Instruct` |
| `openrouter` | `qwen/qwen3-30b-a3b` |
| `litellm` | `gpt-6.1-terra` |
| `together` | `meta-llama/Llama-4-Scout-17B-16E-Instruct` |
| `groq` | `llama-3.3-70b-versatile` |
| `cohere` | `command-r-plus` |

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
| Benchmarks | `pytest tests/benchmarks --benchmark-only --no-cov` | ingestion/formatting throughput |
| Screenshots | `make screenshots` | regenerates the images below from real runs |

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
make screenshots           # regenerate docs/assets/screenshots
make lock                  # regenerate poetry.lock
```

`python = ">=3.11,<4.0"`; CI tests 3.11 to 3.14.

## Contributing & security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).
Everyone interacting with the project is expected to follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

## License

MIT License — see [LICENSE](LICENSE) for details.
