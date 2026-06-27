import { apiFetch } from "@/lib/api";
import type { CaseDetail, CaseFact, ConversationTurn, IntakeMessageResponse } from "@/types";

export async function sendIntakeMessage(caseId: string, message: string, history: ConversationTurn[]) {
  return apiFetch<IntakeMessageResponse>(`/cases/${caseId}/intake/message`, {
    method: "POST",
    body: JSON.stringify({ message, history }),
  });
}

export async function listCaseFacts(caseId: string) {
  return apiFetch<CaseFact[]>(`/cases/${caseId}/facts`);
}

export async function classifyCase(caseId: string) {
  return apiFetch<CaseDetail>(`/cases/${caseId}/classify`, { method: "POST" });
}
