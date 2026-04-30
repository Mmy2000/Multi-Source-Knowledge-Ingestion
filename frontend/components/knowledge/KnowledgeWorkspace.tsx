"use client";

import { Bot } from "lucide-react";
import React, { useMemo, useState } from "react";
import useSWR from "swr";
import { API_URL, askQuestion, fetcher, ingestSource, uploadFiles } from "@/lib/api";
import { DocumentDetail, DocumentSummary, Insight, QueryResponse } from "@/types";

import { SAMPLE_SOURCE, IngestPanel } from "./IngestPanel";
import { QueryPanel } from "./QueryPanel";
import { DocumentGrid } from "./DocumentGrid";
import { SourcePreview } from "./SourcePreview";
import { InsightsPanel } from "./InsightsPanel";
import { Metric } from "./ui";

export function KnowledgeWorkspace() {
  const [selectedDocId, setSelectedDocId] = useState<string | null>(null);
  const [filter, setFilter] = useState("");
  const [sourceJson, setSourceJson] = useState(SAMPLE_SOURCE);
  const [question, setQuestion] = useState(
    "What decisions were made about product pricing last week?",
  );
  const [answer, setAnswer] = useState<QueryResponse | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const docs = useSWR<DocumentSummary[]>("/api/docs", fetcher, { refreshInterval: 3500 });
  const detail = useSWR<DocumentDetail>(
    selectedDocId ? `/api/docs/${selectedDocId}` : null,
    fetcher,
  );
  const insights = useSWR<Insight[]>("/api/ai/insights", fetcher, { refreshInterval: 10000 });

  const filteredDocs = useMemo(() => {
    const needle = filter.toLowerCase();
    return (docs.data ?? []).filter((doc) =>
      `${doc.title} ${doc.source_type} ${doc.source_key}`.toLowerCase().includes(needle),
    );
  }, [docs.data, filter]);

  async function run(label: string, action: () => Promise<void>) {
    setBusy(label);
    setError(null);
    try {
      await action();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setBusy(null);
    }
  }

  async function onUpload(event: React.SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    const input = event.currentTarget.elements.namedItem("files") as HTMLInputElement;
    if (!input.files?.length) return;
    await run("upload", async () => {
      await uploadFiles(input.files as FileList);
      input.value = "";
      await docs.mutate();
    });
  }

  async function onSourceIngest(event: React.SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    await run("source", async () => {
      await ingestSource(sourceJson);
      await docs.mutate();
    });
  }

  async function onAsk(event: React.SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!question.trim()) return;
    await run("query", async () => setAnswer(await askQuestion(question)));
  }

  async function onRefreshInsights() {
    await run("insights", async () => {
      const res = await fetch(`${API_URL}/api/ai/insights?refresh=true`);
      if (!res.ok) throw new Error(await res.text());
      await insights.mutate();
    });
  }

  return (
    <main className="min-h-screen bg-[#f7f8f3] text-[#1f2428]">
      <header className="border-b border-[#d9ddcf] bg-[#fffefa]">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-5 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-1.5 text-sm font-semibold text-[#28665a]">
              <Bot size={16} />
              Knowledge Copilot
            </div>
            <h1 className="mt-1.5 text-2xl font-semibold md:text-3xl">
              Ingest, retrieve, and inspect your knowledge base
            </h1>
          </div>
          <div className="grid grid-cols-3 gap-2 text-sm">
            <Metric label="Docs" value={docs.data?.length ?? 0} />
            <Metric label="Insights" value={insights.data?.length ?? 0} />
            <Metric label="API" value="Live" />
          </div>
        </div>
      </header>

      {error && (
        <div className="mx-auto max-w-7xl px-5 pt-4">
          <div className="rounded-lg border border-[#d99b9b] bg-[#fff2f2] px-4 py-3 text-sm text-[#852b2b]">
            {error}
          </div>
        </div>
      )}

      <div className="mx-auto grid max-w-7xl gap-5 px-5 py-5 lg:grid-cols-[320px_minmax(0,1fr)_360px]">
        <IngestPanel
          sourceJson={sourceJson}
          onSourceChange={setSourceJson}
          onUpload={onUpload}
          onSourceIngest={onSourceIngest}
          busy={busy}
        />

        <section className="space-y-4">
          <QueryPanel
            question={question}
            onQuestionChange={setQuestion}
            onAsk={onAsk}
            answer={answer}
            busy={busy}
          />
          <DocumentGrid
            docs={filteredDocs}
            filter={filter}
            onFilterChange={setFilter}
            onSelect={setSelectedDocId}
          />
        </section>

        <aside className="space-y-4">
          <SourcePreview detail={detail.data} />
          <InsightsPanel
            insights={insights.data ?? []}
            onRefresh={onRefreshInsights}
            busy={busy}
          />
        </aside>
      </div>
    </main>
  );
}