"use client";

import { useState } from "react";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { updateCase, deleteCase } from "@/services/cases";
import { useRouter } from "next/navigation";
import type { CaseDetail, CaseStatus } from "@/types";

const statusOptions: CaseStatus[] = ["intake", "classified", "drafting", "completed"];

export function OverviewPanel({ caseDetail, onUpdated }: { caseDetail: CaseDetail; onUpdated: (c: CaseDetail) => void }) {
  const router = useRouter();
  const [isUpdating, setIsUpdating] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  async function handleStatusChange(status: CaseStatus) {
    setIsUpdating(true);
    try {
      const updated = await updateCase(caseDetail.id, { status });
      onUpdated(updated);
    } finally {
      setIsUpdating(false);
    }
  }

  async function handleDelete() {
    if (!confirm("Delete this case? This cannot be undone.")) return;
    setIsDeleting(true);
    try {
      await deleteCase(caseDetail.id);
      router.push("/cases");
    } finally {
      setIsDeleting(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <Card className="lg:col-span-2">
        <CardHeader>
          <CardTitle>Issue description</CardTitle>
        </CardHeader>
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-ink/90">{caseDetail.description}</p>
      </Card>

      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Case status</CardTitle>
          </CardHeader>
          <select
            value={caseDetail.status}
            disabled={isUpdating}
            onChange={(e) => handleStatusChange(e.target.value as CaseStatus)}
            className="h-10 w-full rounded-md border border-line bg-surface px-3 text-sm text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ink/30"
          >
            {statusOptions.map((s) => (
              <option key={s} value={s}>
                {s.charAt(0).toUpperCase() + s.slice(1)}
              </option>
            ))}
          </select>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Details</CardTitle>
          </CardHeader>
          <dl className="space-y-2 text-sm">
            <Row label="Urgency" value={caseDetail.urgency} />
            <Row label="Amount involved" value={caseDetail.amount_involved ? `₹${caseDetail.amount_involved}` : "—"} />
            <Row label="Location" value={[caseDetail.city, caseDetail.state].filter(Boolean).join(", ") || "—"} />
            <Row
              label="Incident date"
              value={caseDetail.incident_date ? new Date(caseDetail.incident_date).toLocaleDateString() : "—"}
            />
          </dl>
        </Card>

        <Button variant="danger" size="sm" onClick={handleDelete} disabled={isDeleting} className="w-full">
          {isDeleting ? "Deleting…" : "Delete case"}
        </Button>
      </div>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between gap-3">
      <dt className="text-slate">{label}</dt>
      <dd className="text-right font-medium text-ink">{value}</dd>
    </div>
  );
}
