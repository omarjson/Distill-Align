"""Consistency tests for the model catalog (single source of truth).

Everything the CLI, TUI, registry and cost tracker read comes from
``synthesis/models/catalog.py``; these tests keep that table honest:
no duplicated rows, complete metadata, aliases that resolve, and pricing
that matches exactly what the catalog declares.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from distill_align.synthesis.models.catalog import (
    DEFAULT_TRAINING_MODEL,
    MODEL_ALIASES,
    MODEL_CATALOG,
    PROVIDER_DEFAULTS,
    catalog_info,
    current_models,
    normalize_model_id,
    pricing_table,
    resolve_alias,
    supports_thinking,
    token_limit_param,
)

CATALOG_PATH = Path(__file__).resolve().parents[2] / "src" / "distill_align" / "synthesis" / "models" / "catalog.py"


def _source_keys(name: str) -> list[str]:
    """Literal keys of a module-level dict in catalog.py, duplicates included."""
    tree = ast.parse(CATALOG_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == name:
            value = node.value
            assert isinstance(value, ast.Dict), f"{name} is not a dict literal"
            return [str(key.value) for key in value.keys if isinstance(key, ast.Constant)]
    raise AssertionError(f"{name} not found in {CATALOG_PATH}")


def test_no_duplicate_keys():
    """A duplicated row silently shadows the earlier one — catch it in review."""
    for name in ("MODEL_CATALOG", "MODEL_ALIASES", "PROVIDER_DEFAULTS"):
        keys = _source_keys(name)
        duplicates = sorted({key for key in keys if keys.count(key) > 1})
        assert duplicates == [], f"{name} has duplicate keys: {duplicates}"


def test_catalog_rows_are_complete():
    for model, info in MODEL_CATALOG.items():
        assert info.get("provider"), model
        assert info.get("context"), model
        assert info.get("status") in {"current", "legacy", "local"}, model
        assert info.get("source") in {"official", "indicative", "free"}, model
        assert info.get("input") is not None, model
        assert info.get("output") is not None, model


def test_provider_defaults_exist():
    from distill_align.synthesis.models.registry import get as get_provider_info

    for provider, model in PROVIDER_DEFAULTS.items():
        assert get_provider_info(provider) is not None, f"{provider} is not registered"
        assert model in MODEL_CATALOG, f"{provider} default {model} is missing from the catalog"


def test_aliases_point_at_catalog_rows_and_end_the_chain():
    for legacy, successor in MODEL_ALIASES.items():
        assert successor in MODEL_CATALOG, f"{legacy} → {successor} is not in the catalog"
        assert resolve_alias(successor) == successor, f"{legacy} → {successor} is itself aliased"


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        ("gpt-6.2-sol", "gpt-6.2-sol"),
        ("openai/gpt-6.1-terra", "gpt-6.1-terra"),
        ("openai/gpt-6.1-terra:free", "gpt-6.1-terra"),
        ("gpt-6.2-sol@2026-12-01", "gpt-6.2-sol"),
        ("meta-llama/Llama-4-Scout-17B-16E-Instruct", "meta-llama/Llama-4-Scout-17B-16E-Instruct"),
        ("qwen3:30b", "qwen3:30b"),
        ("  claude-sonnet-5-5  ", "claude-sonnet-5-5"),
    ],
)
def test_normalize_model_id(model: str, expected: str):
    assert normalize_model_id(model) == expected


def test_token_limit_param_follows_the_catalog():
    """Reasoning-era OpenAI models reject ``max_tokens`` — the catalog decides."""
    assert token_limit_param("gpt-6.2-sol") == "max_completion_tokens"
    assert token_limit_param("openai/gpt-6.2-astra:free") == "max_completion_tokens"
    assert token_limit_param("gpt-5-mini") == "max_completion_tokens"  # via alias
    assert token_limit_param("claude-sonnet-5-5") == "max_tokens"
    assert token_limit_param("qwen3:30b") == "max_tokens"
    assert token_limit_param("unknown-model") == "max_tokens"


def test_supports_thinking_flags():
    assert supports_thinking("gpt-6.2-astra")
    assert supports_thinking("claude-opus-5-5")
    assert not supports_thinking("meta-llama/Llama-4-Scout-17B-16E-Instruct")
    assert not supports_thinking("unknown-model")


def test_pricing_table_covers_the_catalog():
    table = pricing_table()
    assert set(table) == set(MODEL_CATALOG)
    for model, row in MODEL_CATALOG.items():
        assert table[model] == {"input": row["input"], "output": row["output"]}


def test_current_models_filter_by_provider():
    openai_current = current_models("openai")
    assert "gpt-6.2-sol" in openai_current
    assert "gpt-5-mini" not in openai_current
    assert all(MODEL_CATALOG[model]["provider"] == "openai" for model in openai_current)


def test_catalog_info_resolves_aliases_and_gateway_ids():
    assert catalog_info("gpt-4o") is MODEL_CATALOG["gpt-6.1-terra"]
    assert catalog_info("openai/gpt-6.2-sol:free") is MODEL_CATALOG["gpt-6.2-sol"]
    assert catalog_info("not-a-model") is None


def test_training_model_is_in_catalog():
    assert DEFAULT_TRAINING_MODEL in MODEL_CATALOG
    assert MODEL_CATALOG[DEFAULT_TRAINING_MODEL]["status"] == "local"


def test_docs_mention_every_provider_default():
    """docs/models.md must list the default every provider pre-fills."""
    docs = CATALOG_PATH.parents[4] / "docs" / "models.md"
    text = docs.read_text(encoding="utf-8")
    for provider, model in PROVIDER_DEFAULTS.items():
        assert f"`{model}`" in text, f"docs/models.md does not mention {provider} default {model}"
