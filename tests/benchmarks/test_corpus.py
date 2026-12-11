"""End-to-end corpus benchmark.

Builds a 200-document synthetic corpus, ingests it, assembles conversations
without calling a model, and writes every formatter — the local half of a real
job. Timings are hardware dependent; the sizes are fixed so numbers from
different runs stay comparable.
"""

from __future__ import annotations

import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

from distill_align.core.schemas import (
    ConversationSchema,
    ExportConfig,
    IngestionConfig,
    SynthesizedTurn,
)
from distill_align.exporter.pipeline import FORMATTER_MAP, ExportPipeline
from distill_align.exporter.validator import DatasetValidator
from distill_align.ingestion.auto import AutoIngestionPipeline

pytestmark = pytest.mark.benchmark

DOCUMENTS = 200
MAX_CHUNKS = 200  # cap the export side so the benchmark stays bounded


def _markdown_doc(index: int) -> str:
    sections = []
    for section in range(3):
        sections.append(
            f"## Section {section + 1}\n\n"
            f"Service {index} handles request type {section}. It validates the payload, "
            "writes an audit row, and publishes a job. Failures are retried with "
            "exponential backoff and parked in a dead-letter queue after three attempts.\n\n"
            "| Field | Type | Notes |\n|---|---|---|\n"
            f"| id | string | tenant-scoped, unique |\n| retry | int | default 3 |\n"
        )
    return f"# Document {index}\n\nIntro paragraph for document {index}.\n\n" + "\n".join(sections)


def _python_doc(index: int) -> str:
    return (
        f'"""Module {index}: helpers for the ingest service."""\n\n'
        "from __future__ import annotations\n\n\n"
        f"def validate_payload(payload: dict[str, object], limit: int = {index % 7 + 1}) -> bool:\n"
        '    """Return True when the payload fits the schema and size limit."""\n'
        "    if not payload:\n        return False\n"
        "    return len(str(payload)) <= limit * 1024\n\n\n"
        f"def backoff(attempt: int, base: float = 0.5, cap: float = 8.0) -> float:\n"
        '    """Exponential backoff with full jitter."""\n'
        "    return min(cap, base * (2**attempt))\n\n\n"
        f"class Worker{index}:\n"
        '    """A single parse worker."""\n\n'
        "    def __init__(self, queue: str) -> None:\n        self.queue = queue\n\n"
        "    def run_once(self) -> None:\n"
        '        """Pull one job and process it."""\n'
        "        return None\n"
    )


@pytest.fixture(scope="module")
def corpus_dir() -> Iterator[Path]:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for index in range(DOCUMENTS):
            if index % 3 == 0:
                (root / f"doc_{index:03d}.py").write_text(_python_doc(index), encoding="utf-8")
            else:
                (root / f"doc_{index:03d}.md").write_text(_markdown_doc(index), encoding="utf-8")
        yield root


@pytest.fixture(scope="module")
def chunks(corpus_dir: Path) -> list:
    pipeline = AutoIngestionPipeline(IngestionConfig(chunk_size=1200, chunk_overlap=150))
    return pipeline.ingest_directory(corpus_dir)


@pytest.fixture(scope="module")
def conversations(chunks: list) -> list[ConversationSchema]:
    out: list[ConversationSchema] = []
    for index, chunk in enumerate(chunks[:MAX_CHUNKS]):
        headers = chunk.metadata.section_headers or [chunk.metadata.file_name]
        prompt = f"Explain how {headers[-1]} works and what can go wrong."
        for rank, score in enumerate((9.0, 6.0)):
            answer = chunk.content[:600] if rank == 0 else chunk.content[:120]
            out.append(
                ConversationSchema(
                    id=f"bench-{index}-{rank}",
                    source_chunk_id=chunk.id,
                    turns=[
                        SynthesizedTurn(role="user", content=prompt),
                        SynthesizedTurn(role="assistant", content=answer),
                    ],
                    confidence_score=score / 10.0,
                    judge_scores={"overall": score},
                )
            )
    return out


def test_corpus_ingest(benchmark, corpus_dir: Path, chunks: list) -> None:
    """Ingest 200 mixed Markdown/code documents."""
    pipeline = AutoIngestionPipeline(IngestionConfig(chunk_size=1200, chunk_overlap=150))
    benchmark.pedantic(lambda: pipeline.ingest_directory(corpus_dir), rounds=3, iterations=1)
    assert len(chunks) >= DOCUMENTS


def test_corpus_export_every_format(benchmark, conversations: list[ConversationSchema], tmp_path: Path) -> None:
    """Write every formatter (parquet when pyarrow is installed)."""
    try:
        import pyarrow  # noqa: F401

        formats = list(FORMATTER_MAP)
    except ImportError:
        formats = [name for name in FORMATTER_MAP if name != "parquet"]
    config = ExportConfig(output_dir=str(tmp_path), formats=formats)  # type: ignore[arg-type]
    pipeline = ExportPipeline(config)

    files = pipeline.export(
        conversations,
        formats=formats,
        generate_unsloth=False,
        split=False,
    )
    assert set(files) == set(formats)
    assert all(path.exists() and path.stat().st_size > 0 for path in files.values())

    benchmark.pedantic(
        lambda: pipeline.export(conversations, formats=formats, generate_unsloth=False, split=False),
        rounds=1,
        iterations=1,
    )


def test_corpus_validation(benchmark, conversations: list[ConversationSchema]) -> None:
    """Validate and deduplicate the assembled conversations."""
    validator = DatasetValidator()
    report = benchmark(lambda: validator.validate(validator.deduplicate(conversations)))
    assert report.stats.total_conversations == len(conversations)
