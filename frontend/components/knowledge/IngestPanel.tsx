"use client";

import { FolderOpen, Loader2, Send, Upload } from "lucide-react";

const SAMPLE_SOURCE = JSON.stringify(
  {
    records: [
      {
        source_type: "slack",
        source_key: "pricing-2026-04-20",
        title: "Pricing working group thread",
        text: "Last week the product team decided to keep annual pricing unchanged and test a smaller startup tier.",
        metadata: { channel: "product-pricing", author: "simulated" },
      },
      {
        source_type: "notion",
        source_key: "support-retro-q2",
        title: "Support retro notes",
        text: "Frequent issues: export delays, billing confusion, inconsistent onboarding guidance.",
        metadata: { workspace: "notion-demo" },
      },
    ],
  },
  null,
  2,
);

interface Props {
  sourceJson: string;
  onSourceChange: (value: string) => void;
  onUpload: (event: React.SyntheticEvent<HTMLFormElement>) => Promise<void>;
  onSourceIngest: (event: React.SyntheticEvent<HTMLFormElement>) => Promise<void>;
  busy: string | null;
}

export function IngestPanel({
  sourceJson,
  onSourceChange,
  onUpload,
  onSourceIngest,
  busy,
}: Props) {
  return (
    <aside className="space-y-4">
      <section className="rounded-lg border border-[#d9ddcf] bg-[#fffefa] p-4">
        <header className="mb-3 flex items-center justify-between">
          <h2 className="text-xs font-semibold uppercase tracking-wide text-[#5d665e]">
            Ingest files
          </h2>
          <Upload size={16} className="text-[#28665a]" />
        </header>

        <form onSubmit={onUpload} className="space-y-3">
          <input
            name="files"
            type="file"
            multiple
            accept=".pdf,.txt,.md"
            className="block w-full rounded-md border border-[#c7ccb9] bg-white px-3 py-2 text-sm"
          />
          <button
            className="flex w-full items-center justify-center gap-2 rounded-md bg-[#28665a] px-3 py-2 text-sm font-semibold text-white disabled:opacity-60"
            disabled={busy === "upload"}
          >
            {busy === "upload" ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Upload size={14} />
            )}
            Upload files
          </button>
        </form>
      </section>

      <section className="rounded-lg border border-[#d9ddcf] bg-[#fffefa] p-4">
        <header className="mb-3 flex items-center justify-between">
          <h2 className="text-xs font-semibold uppercase tracking-wide text-[#5d665e]">
            Simulated sources
          </h2>
          <FolderOpen size={16} className="text-[#8a5b20]" />
        </header>

        <form onSubmit={onSourceIngest} className="space-y-3">
          <textarea
            value={sourceJson}
            onChange={(e) => onSourceChange(e.target.value)}
            className="h-64 w-full resize-none rounded-md border border-[#c7ccb9] bg-white p-3 font-mono text-xs leading-5"
          />
          <button
            className="flex w-full items-center justify-center gap-2 rounded-md bg-[#8a5b20] px-3 py-2 text-sm font-semibold text-white disabled:opacity-60"
            disabled={busy === "source"}
          >
            {busy === "source" ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Send size={14} />
            )}
            Ingest JSON
          </button>
        </form>
      </section>
    </aside>
  );
}

export { SAMPLE_SOURCE };