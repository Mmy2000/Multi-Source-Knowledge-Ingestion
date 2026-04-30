# Database Schema

The system uses PostgreSQL for document metadata and durable chunk storage. Chroma stores queryable vectors when available; the backend can fall back to SQL-side cosine ranking over JSON embeddings for local development.

## Tables

### `documents`

- `id`: UUID primary key
- `title`: display name
- `source_type`: `file`, `slack`, `notion`, or `external`
- `source_key`: stable source identifier
- `mime_type`: extracted MIME type
- `checksum`: SHA-256 of extracted text for deduplication
- `current_version`: latest document version
- `metadata`: JSONB source metadata
- `created_at`, `updated_at`

Unique key: `(source_type, source_key)`.

### `document_versions`

- `id`: UUID primary key
- `document_id`: FK to `documents`
- `version`: monotonically increasing integer
- `checksum`: SHA-256 of this version text
- `text`: full extracted text
- `metadata`: JSONB version metadata
- `created_at`

Unique key: `(document_id, version)`.

### `chunks`

- `id`: UUID primary key
- `document_id`: FK to `documents`
- `version`: document version
- `chunk_index`: order inside version
- `text`: chunk body
- `embedding`: JSONB vector for fallback retrieval
- `metadata`: JSONB chunk offsets and source metadata
- `created_at`

Unique key: `(document_id, version, chunk_index)`.

### `ingestion_jobs`

- `id`: UUID primary key
- `status`: `queued`, `processing`, `completed`, or `failed`
- `source_type`, `source_key`
- `document_id`: populated after completion
- `error`: failure detail
- `created_at`, `updated_at`

### `insights`

- `id`: UUID primary key
- `category`: `support`, `decision`, or `conflict`
- `title`, `summary`
- `source_document_ids`: JSONB document references
- `confidence`: integer percentage
- `created_at`
