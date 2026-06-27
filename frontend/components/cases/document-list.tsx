"use client";

import { FileText, Image as ImageIcon, Trash2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/ui/empty-state";
import type { CaseDocument } from "@/types";

function FileIcon({ fileType }: { fileType: string }) {
  if (["jpg", "jpeg", "png"].includes(fileType)) {
    return <ImageIcon className="h-5 w-5 text-slate" />;
  }
  return <FileText className="h-5 w-5 text-slate" />;
}

function formatCategoryLabel(category: string) {
  return category
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

function formatFileSize(bytes: number | null) {
  if (!bytes) return "";
  const kb = bytes / 1024;
  return kb < 1024 ? `${kb.toFixed(0)} KB` : `${(kb / 1024).toFixed(1)} MB`;
}

export function DocumentList({
  documents,
  onDelete,
  deletingId,
}: {
  documents: CaseDocument[];
  onDelete: (documentId: string) => void;
  deletingId: string | null;
}) {
  if (documents.length === 0) {
    return (
      <EmptyState
        icon={FileText}
        title="No evidence uploaded yet"
        body="Upload screenshots, bills, agreements, or chats — they'll be read and organized automatically."
      />
    );
  }

  return (
    <div className="space-y-3">
      {documents.map((doc) => (
        <div key={doc.id} className="flex items-start gap-3 rounded-card border border-line bg-surface p-4">
          <FileIcon fileType={doc.file_type} />
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <p className="truncate text-sm font-medium text-ink">{doc.file_name}</p>
              <span className="text-xs text-slate-light">{formatFileSize(doc.file_size_bytes)}</span>
            </div>

            {doc.analysis?.document_category ? (
              <div className="mt-2 flex flex-wrap items-center gap-2">
                <Badge tone={doc.analysis.document_category === "other" ? "neutral" : "success"}>
                  {formatCategoryLabel(doc.analysis.document_category)}
                </Badge>
                {doc.analysis.confidence !== null && (
                  <span className="text-xs text-slate-light">
                    {Math.round((doc.analysis.confidence ?? 0) * 100)}% confidence
                  </span>
                )}
              </div>
            ) : (
              <p className="mt-2 text-xs text-slate-light">Not analyzed yet</p>
            )}

            {doc.analysis?.ai_summary && (
              <p className="mt-2 text-sm leading-relaxed text-ink/80">{doc.analysis.ai_summary}</p>
            )}
          </div>

          <button
            onClick={() => onDelete(doc.id)}
            disabled={deletingId === doc.id}
            aria-label={`Delete ${doc.file_name}`}
            className="shrink-0 rounded-md p-1.5 text-slate-light hover:bg-danger/10 hover:text-danger disabled:opacity-50"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      ))}
    </div>
  );
}
