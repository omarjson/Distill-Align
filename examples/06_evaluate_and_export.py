#!/usr/bin/env python3
"""Example 6: evaluate and export the bundled sample dataset (no API key).

This runs the whole post-synthesis half of the pipeline on real data:

1. load ``sample_conversations.json`` (8 judge-scored conversations),
2. run the zero-LLM quality gate (``evaluate``),
3. build preference pairs for DPO/ORPO/KTO/GRPO,
4. export 12 training formats with a train/val/test split, a dataset card and
   Unsloth training scripts,
5. validate the written files and print a summary.

Nothing here calls a model, so it is safe to run in CI or offline.
"""

from __future__ import annotations

import json
from pathlib import Path

from distill_align.core.schemas import ConversationSchema, ExportConfig
from distill_align.exporter.pipeline import ExportPipeline
from distill_align.exporter.preference_generator import PreferenceGenerator
from distill_align.synthesis.eval import EvalThresholds, evaluate_conversations

HERE = Path(__file__).resolve().parent
SAMPLE_CONVERSATIONS = HERE / "sample_conversations.json"
OUTPUT_DIR = HERE / "output"

# Every format that works from conversations alone (parquet needs pyarrow,
# preference/dpo/orpo need judge scores — the sample data has them).
FORMATS = [
    "sharegpt",
    "alpaca",
    "chatml",
    "hf_messages",
    "jsonl",
    "conversation",
    "preference",
    "dpo",
    "kto",
    "grpo",
    "agent",
    "rag_qa",
]


def load_sample() -> list[ConversationSchema]:
    """Load the bundled conversations."""
    with open(SAMPLE_CONVERSATIONS, encoding="utf-8") as f:
        data = json.load(f)
    return [ConversationSchema(**item) for item in data]


def main() -> None:
    print("=" * 68)
    print("Distill-Align Example: Evaluate and Export (no API key)")
    print("=" * 68)

    conversations = load_sample()
    print(f"\nLoaded {len(conversations)} conversations from {SAMPLE_CONVERSATIONS.name}")
    print(f"  source chunks: {len({c.source_chunk_id for c in conversations})}")
    print(f"  judged:        {sum(1 for c in conversations if c.judge_scores)}")

    # 1. Quality gate ------------------------------------------------------
    print("\n[1/4] Zero-LLM quality gate")
    report = evaluate_conversations(
        conversations,
        thresholds=EvalThresholds(min_mean_confidence=0.5, min_valid_rate=0.8),
    )
    print(report.summary())
    if not report.passed:
        print("\nThe gate failed — inspect report.failures before exporting.")
        return

    # 2. Preference pairs --------------------------------------------------
    print("\n[2/4] Preference pairs (DPO/ORPO/KTO/GRPO source)")
    generator = PreferenceGenerator()
    pairs = generator.generate_pairs(conversations)
    print(f"  pairs: {len(pairs)} (one per source chunk with a score gap)")
    if pairs:
        best = max(pairs, key=lambda p: p.chosen_score - p.rejected_score)
        print(f"  widest gap: {best.chosen_score:.2f} vs {best.rejected_score:.2f}")
        print(f"  prompt: {best.prompt[:90]}...")

    # 3. Export ------------------------------------------------------------
    print(f"\n[3/4] Exporting {len(FORMATS)} formats to {OUTPUT_DIR}")
    config = ExportConfig(
        formats=FORMATS,  # type: ignore[arg-type]
        output_dir=str(OUTPUT_DIR),
        generate_unsloth_script=True,
        unsloth_model="Qwen/Qwen3-8B",
    )
    pipeline = ExportPipeline(config)
    files = pipeline.export(
        conversations,
        formats=FORMATS,
        dataset_filename="sample_dataset",
        generate_unsloth=True,
        split=True,
        generate_card=True,
    )
    for name, path in sorted(files.items()):
        if path.exists():
            print(f"  ✓ {name:<16} {path.name:<34} {path.stat().st_size / 1024:6.1f} KB")

    # 4. Validate ----------------------------------------------------------
    print("\n[4/4] Validating written files")
    validation = pipeline.validate_export(files)
    failed = [name for name, ok in validation.items() if not ok]
    print(f"  {len(validation) - len(failed)}/{len(validation)} files valid")
    if failed:
        print(f"  invalid: {', '.join(failed)}")

    stats = pipeline.get_export_stats(files)
    for name, stat in sorted(stats.items()):
        if "entries" in stat:
            print(f"  {name:<16} {stat['entries']:>4} entries")

    print("\nDone. Open the output directory and inspect the files:")
    print(f"  {OUTPUT_DIR}")
    print("Next: fine-tune with one of the generated train*.py scripts.")


if __name__ == "__main__":
    main()
