# Ingest service — architecture notes

The ingest service accepts document uploads, stores the original object, and
queues a parse job. It is deliberately boring: one HTTP service, one worker
pool, one database.

## Request path

1. `POST /v1/documents` validates size (<= 25 MB) and MIME type.
2. The object is written to `s3://ingest-raw/{tenant}/{sha256}`.
3. A row is inserted into `documents` with status `queued`.
4. A job is published to the `parse` queue with the document id.

Uploads are idempotent: the SHA-256 of the payload is the object key, so a
retried upload never creates a second copy.

## Parse workers

Workers pull from the `parse` queue, download the object, and run the parser
for the detected type. Parsing is CPU bound, so workers run one job at a time
and the pool scales on queue depth rather than on CPU.

| Stage | Failure handling | Retry |
|---|---|---|
| Download | object missing / 403 | 3 attempts, exponential backoff |
| Detect type | unknown MIME | no retry, status `unsupported` |
| Parse | parser crash / timeout | 2 attempts, then `failed` |
| Persist | database timeout | 5 attempts, idempotent upsert |

A job that exhausts its retries is moved to `failed` with the last error and a
link to the stored object, so an operator can reproduce it locally.

## Status model

```text
queued ──▶ parsing ──▶ parsed
   │           │
   │           └──▶ failed
   └──▶ cancelled
```

`parsed` is terminal. Re-parsing a document creates a new row that points at the
same object, which keeps the audit trail intact.

## Configuration

| Variable | Default | Notes |
|---|---|---|
| `INGEST_MAX_BYTES` | `26214400` | 25 MB |
| `INGEST_WORKERS` | `8` | per instance |
| `INGEST_QUEUE` | `parse` | SQS queue name |
| `INGEST_PARSE_TIMEOUT` | `120` | seconds per document |

## Operational notes

- The queue is the only backpressure mechanism; the API never blocks on parsing.
- A poison message is retried twice and then parked in the dead-letter queue.
- Dashboards: queue depth, parse latency p95, failure rate by MIME type.
- Alert if the dead-letter queue is non-empty for more than 15 minutes.
