"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { getCase } from "@/services/cases";
import { CaseTabs, type CaseTabKey } from "@/components/cases/case-tabs";
import { OverviewPanel } from "@/components/cases/overview-panel";
import { FactsPanel } from "@/components/cases/facts-panel";
import { EvidencePanel } from "@/components/cases/evidence-panel";
import { DraftsPanel } from "@/components/cases/drafts-panel";
import { TimelinePanel } from "@/components/cases/timeline-panel";
import { TasksPanel } from "@/components/cases/tasks-panel";
import { NextStepsPanel } from "@/components/cases/next-steps-panel";
import { CaseStatusBadge, CaseUrgencyBadge } from "@/components/cases/case-badges";
import { Skeleton } from "@/components/ui/skeleton";
import type { CaseDetail } from "@/types";

export default function CaseDetailPage() {
  const params = useParams<{ caseId: string }>();
  const [caseDetail, setCaseDetail] = useState<CaseDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<CaseTabKey>("overview");

  useEffect(() => {
    getCase(params.caseId)
      .then(setCaseDetail)
      .catch(() => setError("Couldn't load this case."));
  }, [params.caseId]);

  if (error) {
    return <p className="text-sm text-danger">{error}</p>;
  }

  if (!caseDetail) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-8 w-1/3" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="font-display text-2xl font-semibold text-ink">{caseDetail.title}</h1>
          <CaseStatusBadge status={caseDetail.status} />
          <CaseUrgencyBadge urgency={caseDetail.urgency} />
        </div>
        <p className="mt-1 font-mono text-xs text-slate-light">Case ID: {caseDetail.id}</p>
      </div>

      <CaseTabs active={activeTab} onChange={setActiveTab} />

      {activeTab === "overview" && <OverviewPanel caseDetail={caseDetail} onUpdated={setCaseDetail} />}
      {activeTab === "facts" && <FactsPanel caseDetail={caseDetail} onCaseUpdated={setCaseDetail} />}
      {activeTab === "evidence" && <EvidencePanel caseId={caseDetail.id} />}
      {activeTab === "drafts" && <DraftsPanel caseId={caseDetail.id} />}
      {activeTab === "timeline" && <TimelinePanel caseId={caseDetail.id} />}
      {activeTab === "tasks" && <TasksPanel caseId={caseDetail.id} />}
      {activeTab === "next-steps" && <NextStepsPanel caseId={caseDetail.id} />}
    </div>
  );
}
