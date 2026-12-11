# API Reference

Distill-Align exposes the same behaviour through the CLI, the TUI and its Python
API. The Python API is organised by pipeline stage; the wiring is described in
[Architecture](../architecture.md).

## Modules

| Module | What it exposes |
|---|---|
| `distill_align.core` | `Settings` (`DISTILL_*`), `DataChunk`, `ConversationSchema`, `IngestionConfig`, `SynthesisConfig`, `ExportConfig`, cache, checkpoints, PII filter, telemetry |
| `distill_align.ingestion` | `IngestionPipeline`, `AutoIngestionPipeline`, loaders and chunkers |
| `distill_align.synthesis` | `SynthesisPipeline`, `BatchWorker`, `Judge`, `ConversationBuilder`, `Tokenizer`, provider clients and the model catalog |
| `distill_align.exporter` | `ExportPipeline`, `FORMATTER_MAP`, validator, splitter, `PreferenceGenerator`, Unsloth builders, Hub publisher |
| `distill_align.tui` | `DistillAlignApp` and its screens |
| `distill_align.cli` | Typer commands and the `entry_point` console script |

## The model catalog

`synthesis.models.catalog` is the module every other part reads for model
metadata:

```python
from distill_align.synthesis.models.catalog import (
    MODEL_CATALOG,          # every row: provider, price, context, status, flags
    PROVIDER_DEFAULTS,      # production default per provider
    catalog_info,           # row for a model id (aliases/gateway ids resolved)
    current_models,         # non-legacy ids, optionally per provider
    normalize_model_id,     # strip openai/…, :free, @date decorations
    pricing_table,          # {model: {input, output}} for cost tracking
    resolve_alias,          # legacy id → its current successor
    supports_thinking,      # emits reasoning traces?
    token_limit_param,      # "max_tokens" or "max_completion_tokens"
)
```

## Reading it in an interpreter

```bash
poetry run python -c "from distill_align.synthesis.models.catalog import current_models; print(current_models('openai'))"
poetry run distill-align models --provider anthropic --legacy
```

## Building the docs

```bash
poetry run mkdocs build      # or: make docs
poetry run mkdocs serve      # or: make docs-serve
```
