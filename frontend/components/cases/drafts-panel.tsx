"use client";

import { useEffect, useState } from "react";
import { Sparkles, Save, RotateCcw } from "lucide-react";
import { listDrafts, generateDraft, updateDraft } from "@/services/drafts";
import { ApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import type { ComplaintDraft, DraftType } from "@/types";

const DRAFT_TYPES: { key: DraftType; label: string }[] = [
  { key: "complaint_letter", label: "Complaint Letter" },
  { key: "email", label: "Formal Email" },
  { key: "legal_notice", label: "Legal Notice" },
  { key: "evidence_summary", label: "Evidence Summary" },
  { key: "chronology", label: "Chronology" },
];

export function DraftsPanel({ caseId }: { caseId: string }) {
  const [drafts, setDrafts] = useState<ComplaintDraft[] | null>(null);
  const [activeType, setActiveType] = useState<DraftType>("complaint_letter");
  const [editedContent, setEditedContent] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    const data = await listDrafts(caseId);
    setDrafts(data);
  }

  useEffect(() => {
    refresh();
  }, [caseId]);

  const latestForType = drafts
    ?.filter((d) => d.draft_type === activeType)
    .sort((a, b) => b.version - a.version)[0];

  useEffect(() => {
    setEditedContent(latestForType?.content ?? "");
  }, [latestForType?.id]);

  async function handleGenerate() {
    setIsGenerating(true);
    setError(null);
    try {
      await generateDraft(caseId, activeType);
      await refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Couldn't generate this draft. Try again.");
    } finally {
      setIsGenerating(false);
    }
  }

  async function handleSave() {
    if (!latestForType) return;
    setIsSaving(true);
    try {
      await updateDraft(caseId, latestForType.id, editedContent);
      await refresh();
    } finally {
      setIsSaving(false);
    }
  }

  const hasUnsavedChanges = latestForType && editedContent !== latestForType.content;

  return (
    <div className="space-y-4">
      <div className="flex gap-1 overflow-x-auto border-b border-line">
        {DRAFT_TYPES.map((type) => (
          <button
            key={type.key}
            onClick={() => setActiveType(type.key)}
            className={cn(
              "relative shrink-0 px-3.5 py-2 text-sm font-medium transition-colors",
              activeType === type.key ? "text-ink" : "text-slate hover:text-ink"
            )}
          >
            {type.label}
            {activeType === type.key && <span className="absolute inset-x-0 -bottom-px h-[2px] bg-ink" />}
          </button>
        ))}
      </div>

      {error && <p className="text-sm text-danger">{error}</p>}

      {drafts === null ? (
        <Skeleton className="h-72" />
      ) : !latestForType ? (
        <div className="flex flex-col items-center justify-center rounded-card border border-dashed border-line px-6 py-16 text-center">
          <Sparkles className="h-8 w-8 text-slate-light" />
          <p className="mt-4 font-display text-base font-semibold text-ink">No draft yet</p>
          <p className="mt-1.5 max-w-sm text-sm text-slate">
            Generate this draft from the facts and evidence collected so far.
          </p>
          <Button size="sm" className="mt-5" onClick={handleGenerate} disabled={isGenerating}>
            {isGenerating ? "Generating…" : "Generate draft"}
          </Button>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-mono text-xs text-slate-light">
              Version {latestForType.version}
              {latestForType.is_user_edited && " · edited"}
            </span>
            <div className="flex gap-2">
              <Button variant="secondary" size="sm" onClick={handleGenerate} disabled={isGenerating}>
                <RotateCcw className="h-3.5 w-3.5" />
                {isGenerating ? "Regenerating…" : "Regenerate"}
              </Button>
              <Button size="sm" onClick={handleSave} disabled={!hasUnsavedChanges || isSaving}>
                <Save className="h-3.5 w-3.5" />
                {isSaving ? "Saving…" : "Save edits"}
              </Button>
            </div>
          </div>

          <textarea
            value={editedContent}
            onChange={(e) => setEditedContent(e.target.value)}
            rows={16}
            className="w-full rounded-card border border-line bg-surface p-4 font-body text-sm leading-relaxed text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ink/30"
          />
        </div>
      )}
    </div>
  );
}
