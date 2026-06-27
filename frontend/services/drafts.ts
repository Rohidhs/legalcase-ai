import { apiFetch } from "@/lib/api";
import type { ComplaintDraft, DraftType } from "@/types";

export async function listDrafts(caseId: string) {
  return apiFetch<ComplaintDraft[]>(`/cases/${caseId}/drafts`);
}

export async function generateDraft(caseId: string, draftType: DraftType) {
  return apiFetch<ComplaintDraft>(`/cases/${caseId}/drafts`, {
    method: "POST",
    body: JSON.stringify({ draft_type: draftType }),
  });
}

export async function updateDraft(caseId: string, draftId: string, content: string) {
  return apiFetch<ComplaintDraft>(`/cases/${caseId}/drafts/${draftId}`, {
    method: "PATCH",
    body: JSON.stringify({ content }),
  });
}

export async function generateProcedureGuidance(caseId: string) {
  return apiFetch<ComplaintDraft>(`/cases/${caseId}/drafts/procedure-guidance`, { method: "POST" });
}
