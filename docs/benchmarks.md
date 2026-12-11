# Benchmarks

Benchmarks measure the **local** half of the pipeline: loading, chunking,
formatting, validation and the export of every format. Teacher latency and
provider throughput are intentionally excluded — they belong to the provider,
vary by region and quota, and would make the numbers meaningless.

The suite lives in `tests/benchmarks/` and runs on every push to `main` (and on
pull requests that touch `src/`). Results are attached to the run as
`benchmark-results`, and the job writes a Markdown table to its summary.

## What is measured

| Benchmark | Input | Measures |
|---|---|---|
| `test_markdown_loading` | one Markdown file, ~1,000 lines | file read + parse |
| `test_chunking_large_markdown` | ~50× the sample doc (~2,500 lines) | heading-aware chunking |
| `test_sharegpt_formatting` | 3 conversations | ShareGPT serialisation |
| `test_alpaca_formatting` | 3 conversations | Alpaca serialisation |
| `test_data_chunk_serialization` | 3 chunks | `DataChunk.model_dump()` |
| `test_data_chunk_deserialization` | 3 chunks | `DataChunk(**row)` validation |
| `test_corpus_ingest` | 200 generated documents | ingest the whole corpus |
| `test_corpus_export_every_format` | up to 400 conversations | write every formatter |
| `test_corpus_validation` | up to 400 conversations | dedup + structural validation |

`test_corpus_export_every_format` is the end-to-end number: the corpus is built
from 200 mixed Markdown/code documents, ingested, and turned into conversations
without calling a model; then every formatter writes to a temp directory (13
formats without optional dependencies, all 14 when `pyarrow` is installed — the
CI job installs it). It is the closest local proxy for "how long does the
non-LLM part of a real job take".

## Running them

```bash
# Benchmarks only, no coverage gate (what CI runs)
make bench
# or
poetry run pytest tests/benchmarks --benchmark-only --no-cov

# Save a JSON result you can compare across commits
poetry run pytest tests/benchmarks --benchmark-only --benchmark-json bench.json --no-cov

# Pick the columns you care about
poetry run pytest tests/benchmarks --benchmark-only --benchmark-columns=min,mean,median,max
```

`pytest-benchmark` calibrates the number of rounds per test, so a fast function
runs many times and a slow one fewer. The `mean` is therefore more stable than a
single wall-clock reading; the `min` is the closest to "best case, no noise".

## Reading the numbers

- **Hardware dominates.** CI runs on a shared 2-core GitHub runner. A laptop
  will be faster; a busy CI minute can be 2–3× slower. Compare runs from the
  same workflow on the same day, not against a blog post.
- **Python version matters.** The test matrix runs 3.11–3.14; benchmarks run on
  3.12. A change that only helps 3.13 will not appear.
- **Cold vs warm.** The first run of the tokenizer loads tiktoken's vocabulary;
  the benchmark warms up before timing, so the number is steady-state.
- **No network.** Tests mock every HTTP call; a benchmark number that changes
  because a provider got slower is a bug in the benchmark, not news.

## Reproducing a CI result

1. Open the latest `Benchmark` run on GitHub Actions.
2. Download the `benchmark-results` artifact (`output.json`).
3. Run the same commit locally with the command above and compare `mean` and
   `median` for the same benchmark id.
4. If you need a stable comparison, pin the machine: `--benchmark-min-rounds=10
   --benchmark-max-time=5`.

## What the suite does not claim

- **No provider latency table.** Model speed belongs in the provider's status
  page, not in this repository.
- **No quality benchmark.** Quality is measured by the judge rubrics and the
  `evaluate` gate on your data, not by a synthetic leaderboard here.
- **No dataset-size claims.** Throughput depends on chunk size, format and disk;
  the corpus benchmark states its own input size so the number is always
  interpretable.
