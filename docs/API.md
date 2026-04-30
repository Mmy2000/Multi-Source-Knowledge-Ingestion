# API Documentation

Base URL: `http://localhost:8000`

## `POST /api/ingest/files`

Multipart upload for `.pdf`, `.txt`, and `.md`.

Form field:

- `files`: one or more files

Returns ingestion jobs. Jobs run in FastAPI background tasks.

## `POST /api/ingest/source`

Simulates Slack, Notion, or external JSON ingestion.

```json
{
  "records": [
    {
      "source_type": "slack",
      "source_key": "pricing-2026-04-20",
      "title": "Pricing working group thread",
      "text": "Last week the team decided...",
      "metadata": { "channel": "product-pricing" }
    }
  ]
}
```

## `GET /api/docs`

Lists documents with metadata, current version, and chunk counts.

## `GET /api/docs/{id}`

Returns document metadata and current-version chunk previews.

## `POST /api/ai/query`

```json
{
  "question": "What decisions were made about product pricing last week?",
  "top_k": 8,
  "include_reasoning": true
}
```

Response:

```json
{
  "answer": "...",
  "sources": [{ "title": "...", "score": 0.87, "snippet": "..." }],
  "confidence": 0.87,
  "reasoning": "..."
}
```

## `GET /api/ai/insights`

Returns generated insight records. Use `?refresh=true` to run the scanner immediately.

## `GET /api/jobs/{id}`

Returns ingestion job status.
