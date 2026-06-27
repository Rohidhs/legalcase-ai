"use client";

import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { EvidenceUploader } from "@/components/cases/evidence-uploader";
import { DocumentList } from "@/components/cases/document-list";
import { EvidenceChecklistCard } from "@/components/cases/evidence-checklist-card";
import { Skeleton } from "@/components/ui/skeleton";
import { listEvidence, uploadEvidence, deleteEvidence, getEvidenceChecklist } from "@/services/evidence";
import { ApiError } from "@/lib/api";
import type { CaseDocument, EvidenceChecklist } from "@/types";

interface PendingUpload {
  fileName: string;
  status: "uploading" | "error";
  error?: string;
}

export function EvidencePanel({ caseId }: { caseId: string }) {
  const [documents, setDocuments] = useState<CaseDocument[] | null>(null);
  const [checklist, setChecklist] = useState<EvidenceChecklist | null>(null);
  const [pendingUploads, setPendingUploads] = useState<PendingUpload[]>([]);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  async function refresh() {
    const [docs, checklistData] = await Promise.all([listEvidence(caseId), getEvidenceChecklist(caseId)]);
    setDocuments(docs);
    setChecklist(checklistData);
  }

  useEffect(() => {
    refresh();
  }, [caseId]);

  async function handleFilesSelected(files: File[]) {
    for (const file of files) {
      setPendingUploads((prev) => [...prev, { fileName: file.name, status: "uploading" }]);
      try {
        await uploadEvidence(caseId, file);
        setPendingUploads((prev) => prev.filter((p) => p.fileName !== file.name));
        await refresh();
      } catch (err) {
        const message = err instanceof ApiError ? err.message : "Upload failed. Try again.";
        setPendingUploads((prev) =>
          prev.map((p) => (p.fileName === file.name ? { ...p, status: "error", error: message } : p))
        );
      }
    }
  }

  async function handleDelete(documentId: string) {
    setDeletingId(documentId);
    try {
      await deleteEvidence(caseId, documentId);
      await refresh();
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="space-y-4 lg:col-span-2">
        <EvidenceUploader onFilesSelected={handleFilesSelected} />

        {pendingUploads.length > 0 && (
          <div className="space-y-2">
            {pendingUploads.map((p) => (
              <div
                key={p.fileName}
                className={`flex items-center gap-2.5 rounded-md border px-3 py-2 text-sm ${
                  p.status === "error" ? "border-danger/30 bg-danger/5 text-danger" : "border-line bg-surface text-slate"
                }`}
              >
                {p.status === "uploading" ? (
                  <Loader2 className="h-4 w-4 shrink-0 animate-spin" />
                ) : (
                  <span className="shrink-0 text-xs font-medium">Failed</span>
                )}
                <span className="truncate">{p.fileName}</span>
                {p.error && <span className="ml-auto shrink-0 text-xs">{p.error}</span>}
              </div>
            ))}
          </div>
        )}

        {documents === null ? (
          <div className="space-y-3">
            <Skeleton className="h-20" />
            <Skeleton className="h-20" />
          </div>
        ) : (
          <DocumentList documents={documents} onDelete={handleDelete} deletingId={deletingId} />
        )}
      </div>

      <div>
        {checklist === null ? <Skeleton className="h-48" /> : <EvidenceChecklistCard checklist={checklist} />}
      </div>
    </div>
  );
}
