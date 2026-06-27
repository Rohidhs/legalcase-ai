import { apiFetch } from "@/lib/api";
import type { CaseDocument, EvidenceChecklist } from "@/types";

export async function uploadEvidence(caseId: string, file: File) {
  const formData = new FormData();
  formData.append("file", file);
  // apiFetch sets Content-Type to application/json by default — passing
  // FormData here means we must NOT set Content-Type ourselves so the
  // browser can add the correct multipart boundary automatically.
  return apiFetch<CaseDocument>(`/cases/${caseId}/evidence`, {
    method: "POST",
    body: formData,
  });
}

export async function listEvidence(caseId: string) {
  return apiFetch<CaseDocument[]>(`/cases/${caseId}/evidence`);
}

export async function getEvidenceChecklist(caseId: string) {
  return apiFetch<EvidenceChecklist>(`/cases/${caseId}/evidence/checklist`);
}

export async function deleteEvidence(caseId: string, documentId: string) {
  return apiFetch<void>(`/cases/${caseId}/evidence/${documentId}`, { method: "DELETE" });
}
