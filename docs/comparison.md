# How Distill-Align compares

> Snapshots of other projects as of **December 2026**. They change quickly —
> check each project's own documentation before choosing. This page is about
> *shape*, not a quality ranking: several of these tools are excellent at things
> Distill-Align deliberately does not do.

Distill-Align is an **opinionated, end-to-end dataset factory**: documents in,
fine-tuning datasets out, with a CLI, a terminal UI and a Python API around the
same three stages. Most alternatives are either a composable framework you
assemble yourself, or a training tool that expects you to bring your own data.

## Feature matrix

`✓` supported · `partial` possible but not the focus · `—` not provided

| Capability | Distill-Align | distilabel | synthetic-data-kit | Curator | alignment-handbook | Unsloth | LlamaIndex / LangChain |
|---|---|---|---|---|---|---|---|
| Primary job | dataset generation | dataset generation | dataset generation | dataset generation | training recipes | training | app / RAG framework |
| CLI-first workflow | ✓ | — | ✓ | — | — | — | — |
| Terminal UI | ✓ | — | — | — | — | — | — |
| Document loaders (PDF, DOCX, HTML, Jupyter, web) | ✓ | partial | partial | — | — | — | ✓ |
| Document/code chunkers built in | ✓ (7) | partial | partial | — | — | — | ✓ |
| Hosted LLM providers | 14 | many | vLLM-centric | vLLM / LiteLLM | via TRL | — | many |
| Strict structured outputs per provider | ✓ | ✓ | partial | ✓ | — | — | partial |
| Built-in LLM-as-judge | ✓ | ✓ (as steps) | ✓ (curate) | — | — | — | partial |
| DPO / ORPO / KTO / GRPO exports | ✓ | partial | partial | — | ✓ (trains them) | ✓ (trains them) | — |
| Unsloth `train*.py` generation | ✓ | — | — | — | — | ✓ | — |
| Response cache + resumable checkpoints | ✓ | partial | ✓ | — | — | — | — |
| REST + MCP server (extras) | ✓ | — | — | — | — | — | ✓ |
| License | MIT | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 | MIT |

## When another project is the better choice

- **You need an arbitrary multi-step pipeline** with custom steps, branching and
  your own data types → **distilabel** or **Curator**. Both are libraries first;
  you compose the graph and control every step. Distill-Align gives you one
  opinionated graph and lets you extend it, not replace it.
- **You want Meta-scale generation on a vLLM cluster** → **synthetic-data-kit**
  or **Curator**, which lean on vLLM batching and are built for very large jobs.
- **You already have a dataset and only need training** → **alignment-handbook**
  or **Unsloth** directly. Distill-Align's job ends where theirs begins.
- **You are building a RAG or agent application**, not a dataset → **LlamaIndex**
  or **LangChain**. They have richer retrieval and orchestration; Distill-Align
  only borrows the document-loading idea.
- **You need prompt/model regression testing** → **promptfoo**. Distill-Align's
  `evaluate` is a dataset gate, not a prompt test runner.

## Where Distill-Align is different

1. **One command per stage, one file between stages.** `ingest` writes
   `chunks.json`, `synthesize` reads it and writes `conversations.json`, `export`
   reads that. You can inspect, diff, hand-edit or replace any stage with your
   own script.
2. **The model catalog is a single source of truth.** Model IDs, prices, context
   windows, lifecycle status and the token-limit parameter all live in
   `synthesis/models/catalog.py`; the CLI, TUI, cost tracker and provider
   registry read it. A new model is a one-row change.
3. **Provider parity without SDKs.** Every client is a small `httpx` wrapper, so
   a provider bump cannot break the CLI, and structured output is mapped per
   provider (OpenAI `json_schema`, Anthropic `output_config`, Gemini
   `responseSchema`, Ollama `format`, vLLM `guided_json`).
4. **Dataset engineering is first-class.** Cache, checkpoints, dedup,
   validation, train/val/test split, contamination proxy, dual-judge and a
   dataset card are part of the pipeline rather than recipes in a notebook.
5. **The TUI is a client of the same code.** Forms, templates and the wizard
   pre-fill values from the registry and catalog; the Run buttons call the same
   pipeline functions the CLI does, so the two cannot drift.
6. **Training hand-off included.** Export writes Unsloth SFT/DPO/ORPO/KTO/GRPO
   scripts with the dataset path already filled in.

## What Distill-Align does not do

- Train, evaluate model quality, or host inference.
- Manage GPU clusters or vLLM deployments.
- Replace a general pipeline framework for arbitrary DAGs.
- Guarantee that generated data is correct: the judge filters, a human still
  reviews a sample.

If you need any of those, pair Distill-Align with the appropriate tool from the
table — the JSON boundary between stages is designed for exactly that.
