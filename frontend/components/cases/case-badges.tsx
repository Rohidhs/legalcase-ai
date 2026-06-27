import { Badge } from "@/components/ui/badge";
import type { CaseStatus, CaseUrgency } from "@/types";

const statusLabel: Record<CaseStatus, string> = {
  intake: "Intake",
  classified: "Classified",
  drafting: "Drafting",
  completed: "Completed",
};

const statusTone: Record<CaseStatus, "neutral" | "warning" | "success"> = {
  intake: "neutral",
  classified: "warning",
  drafting: "warning",
  completed: "success",
};

export function CaseStatusBadge({ status }: { status: CaseStatus }) {
  return <Badge tone={statusTone[status]}>{statusLabel[status]}</Badge>;
}

export function CaseUrgencyBadge({ urgency }: { urgency: CaseUrgency }) {
  if (urgency === "normal") return null;
  return <Badge tone={urgency === "high" ? "danger" : "neutral"}>{urgency === "high" ? "Urgent" : "Low priority"}</Badge>;
}
