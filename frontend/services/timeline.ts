import { apiFetch } from "@/lib/api";
import type { TimelineEvent } from "@/types";

export async function listTimeline(caseId: string) {
  return apiFetch<TimelineEvent[]>(`/cases/${caseId}/timeline`);
}

export async function createTimelineEvent(caseId: string, eventDate: string, description: string) {
  return apiFetch<TimelineEvent>(`/cases/${caseId}/timeline`, {
    method: "POST",
    body: JSON.stringify({ event_date: eventDate, description }),
  });
}

export async function deleteTimelineEvent(caseId: string, eventId: string) {
  return apiFetch<void>(`/cases/${caseId}/timeline/${eventId}`, { method: "DELETE" });
}
