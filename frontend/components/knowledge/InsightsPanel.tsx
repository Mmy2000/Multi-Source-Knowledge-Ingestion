"use client";

import { Loader2, RefreshCw } from "lucide-react";
import { Insight } from "@/types";
import { InsightCard } from "./ui";

interface Props {
  insights: Insight[];
  onRefresh: () => Promise<void>;
  busy: string | null;
}

export function InsightsPanel({ insights, onRefresh, busy }: Props) {
  return (
    <section className="rounded-lg border border-[#d9ddcf] bg-[#fffefa] p-4">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-xs font-semibold uppercase tracking-wide text-[#5d665e]">
          Insights
        </h2>
        <button
          onClick={onRefresh}
          disabled={busy === "insights"}
          className="rounded-md border border-[#c7ccb9] bg-white p-1.5 transition hover:bg-[#f0f2ec] disabled:opacity-60"
          title="Refresh insights"
        >
          {busy === "insights" ? (
            <Loader2 size={15} className="animate-spin" />
          ) : (
            <RefreshCw size={15} />
          )}
        </button>
      </div>

      {insights.length === 0 ? (
        <p className="py-6 text-center text-sm text-[#6d7469]">No insights yet.</p>
      ) : (
        <div className="h-[420px] space-y-2 overflow-y-auto pr-1">
          {insights.map((insight) => (
            <InsightCard key={insight.id} insight={insight} />
          ))}
        </div>
      )}
    </section>
  );
}