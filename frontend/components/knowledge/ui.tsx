import { Insight } from "@/types";
import { Lightbulb } from "lucide-react";

export function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="min-w-20 rounded-lg border border-[#d9ddcf] bg-white px-3 py-2 text-center">
      <div className="text-lg font-semibold">{value}</div>
      <div className="text-xs text-[#6d7469]">{label}</div>
    </div>
  );
}

export function InsightCard({ insight }: { insight: Insight }) {
  return (
    <div className="rounded-lg border border-[#d9ddcf] bg-white p-3">
      <div className="flex items-start gap-2">
        <Lightbulb size={16} className="mt-0.5 shrink-0 text-[#c06b2a]" />
        <div>
          <h3 className="text-sm font-semibold">{insight.title}</h3>
          <p className="mt-1 text-xs leading-5 text-[#5d665e]">{insight.summary}</p>
        </div>
      </div>
      <p className="mt-2 text-xs text-[#8a5b20]">{insight.confidence}% confidence</p>
    </div>
  );
}