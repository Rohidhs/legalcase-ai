import { apiFetch } from "@/lib/api";
import type { CaseCreatePayload, CaseDetail, CaseListItem } from "@/types";

export async function listCases(status?: string) {
  const query = status ? `?status=${encodeURIComponent(status)}` : "";
  return apiFetch<CaseListItem[]>(`/cases${query}`);
}

export async function getCase(caseId: string) {
  return apiFetch<CaseDetail>(`/cases/${caseId}`);
}

export async function createCase(payload: CaseCreatePayload) {
  return apiFetch<CaseDetail>("/cases", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateCase(caseId: string, payload: Partial<CaseCreatePayload & { status: string }>) {
  return apiFetch<CaseDetail>(`/cases/${caseId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function deleteCase(caseId: string) {
  return apiFetch<void>(`/cases/${caseId}`, { method: "DELETE" });
}
