"use client";

import { useEffect, useState } from "react";
import { Compass, RotateCcw, ShieldCheck } from "lucide-react";
import { listDrafts, generateProcedureGuidance } from "@/services/drafts";
import { ApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import type { ComplaintDraft } from "@/types";

export function NextStepsPanel({ caseId }: { caseId: string }) {
  const [guidance, setGuidance] = useState<ComplaintDraft | null | undefined>(undefined); // undefined = loading
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    const drafts = await listDrafts(caseId);
    const latest = drafts
      .filter((d) => d.draft_type === "procedure_guidance")
      .sort((a, b) => b.version - a.version)[0];
    setGuidance(latest ?? null);
  }

  useEffect(() => {
    refresh();
  }, [caseId]);

  async function handleGenerate() {
    setIsGenerating(true);
    setError(null);
    try {
      await generateProcedureGuidance(caseId);
      await refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Couldn't generate guidance. Try again.");
    } finally {
      setIsGenerating(false);
    }
  }

  if (guidance === undefined) {
    return <Skeleton className="h-72" />;
  }

  return (
    <div className="space-y-4">
      {error && <p className="text-sm text-danger">{error}</p>}

      <div className="flex items-start gap-3 rounded-card border border-line bg-surface p-4">
        <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-slate" />
        <p className="text-xs leading-relaxed text-slate">
          This is general informational and procedural guidance, not legal advice. For anything requiring a
          legal opinion or before taking formal action, consult a licensed advocate.
        </p>
      </div>

      {!guidance ? (
        <div className="flex flex-col items-center justify-center rounded-card border border-dashed border-line px-6 py-16 text-center">
          <Compass className="h-8 w-8 text-slate-light" />
          <p className="mt-4 font-display text-base font-semibold text-ink">No guidance generated yet</p>
          <p className="mt-1.5 max-w-sm text-sm text-slate">
            Get a practical "what to do next" guide based on your case's facts and evidence so far.
          </p>
          <Button size="sm" className="mt-5" onClick={handleGenerate} disabled={isGenerating}>
            {isGenerating ? "Generating…" : "Generate guidance"}
          </Button>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="flex justify-end">
            <Button variant="secondary" size="sm" onClick={handleGenerate} disabled={isGenerating}>
              <RotateCcw className="h-3.5 w-3.5" />
              {isGenerating ? "Regenerating…" : "Regenerate"}
            </Button>
          </div>
          <div className="whitespace-pre-wrap rounded-card border border-line bg-surface p-5 text-sm leading-relaxed text-ink/90">
            {guidance.content}
          </div>
        </div>
      )}
    </div>
  );
}
