# Changelog

All notable changes to Distill-Align will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.0.0] - 2026-12-15

First stable release and first GitHub Release. It bundles the unpublished 0.2.0
and 0.3.0 work, drops the PyPI package in favour of release wheels, rebuilds
the dependency set, and rewires the model catalog to the December-2026 lineup.

### Fixed

- **The repository could not be installed from its own lockfile**: `poetry.lock`
  was generated from the 0.1.x manifest (extras only `hub`/`parquet`, no
  `fastapi`/`fastmcp`/`litellm`/`docling`/`rail` dependencies), so every CI job
  failed at `poetry install`. The lockfile is regenerated and a `Lockfile`
  workflow now keeps it in step with `pyproject.toml`.
- **Model rows were duplicated** in the catalog (`qwen3.8-max`, `mistral-small-latest`),
  so the later block silently won. `tests/unit/test_catalog.py` now parses the
  source and fails on duplicate keys.
- **`gpt-6.x` requests sent the wrong token-limit key**: `OpenAIClient` guessed
  from a name prefix (`o1`/`o3`/`o4`/`gpt-5`) and fell through to `max_tokens`,
  which reasoning-era models reject. The catalog now records `tokens_param` per
  model and the clients read it; the gateway sends one key instead of both.
- TUI forms, templates and the wizard hard-coded `gpt-5-mini`; they now pre-fill
  the catalog's production default (`DEFAULT_MODEL`).
- Documentation, `mkdocs.yml`, `CITATION.cff`, the dataset card and the gateway
  headers pointed at three different owners (`o69dn`, `omargargoum`); everything
  now says `omarjson/Distill-Align`, which fixes the 404 documentation site.
- `docs/guides/contributing.md` referenced a test file that does not exist.

### Changed

- **Dependencies moved to the current majors**: Textual 0.58 → 8.2, typer
  0.26 → 0.29 (vendored Click, pydantic-backed), pypdf 4.3 → 7.2, httpx 0.28,
  ruff 0.9 → 0.17, mypy 1.x → 2.3, pytest 9.1, pytest-cov 5 → 7,
  pytest-benchmark 5.2, fastmcp 2 → 4.2, huggingface-hub 0.23 → 1.23,
  pyarrow 25, numpy 2. Python 3.11–3.14 are supported and tested.
- **MCP registration works on FastMCP 2, 3 and 4** (`add_tool`, decorator
  factory and the legacy call form, in that order).
- **CI**: single install step per job, dependency caching, `poetry check`,
  matrix 3.11–3.14 on Linux/macOS/Windows, a screenshots job, a coverage
  artifact, and Actions moved to `checkout@v7`, `upload-artifact@v7`,
  `download-artifact@v8`, `upload-pages-artifact@v5`, `codeql-action@v4`,
  `dependency-review-action@v5`.

### Removed

- **PyPI packaging and publishing.** The package is distributed through GitHub
  Releases only: the `Release` workflow builds the wheel and sdist, smoke-tests the
  wheel, and attaches both to the release (no `pypa/gh-action-pypi-publish`, no
  trusted publisher, no `make publish`). Install from a release wheel or with
  `pip install "git+https://github.com/omarjson/Distill-Align.git"`; extras use a
  direct reference. The PyPI version badge and the PyPI links in the docs are gone.
- **The PyPI update check.** `check_pypi_version()` became
  `check_latest_version()`, which reads the latest GitHub Release, and the CLI/TUI
  messages point at the Releases page instead of `pip install --upgrade`.

### Added

- **`distill-align models`** — prints the catalog (IDs, prices, context,
  lifecycle) with `--provider` and `--legacy` filters.
- **December-2026 model catalog**: GPT-6.2 Astra/Sol, GPT-6.1 Terra, GPT-6 Luna;
  Claude Fable 5.2 / Mythos 5.2 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5; Gemini 4
  Carbon/Neon/Hydrogen; Qwen 3.8 Max / Flash, 3.7 Plus; DeepSeek flash (V4.1,
  peak/off-peak) and V4-Pro; Mistral Large 4 / Small 4 / Magistral / GLM 5.4;
  every retired ID kept as `legacy` with its vendor redirect as successor.
- **Capability flags in the catalog** (`tokens_param`, `supports_thinking`,
  `max_output`) so clients no longer infer behaviour from model names.
- **`docs/architecture.md`** — data path, module map, the three shared
  contracts, how a synthesis run is wired, and the extension points.
- **`docs/testing.md`** — what each test area covers, how to run it, what is
  mocked, the coverage gate, the CI job table and a screenshot gallery.
- **Screenshots generated from real runs** (`tests/screenshots/`, `make screenshots`):
  the Textual app writes its own SVG through `export_screenshot()` and the CLI
  is recorded through a Rich console; CI commits them and fails a PR when they
  drift.
- **Catalog tests** (duplicates, complete rows, provider defaults, aliases,
  pricing, token-limit key, thinking flags, gateway IDs), MCP registration
  tests, and CLI tests for `models`.
- **Project branding and documentation**: an SVG logo (wordmark + mark), a
  pipeline diagram, an architecture diagram, MkDocs logo/favicon, a rewritten
  README with use cases, comparison, benchmarks and examples, and new pages
  `docs/use-cases.md`, `docs/comparison.md`, `docs/benchmarks.md` and
  `docs/examples.md`.
- **A realistic sample corpus and offline examples**: three new sample documents
  (Markdown note with a table, Python module, 18-row model CSV), 4 pre-built
  chunks, 8 judged conversations with a score gap, and
  `examples/06_evaluate_and_export.py`, which runs the eval gate, builds
  preference pairs and exports 12 formats without an API key.
- **Corpus benchmark** (`tests/benchmarks/test_corpus.py`): 200 generated
  documents through ingest, every formatter and validation; the benchmark job
  now posts a min/mean/median/max table to its run summary and installs
  `pyarrow` so Parquet is included.
- **`ingest --chunker` and `--scan-pii`**: the ingestion config could already do
  both, but the CLI had no flags for them; unknown chunkers now exit with the
  list of valid names.

### Security

- Bandit, pip-audit and dependency review run on every change; the Safety scan
  is advisory (it now needs an account) instead of failing silently.

## [0.3.0] - 2026-09-03

### Changed (model refresh — the "alive again" release)

- **86-model catalog** (`src/distill_align/synthesis/models/catalog.py`, Sep-2026):
  GPT-5.6 Sol/Terra/Luna, GPT-5.5/5.4, Claude Fable 5 / Opus 4.8 / Sonnet 5 / Haiku 4.5,
  Gemini 3.8/3.6/3.5 Flash + 3.1 Pro, Qwen3-Max/Coder-Next/3.8-Max/3.5/3.6 tiers,
  Llama 4 Scout/Maverick, DeepSeek V4 Flash/Pro/Vision, Mistral Large 3 / Medium 3.5 /
  Small / Codestral, gpt-oss, Gemma 4 — corrected official prices, contexts, aliases
- Pricing/registry now read from the catalog (single source of truth); corrected
  Claude 4.x prices (Opus 4.8 $5/$25, Sonnet 5 $2/$10, Haiku 4.5 $1/$5)
- **New defaults**: synthesis `gpt-5-mini`, Unsloth training `Qwen/Qwen3-8B`,
  Ollama `qwen3:30b`, per-provider production defaults; CLI/TUI/templates/docs updated
- **New provider**: `qwen` (Alibaba DashScope OpenAI-compatible, `DASHSCOPE_API_KEY`)
- Unsloth builders rewritten to the **current API** (`PatchDPOTrainer`, `DPOConfig` /
  `ORPOConfig` / `KTOConfig`, `SFTConfig`, GRPO + vLLM rollouts); export auto-generates
  matching `train_dpo/orpo/kto/grpo.py` scripts; new LoRA targets (deepseek, mixtral, gpt-oss)
- Docs: new **Models & Pricing** page (`docs/models.md` + nav), refreshed home /
  getting-started / CLI reference / changelog; fixed programmatic-usage example

### TUI (dashboard fully rewired)

- All dropdowns derive from the backend (registry / catalog / `ConversationMode` /
  `FORMATTER_MAP` / `IngestionConfig`): 14 providers, 10 modes, 14 formats, 7 chunkers
- New **chunker selector** (Ingest + Full Pipeline tabs), new **Evaluate quality gate**
  (Validate tab: thresholds + PASS/FAIL + results table), fixed Unsloth model id
- CLI + TUI synthesis unified through `pipeline.synthesize_batch` (modes now get
  scaffold + judge + cache + checkpoint everywhere; removed duplicated builder branches)
- New `tui/options.py` source-of-truth helpers + 26 TUI tests (incl. Textual pilot mount)

## [0.2.0] - 2026-09-03

Revival release: 2026 model/practice modernization. Fully backwards-compatible
(all v0.1 defaults, CLIs, schemas, and formats unchanged; new behavior is opt-in).

### Added
- **Providers**: OpenRouter, LiteLLM proxy, Together, Groq, Mistral, DeepSeek, Cohere
  registry entries + `GatewayClient` (attribution headers, provider routing, guided_json passthrough)
- **Pricing**: GPT-5 family, Claude Opus 4.8/Sonnet 5/Haiku 4.5, Gemini 3.x, Qwen3, DeepSeek,
  Llama 4 gateway ids, `MODEL_ALIASES`, cached/reasoning-token tolerant usage recording
- **Structured outputs**: strict `json_schema` builder + per-provider mapping
  (OpenAI strict + `max_completion_tokens`, Anthropic `output_config`, Gemini `responseSchema`,
  Ollama schema `format`, vLLM `guided_json`); refusal field; code-fence stripping
- **Ingestion**: `SemanticChunker`, `ParentChildChunker`, `LateChunker` (+ `chunker` config),
  `HashEmbedder`/`OpenAIEmbedder` + cosine dedup helpers, table row-sentence serialization,
  contextual prefix, `DoclingLoader` with graceful fallback, broader code-definition patterns
- **Synthesis**: 5 new `ConversationMode`s (evol_instruct, rag_qa, tool_call, constitutional, distill),
  `conversation_mode` pipeline routing, `async_retry` helper
- **Judge v2**: rubric library (faithfulness, groundedness), custom prompts, score normalization,
  dual-judge (gate + audit + agreement), n-gram contamination proxy
- **Eval**: `synthesis/eval.py` harness (valid rate, confidence, judge mean, contamination gate)
  + `distill-align evaluate` CLI command
- **Export**: kto/grpo/agent/rag_qa/dpo/orpo formats, score-aware DPO ordering, `PreferenceGenerator`
  kto/orpo/grpo converters, shared `BaseFormatter.load`, Unsloth DPO/ORPO/KTO + GRPO script builders
- **Platform (lite)**: `serve.py` (FastAPI factory + MCP tools), `distill-align serve` command,
  OTel-compatible `telemetry.span` hook; new extras: pii/embeddings/gateway/eval/docling/serve/mcp
- **PII**: Anthropic/OpenAI/OpenRouter key patterns, Luhn validation for credit cards,
  optional Presidio NER pass (`pii` extra)
- **Cache**: canonical `make_canonical_key`/`make_key_for_item` (immune to dict ordering);
  worker uses canonical keys (legacy `make_key` kept)

### Fixed
- `ExportPipeline.validate_export` now works for all JSON formats (shared `BaseFormatter.load`)
- Gateway provider ids (`openai/gpt-5-mini`, `meta-llama/...:free`) resolve pricing correctly
- Reasoning/cached token details no longer double-count usage totals

### Added
- Unit tests for the PII filter, pruner, judge, conversation builder, ingestion pipeline, and preference formatter (coverage 43% → 50%)

### Fixed
- PII filter import crash caused by an inline `(?i)` regex flag in the middle of the bearer-token pattern, which broke the `scan_pii` ingestion path

## [0.1.1] - 2026-06-18

### Fixed
- Fixed Textual `_auto_refresh` attribute conflict
- Fixed mypy type errors across multiple modules
- Fixed ruff SIM108 ternary formatting
- Fixed CI: ruff, mypy, mkdocs warnings, benchmark `--no-cov`, TUI skip in non-TTY
- Fixed Bandit skips, install groups, docs, TUI test

### Added
- Cost tracking and streaming JSONL/Parquet export
- CLI `cost-report` command for usage estimation
- `--max-tokens` option for LLM call token limits
- Arabic README translation

## [0.1.0] - 2026-06-16

### Added
- **Ingestion pipeline** with 9 file loaders (Markdown, PDF, DOCX, HTML, Jupyter, JSON, CSV, Code, Text)
- **Synthesis pipeline** with 6 LLM providers (OpenAI, Anthropic, Gemini, Azure, Ollama, vLLM)
- **Socratic Transformer** — converts raw content into multi-turn Q&A conversations
- **Scaffold Action** — cleans and extracts structured content from assistant responses
- **LLM-as-Judge evaluation** — automated quality scoring on 5 criteria
- **DPO preference pair generation** for Direct Preference Optimization training
- **Export pipeline** with 7 output formats (ShareGPT, Alpaca, ChatML, HuggingFace, JSONL, Parquet, Conversation)
- **Streaming export** for large datasets without full memory load
- **Dataset validation** — structural checks, quality scoring, deduplication, and statistics
- **PII filtering** — detects and redacts secrets and personal information
- **Job management** with checkpoint/resume for crash recovery
- **TUI dashboard** with real-time monitoring via Textual
- **Unsloth integration** — auto-generated training scripts
- **Security scanning** — Bandit, Safety, pip-audit, CodeQL, dependency review
- **CI/CD** — lint, type-check, test matrix (3 Python versions), security scan, docs deploy
