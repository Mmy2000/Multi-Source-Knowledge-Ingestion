"use client";

import { FileSearch, Filter } from "lucide-react";
import { DocumentSummary } from "@/types";

interface Props {
  docs: DocumentSummary[];
  filter: string;
  onFilterChange: (value: string) => void;
  onSelect: (id: string) => void;
}

export function DocumentGrid({ docs, filter, onFilterChange, onSelect }: Props) {
  return (
    <div className="rounded-lg border border-[#d9ddcf] bg-[#fffefa] p-4">
      <div className="mb-3 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-[#5d665e]">
          <FileSearch size={16} className="text-[#28665a]" />
          Knowledge base
        </div>
        <label className="flex items-center gap-2 rounded-md border border-[#c7ccb9] bg-white px-3 py-2 text-sm">
          <Filter size={14} className="shrink-0 text-[#6d7469]" />
          <input
            value={filter}
            onChange={(e) => onFilterChange(e.target.value)}
            placeholder="Filter documents…"
            className="w-full border-0 text-sm outline-none"
          />
        </label>
      </div>

      {docs.length === 0 ? (
        <p className="py-8 text-center text-sm text-[#6d7469]">No documents found.</p>
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {docs.map((doc) => (
            <button
              key={doc.id}
              onClick={() => onSelect(doc.id)}
              className="rounded-lg border border-[#d9ddcf] bg-white p-3 text-left transition hover:border-[#28665a]"
            >
              <div className="flex items-start justify-between gap-3">
                <h3 className="truncate text-sm font-semibold">{doc.title}</h3>
                <span className="shrink-0 rounded-md bg-[#e5efe9] px-2 py-1 text-xs text-[#28665a]">
                  {doc.source_type}
                </span>
              </div>
              <p className="truncate mt-1.5 line-clamp-2 text-xs text-[#6d7469]">{doc.source_key}</p>
              <div className="mt-3 flex gap-3 text-xs text-[#5d665e]">
                <span>{doc.chunk_count} chunks</span>
                <span>v{doc.current_version}</span>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}