# Knowledge Copilot

Production-style RAG knowledge assistant with FastAPI, PostgreSQL, Chroma, Next.js App Router, and Tailwind CSS.

Current frontend pins:

- Next.js `16.2.4`
- Tailwind CSS `4.2.2`

## Features

- Upload `.pdf`, `.txt`, and `.md`
- Ingest simulated Slack/Notion JSON
- Extract text, chunk content, generate embeddings
- Store documents, metadata, versions, jobs, chunks, and insights
- Store vectors in Chroma with SQL fallback retrieval
- Deduplicate unchanged source payloads by checksum
- Version changed documents
- Retrieve relevant chunks and answer with citations
- Generate proactive support, decision, and conflict insights
- Frontend workspace for ingestion, document inspection, Q&A, sources, and insights

## Repository Layout

```text
backend/   FastAPI API and ingestion/RAG services
frontend/  Next.js App Router UI with Tailwind 4
infra/     Postgres initialization and env example
docs/      API, schema, architecture, AI prompt notes
```

## Setup

Create an environment file if you want OpenAI-backed embeddings and answers:

```bash
cp infra/env.example .env
# edit OPENAI_API_KEY
# edit GEMINI_API_KEY
```

Start the full stack:

```bash
docker compose up --build
```

Open:

- Frontend: `http://localhost:3000`
- Backend API docs: `http://localhost:8000/docs`
- Chroma: `http://localhost:8001`

The app runs without `OPENAI_API_KEY` by using deterministic local embeddings and extractive answers. Configure `OPENAI_API_KEY` for higher-quality semantic retrieval and LLM reasoning.

## Example Source Ingestion

```bash
curl -X POST http://localhost:8000/api/ingest/source \
  -H "Content-Type: application/json" \
  --data @sample-data/sources.json
```

Then ask:

```bash
curl -X POST http://localhost:8000/api/ai/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What decisions were made about product pricing last week?","include_reasoning":true}'
```

## Documentation

- [API](docs/API.md)
- [Schema](docs/SCHEMA.md)
- [Architecture](docs/ARCHITECTURE.md)
- [AI tool notes](docs/PROMPTS.md)
