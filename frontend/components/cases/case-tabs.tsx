"use client";

import { cn } from "@/lib/utils";

export type CaseTabKey = "overview" | "facts" | "evidence" | "drafts" | "timeline" | "tasks" | "next-steps";

const tabs: { key: CaseTabKey; label: string }[] = [
  { key: "overview", label: "Overview" },
  { key: "facts", label: "Facts" },
  { key: "evidence", label: "Evidence" },
  { key: "drafts", label: "Drafts" },
  { key: "timeline", label: "Timeline" },
  { key: "tasks", label: "Tasks" },
  { key: "next-steps", label: "Next steps" },
];

export function CaseTabs({ active, onChange }: { active: CaseTabKey; onChange: (tab: CaseTabKey) => void }) {
  return (
    <div className="flex gap-1 overflow-x-auto border-b border-line">
      {tabs.map((tab) => (
        <button
          key={tab.key}
          onClick={() => onChange(tab.key)}
          className={cn(
            "relative shrink-0 px-4 py-2.5 text-sm font-medium transition-colors",
            active === tab.key ? "text-ink" : "text-slate hover:text-ink"
          )}
        >
          {tab.label}
          {active === tab.key && <span className="absolute inset-x-0 -bottom-px h-[2px] bg-ink" />}
        </button>
      ))}
    </div>
  );
}
