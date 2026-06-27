import { apiFetch } from "@/lib/api";
import type { CaseTaskItem } from "@/types";

export async function listTasks(caseId: string) {
  return apiFetch<CaseTaskItem[]>(`/cases/${caseId}/tasks`);
}

export async function createTask(caseId: string, title: string) {
  return apiFetch<CaseTaskItem>(`/cases/${caseId}/tasks`, {
    method: "POST",
    body: JSON.stringify({ title }),
  });
}

export async function updateTask(caseId: string, taskId: string, payload: { is_done?: boolean }) {
  return apiFetch<CaseTaskItem>(`/cases/${caseId}/tasks/${taskId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function deleteTask(caseId: string, taskId: string) {
  return apiFetch<void>(`/cases/${caseId}/tasks/${taskId}`, { method: "DELETE" });
}

export async function generateTasks(caseId: string) {
  return apiFetch<CaseTaskItem[]>(`/cases/${caseId}/tasks/generate`, { method: "POST" });
}
