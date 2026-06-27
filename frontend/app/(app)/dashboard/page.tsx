"use client";

import { useEffect, useState } from "react";
import { FolderClosed, AlertTriangle, FileText, CheckCircle2 } from "lucide-react";
import { listCases } from "@/services/cases";
import { useAuth } from "@/hooks/use-auth";
import { StatCard } from "@/components/dashboard/stat-card";
import { RecentCasesCard } from "@/components/dashboard/recent-cases-card";
import { Skeleton } from "@/components/ui/skeleton";
import type { CaseListItem } from "@/types";

export default function DashboardPage() {
  const { user } = useAuth();
  const [cases, setCases] = useState<CaseListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listCases()
      .then(setCases)
      .catch(() => setError("Couldn't load your cases. Try refreshing the page."));
  }, []);

  const totalCases = cases?.length ?? 0;
  const activeCases = cases?.filter((c) => c.status !== "completed").length ?? 0;
  const urgentCases = cases?.filter((c) => c.urgency === "high").length ?? 0;
  const completedCases = cases?.filter((c) => c.status === "completed").length ?? 0;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-2xl font-semibold text-ink">
          Welcome back{user?.full_name ? `, ${user.full_name}` : ""}
        </h1>
        <p className="mt-1 text-sm text-slate">Here's where things stand across your cases.</p>
      </div>

      {error && <p className="text-sm text-danger">{error}</p>}

      {cases === null && !error ? (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <Skeleton key={i} className="h-[88px]" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <StatCard label="Total cases" value={totalCases} icon={FolderClosed} />
          <StatCard label="Active cases" value={activeCases} icon={FileText} />
          <StatCard label="Urgent follow-ups" value={urgentCases} icon={AlertTriangle} />
          <StatCard label="Completed" value={completedCases} icon={CheckCircle2} />
        </div>
      )}

      {cases === null && !error ? <Skeleton className="h-64" /> : <RecentCasesCard cases={cases ?? []} />}
    </div>
  );
}
