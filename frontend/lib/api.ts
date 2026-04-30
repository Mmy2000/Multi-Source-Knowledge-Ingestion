import { QueryResponse } from "@/types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";


export async function fetcher<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export async function uploadFiles(files: FileList): Promise<void> {
  const formData = new FormData();
  Array.from(files).forEach((file) => formData.append("files", file));
  const response = await fetch(`${API_URL}/api/ingest/files`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
}

export async function ingestSource(json: string): Promise<void> {
  const response = await fetch(`${API_URL}/api/ingest/source`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: json,
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
}

function normalizeQueryResponse(raw: QueryResponse): QueryResponse {
  return {
    ...raw,
    // Drop sources that contributed nothing (score 0 = retrieved but irrelevant)
    sources: raw.sources.filter((s) => s.score > 0.1),
    // Cap confidence at what the sources actually support
    confidence: raw.sources.some((s) => s.score > 0.1)
      ? raw.confidence
      : Math.min(raw.confidence, 0.5),
  };
}

export async function askQuestion(question: string): Promise<QueryResponse> {
  const response = await fetch(`${API_URL}/api/ai/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, include_reasoning: true }),
  });
  
  if (!response.ok) {
    throw new Error(await response.text());
  }
  const raw: QueryResponse = await response.json();
  return normalizeQueryResponse(raw);
}
