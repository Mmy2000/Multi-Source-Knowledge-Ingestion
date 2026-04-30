"use client";

import { FileSearch } from "lucide-react";
import { DocumentDetail } from "@/types";

interface Props {
  detail: DocumentDetail | undefined;
}

export function SourcePreview({ detail }: Props) {
  return (
    <section className="rounded-lg border border-[#d9ddcf] bg-[#fffefa] p-4">
      <header className="mb-3 flex items-center justify-between">
        <h2 className="text-xs font-semibold uppercase tracking-wide text-[#5d665e]">
          Source preview
        </h2>
        <FileSearch size={16} className="text-[#315f8d]" />
      </header>

      {detail ? (
        <div className="space-y-3">
          <div>
            <h3 className="font-semibold">{detail.title}</h3>
            <p className="text-xs text-[#6d7469]">
              {detail.chunk_count} chunks · version {detail.current_version}
            </p>
          </div>
          <div className="max-h-[460px] space-y-2 overflow-auto pr-1">
            {detail.chunks.map((chunk) => (
              <p
                key={chunk.id}
                className="rounded-md border border-[#d9ddcf] bg-white p-3 text-xs leading-5"
              >
                {chunk.text}
              </p>
            ))}
          </div>
        </div>
      ) : (
        <div className="flex h-48 items-center justify-center text-sm text-[#6d7469]">
          Select a document to inspect chunks.
        </div>
      )}
    </section>
  );
}