# Use cases

Distill-Align is a dataset factory, not a trainer. It takes material you already
own — documentation, code, tickets, transcripts, web pages — and turns it into
supervised or preference data you can fine-tune on. Below are the jobs it is
built for, each with the exact command and the artifacts you get.

Every example assumes the CLI is installed (`distill-align --version`). The
sample corpus in `examples/` lets you try the offline half without any API key.

---

## 1. A domain assistant from internal documentation

**The job.** You have 200–20,000 pages of product docs, runbooks or policy and
want a model that answers questions about *your* systems, in your vocabulary.

**Input.** Markdown, PDF, DOCX, HTML, text, or a directory of all of them.

```bash
# 1. Ingest: headings become context, tables become sentences, PII is scanned
distill-align ingest --source ./docs --output ./chunks.json --chunk-size 1500

# 2. Synthesize: the teacher reads each chunk and writes multi-turn Q&A
distill-align synthesize \
  --input ./chunks.json --output ./conversations.json \
  --provider openai --model gpt-6.1-terra --mode qa \
  --judge --judge-model gpt-6-luna \
  --concurrency 8 --rpm 120

# 3. Gate: no LLM, fails CI on invalid or low-confidence data
distill-align evaluate --input ./conversations.json --threshold 0.6

# 4. Export: HuggingFace messages + Unsloth SFT script
distill-align export --input ./conversations.json \
  --format hf_messages,sharegpt --output-dir ./dataset --split --card
```

**You get.** `chunks.json` (one row per section), `conversations.json`
(question/answer pairs with `confidence_score` and judge scores), a train/val/test
split, a dataset card, and `train.py` for Unsloth.

**Why it fits.** Heading-aware chunking keeps each answer grounded in one
section; the judge drops answers the teacher guessed at; the split and card make
the dataset publishable.

---

## 2. A code assistant from a repository

**The job.** Teach a small model your internal libraries, conventions and error
messages, not just generic Python.

```bash
distill-align ingest --source ./src --output ./code_chunks.json --chunker code
distill-align synthesize --input ./code_chunks.json --output ./code_conversations.json \
  --provider anthropic --model claude-sonnet-5-5 --mode debug --judge
distill-align export --input ./code_conversations.json \
  --format chatml,agent --output-dir ./code_dataset --split
```

**You get.** Chunks that follow function and class boundaries, conversations
that explain code, and `agent` rows if you want tool-use traces.

**Why it fits.** The code chunker cuts on definitions rather than characters, so
an answer never starts mid-function; `--mode debug` frames questions the way a
developer would ask them.

---

## 3. Grounded RAG-QA data — training *and* retrieval evaluation

**The job.** You have a RAG pipeline and want to (a) fine-tune the generator to
answer from retrieved context and (b) get a retrieval eval set for free.

```bash
distill-align synthesize --input ./chunks.json --output ./rag_qa.json \
  --provider gemini --model gemini-4-hydrogen --mode rag_qa
distill-align export --input ./rag_qa.json --format rag_qa --output-dir ./rag
```

**You get.** Rows shaped `{query, contexts, answer, answerable, source_chunk_id}`
— the same rows work as SFT data and as a retrieval benchmark (does the retriever
find `source_chunk_id`?).

**Why it fits.** The mode writes answers *from the chunk*, not from the model's
memory, and keeps the chunk id so you can score retrieval separately.

---

## 4. Tool-calling and agent traces

**The job.** Fine-tune a model to call your tools with correct arguments and
recover from tool errors.

```bash
distill-align synthesize --input ./api_chunks.json --output ./agent_traces.json \
  --provider openai --model gpt-6.2-sol --mode tool_call
distill-align export --input ./agent_traces.json --format agent --output-dir ./agent
```

**You get.** Ordered `messages` with tool turns plus a `tools` array per row,
ready for agent SFT.

**Why it fits.** `--mode tool_call` uses the tool-call prompt scaffold and the
pruner strips the model's chatter so the trace is machine-readable.

---

## 5. Safety and refusal behaviour

**The job.** Make a model decline the right things, in the right tone, without
over-refusing benign requests.

```bash
distill-align synthesize --input ./policy_chunks.json --output ./safety.json \
  --provider anthropic --model claude-opus-5-5 --mode constitutional
```

**You get.** Pairs of benign and disallowed requests with policy-grounded
refusals, plus the reasoning trace for auditing.

**Why it fits.** The constitutional mode prompts against your policy text; the
judge's `safety` rubric scores each answer so you can review borderline cases.

---

## 6. Preference data for DPO, ORPO, KTO and GRPO

**The job.** You already have scored conversations and want preference data
without hand-labelling pairs.

```bash
# Judge scores are the ranking signal
distill-align synthesize --input ./chunks.json --output ./scored.json \
  --provider openai --model gpt-6.1-terra --judge --judge-model gpt-6-luna

distill-align export --input ./scored.json \
  --format preference,dpo,orpo,kto,grpo --output-dir ./preference
```

**You get.** `chosen`/`rejected` pairs per source chunk (DPO/ORPO), unpaired
`prompt/completion/label` rows (KTO), and grouped completions with rewards
(GRPO), plus `train_dpo.py`, `train_orpo.py`, `train_kto.py` and
`train_grpo.py`.

**Why it fits.** The preference generator groups by `source_chunk_id` and uses
the judge score gap, so a pair is the *same question answered better* — not two
unrelated samples.

---

## 7. Distilling a frontier teacher into a small local model

**The job.** Replace an expensive API call with a 4–8B model that runs on your
own hardware, without losing the teacher's reasoning style.

```bash
# Teacher: frontier. Student: Qwen3-8B via Unsloth.
distill-align synthesize --input ./chunks.json --output ./traces.json \
  --provider openai --model gpt-6.2-astra --mode distill --max-tokens 4096
distill-align export --input ./traces.json --format hf_messages \
  --output-dir ./distill --model Qwen/Qwen3-8B

cd distill && python train.py     # generated Unsloth SFT script
```

**You get.** Conversations that keep the teacher's reasoning trace, an SFT
dataset, and a ready `train.py` with QLoRA defaults tuned for a single GPU.

**Why it fits.** `--mode distill` preserves the thinking trace instead of
discarding it; the export writes the training script next to the data so the
hand-off is one command.

---

## 8. A reusable evaluation set (not just training data)

**The job.** You need a fixed set of questions with reference answers to compare
model versions, prompts or retrievers.

```bash
distill-align synthesize --input ./golden_chunks.json --output ./eval_set.json \
  --provider anthropic --model claude-sonnet-5-5 --mode teach --judge
distill-align evaluate --input ./eval_set.json --threshold 0.7
```

**You get.** A versioned JSON set with confidence and judge scores, plus a
zero-LLM gate you can run in CI on every model change.

**Why it fits.** The `evaluate` command is deterministic and free: it checks
structure, confidence and n-gram contamination, so it can run on every pull
request.

---

## 9. Regulated data: redact before the teacher sees it

**The job.** The source contains emails, keys, account numbers or names, and it
must not leave your boundary.

```bash
distill-align ingest --source ./contracts --output ./redacted.json --scan-pii
# optional NER pass: install the 'pii' extra (Presidio)
distill-align synthesize --input ./redacted.json --output ./contracts_qa.json \
  --provider ollama --model qwen3:30b     # fully local, no egress
```

**You get.** Chunks with secrets and PII redacted, and a synthesis run that can
stay entirely on-premises with Ollama or vLLM.

**Why it fits.** Scanning is part of ingestion (before any model call), the
regex core has no extra dependency, and the local providers need no API key.

---

## 10. Multilingual and localisation datasets

**The job.** Your product docs exist in English but support is in Arabic,
Spanish or German.

```bash
distill-align synthesize --input ./docs_chunks.json --output ./ar_qa.json \
  --provider gemini --model gemini-4-hydrogen --mode qa \
  --temperature 0.4
```

**You get.** Q&A in the target language (ask for it in the prompt template or
point at already-translated source chunks), scored by the same judge.

**Why it fits.** Every hosted provider in the catalog is multilingual, and the
TUI's Simple mode makes a language-specific template easy to save and reuse.

---

## Choosing a mode and a format

| Goal | `--mode` | Best format(s) |
|---|---|---|
| Documentation Q&A | `qa`, `teach`, `explain` | `hf_messages`, `sharegpt` |
| Code explanation / debugging | `debug`, `review` | `chatml`, `hf_messages` |
| Grounded RAG answers | `rag_qa` | `rag_qa` |
| Tool calls / agents | `tool_call` | `agent` |
| Safety behaviour | `constitutional` | `sharegpt`, `preference` |
| Teacher reasoning traces | `distill` | `hf_messages` |
| Harder instructions | `evol_instruct` | `sharegpt`, `alpaca` |
| Preference tuning | any + `--judge` | `preference`, `dpo`, `orpo`, `kto`, `grpo` |

## What it is not

- **Not a trainer.** It writes `train*.py` for Unsloth but does not run the GPU
  job; use Unsloth, Axolotl, TRL or your own harness.
- **Not a model host.** `serve` exposes the pipeline over HTTP/MCP, not an
  inference endpoint.
- **Not a guarantee of quality.** The judge is a filter, not ground truth;
  review a sample of every dataset before training on it.
