# Architecture

## System Diagram

```text
              +----------------------+
              | Next.js App Router   |
              | UI + SWR data layer  |
              +----------+-----------+
                         |
                         | REST
                         v
              +----------+-----------+
              | FastAPI backend      |
              | ingestion, RAG, jobs |
              +----+-----------+-----+
                   |           |
          metadata |           | vectors
                   v           v
       +-----------+--+     +--+-----------+
       | PostgreSQL   |     | Chroma       |
       | docs/chunks  |     | vector index |
       +--------------+     +--------------+
                   |
                   | optional
                   v
              +----+---------+
              | OpenAI API   |
              | embeddings + |
              | chat answer  |
              +--------------+
```

## Data Flow

1. A user uploads files or submits simulated Slack/Notion JSON.
2. FastAPI creates `ingestion_jobs` and processes each item in a background task.
3. Extraction converts PDF/TXT/MD/JSON source text into normalized text.
4. Deduplication compares a SHA-256 checksum against the current document.
5. Changed documents create a new `document_versions` row and fresh chunks.
6. Embeddings are generated with OpenAI when configured, otherwise a deterministic local vectorizer is used.
7. Chunks and embeddings are stored durably; Chroma receives vector upserts.
8. Query requests embed the question, retrieve semantic matches, apply keyword fallback/ranking, and produce an answer with citations.
9. The insight scanner groups recurring support, decision, and conflict signals into dashboard records.

## Scaling Approach

- Move FastAPI `BackgroundTasks` to a worker queue such as Celery, RQ, or Dramatiq when ingestion volume grows.
- Keep PostgreSQL as the source of truth for documents and versions; treat Chroma as a rebuildable index.
- Add object storage for original uploads if audit or reprocessing is required.
- Add tenant IDs and row-level authorization before making this multi-tenant.
- Cache repeated retrieval calls by normalized question and document collection version.

## Trade-offs

- In-process jobs are simple and acceptable for the challenge, but they are not durable across backend restarts.
- JSONB embeddings support a no-service fallback but are not a replacement for a vector index at scale.
- Local embeddings make demos work without credentials, but OpenAI embeddings should be used for real semantic quality.
- The insight layer is heuristic-first. It is transparent and cheap, but a production version should add an LLM summarizer and a review workflow.
