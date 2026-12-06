# Changelog

All notable changes to Distill-Align are documented here.

See also: [CHANGELOG.md](https://github.com/omarjson/Distill-Align/blob/main/CHANGELOG.md) on GitHub.

## [1.0.0] - 2026-12-15

First stable release and first GitHub Release (it bundles the unpublished 0.2.0
and 0.3.0 work; the PyPI package was dropped in favour of release wheels).

- **Installable again**: the lockfile was generated from the 0.1.x manifest, so
  every CI job failed at install. It is regenerated, and a `Lockfile` workflow
  keeps it in step with `pyproject.toml`.
- **Current stack**: Textual 8.2, typer 0.29, pypdf 7.2, httpx 0.28, ruff 0.17,
  mypy 2.3, pytest 9.1, fastmcp 4.2, huggingface-hub 1.23, pyarrow 25, numpy 2;
  Python 3.11–3.14 supported and tested.
- **December-2026 catalog**: GPT-6.2 Astra/Sol, GPT-6.1 Terra, GPT-6 Luna; Claude
  Fable 5.2 / Mythos 5.2 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5; Gemini 4
  Carbon/Neon/Hydrogen; Qwen 3.8 Max/Flash; DeepSeek flash (V4.1) and V4-Pro;
  Mistral Large 4 / Small 4 / Magistral / GLM 5.4 — retired IDs stay as `legacy`
  with the vendor's own redirect as successor.
- **Capability flags** (`tokens_param`, `supports_thinking`, `max_output`) fix the
  wrong token-limit key for `gpt-6.x`, and duplicate catalog rows are gone.
- **`distill-align models`** prints the catalog (`--provider`, `--legacy`).
- **Docs**: new [Architecture](architecture.md) and [Testing](testing.md) pages,
  testing screenshots generated from real TUI/CLI runs, and one owner
  (`omarjson/Distill-Align`) everywhere, so the docs site finally points at the
  right repository.
- **Distribution**: PyPI gone. `Release` builds the wheel and sdist, smoke-tests
  the wheel, and attaches both to a GitHub Release; install from that wheel or
  with `pip install "git+https://github.com/omarjson/Distill-Align.git"`. The
  update check reads the latest release instead of the PyPI index.
- **CI**: caching, `poetry check`, Python 3.14, a screenshots job, a coverage
  artifact, current Actions versions.

## [0.3.0] - 2026-09-03

### Changed (model refresh — the "alive again" release)

- **86-model catalog** (`synthesis/models/catalog.py`, Sep-2026): GPT-5.6 Sol/Terra/Luna,
  GPT-5.5/5.4, Claude Fable 5 / Opus 4.8 / Sonnet 5 / Haiku 4.5, Gemini 3.8/3.6/3.5
  Flash + 3.1 Pro, Qwen3-Max/Coder-Next/3.8-Max/3.5/3.6 tiers, Llama 4 Scout/Maverick,
  DeepSeek V4 Flash/Pro/Vision, Mistral Large 3 / Medium 3.5 / Small / Codestral,
  gpt-oss, Gemma 4 — with corrected official prices and context windows
- **New defaults**: `gpt-5-mini` (synthesis), `Qwen/Qwen3-8B` (Unsloth training),
  `qwen3:30b` (Ollama), per-provider production defaults from the catalog
- **New provider**: `qwen` (Alibaba DashScope OpenAI-compatible endpoint)
- Unsloth scripts rewritten to the **current API** (`PatchDPOTrainer`, `DPOConfig`/
  `ORPOConfig`/`KTOConfig`, `SFTConfig`, GRPO + vLLM rollouts, auto-tuned long context);
  export auto-generates matching `train_dpo/orpo/kto/grpo.py` scripts
- New docs: **[Models & Pricing](models.md)** reference page; refreshed home,
  getting-started, and CLI reference

### TUI (dashboard fully rewired)

- Dropdowns derive from the backend: 14 providers, 10 modes, 14 formats, 7 chunkers
- New **chunker selector**, new **Evaluate quality gate**, fixed Unsloth model id
- CLI + TUI synthesis unified (modes get scaffold + judge + cache everywhere)

## [0.2.0] - 2026-09-03

### Fixed

- Textual `_auto_refresh` attribute conflict
- MyPy type errors across multiple modules
- Ruff SIM108 ternary formatting
- CI: ruff, mypy, mkdocs warnings, benchmark `--no-cov`, TUI skip in non-TTY
- Bandit skips, install groups, docs, TUI test

### Added

- Cost tracking and streaming JSONL/Parquet export
- CLI `cost-report` command for usage estimation
- `--max-tokens` option for LLM call token limits
- Arabic README translation
- Comprehensive documentation (MkDocs)

## [0.1.0] - 2026-06-16

### Added

- **Ingestion pipeline** with 9 file loaders (Markdown, PDF, DOCX, HTML, Jupyter, JSON, CSV, Code, Text)
- **Synthesis pipeline** with 6 LLM providers (OpenAI, Anthropic, Gemini, Azure, Ollama, vLLM)
- **Socratic Transformer** — converts raw content into multi-turn Q&A conversations
- **Scaffold Action** — cleans and extracts structured content from assistant responses
- **LLM-as-Judge evaluation** — automated quality scoring on 5 criteria (relevance, coherence, correctness, completeness, safety)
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
