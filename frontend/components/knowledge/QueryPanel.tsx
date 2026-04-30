"use client";

import { Loader2, MessageSquareText, Search } from "lucide-react";
import { QueryResponse } from "@/types";
import { DocumentedAnswer } from "./DocumentedAnswer";

interface Props {
  question: string;
  onQuestionChange: (value: string) => void;
  onAsk: (event: React.SyntheticEvent<HTMLFormElement>) => Promise<void>;
  answer: QueryResponse | null;
  busy: string | null;
}

export function QueryPanel({
  question,
  onQuestionChange,
  onAsk,
  answer,
  busy,
}: Props) {
  return (
    <div className="rounded-lg border border-[#d9ddcf] bg-[#fffefa] p-4">
      <form onSubmit={onAsk} className="space-y-3">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-[#5d665e]">
          <MessageSquareText size={16} className="text-[#315f8d]" />
          Ask the knowledge base
        </div>
        <div className="flex flex-col gap-2 md:flex-row">
          <input
            value={question}
            onChange={(e) => onQuestionChange(e.target.value)}
            placeholder="Ask a question…"
            className="min-h-11 flex-1 rounded-md border border-[#c7ccb9] bg-white px-3 text-sm"
          />
          <button
            className="flex min-h-11 items-center justify-center gap-2 rounded-md bg-[#315f8d] px-4 text-sm font-semibold text-white disabled:opacity-60"
            disabled={busy === "query"}
          >
            {busy === "query" ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Search size={14} />
            )}
            Ask
          </button>
        </div>
      </form>

      <div className="mt-4 min-h-48 rounded-md border border-[#d9ddcf] bg-white p-4">
        {answer ? (
          <DocumentedAnswer answer={answer} />
        ) : (
          <div className="flex h-40 items-center justify-center text-sm text-[#6d7469]">
            Answers, citations, confidence, and reasoning appear here.
          </div>
        )}
      </div>
    </div>
  );
}