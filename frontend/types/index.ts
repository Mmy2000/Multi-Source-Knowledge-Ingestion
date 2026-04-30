

export type DocumentSummary = {
    id: string;
    title: string;
    source_type: string;
    source_key: string;
    mime_type: string | null;
    checksum: string;
    current_version: number;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
    chunk_count: number;
};

export type DocumentDetail = DocumentSummary & {
    chunks: Array<{
        id: string;
        chunk_index: number;
        text: string;
        metadata: Record<string, unknown>;
    }>;
};

export type SourceCitation = {
    document_id: string;
    chunk_id: string;
    title: string;
    source_type: string;
    score: number;
    snippet: string;
    metadata: Record<string, unknown>;
};

export type QueryResponse = {
    answer: string;
    sources: SourceCitation[];
    confidence: number;
    reasoning: string | null;
};

export type Insight = {
    id: string;
    category: string;
    title: string;
    summary: string;
    source_document_ids: string[];
    confidence: number;
    created_at: string;
};