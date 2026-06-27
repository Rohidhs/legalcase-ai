"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { FolderClosed, Plus } from "lucide-react";
import { listCases } from "@/services/cases";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { CaseStatusBadge, CaseUrgencyBadge } from "@/components/cases/case-badges";
import type { CaseListItem } from "@/types";

export default function CasesPage() {
  const [cases, setCases] = useState<CaseListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listCases()
      .then(setCases)
      .catch(() => setError("Couldn't load your cases. Try refreshing the page."));
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-semibold text-ink">Cases</h1>
          <p className="mt-1 text-sm text-slate">Every case you've started, in one place.</p>
        </div>
        <Link href="/cases/new">
          <Button>
            <Plus className="h-4 w-4" /> New case
          </Button>
        </Link>
      </div>

      {error && <p className="text-sm text-danger">{error}</p>}

      {cases === null && !error && (
        <div className="space-y-3">
          {[...Array(3)].map((_, i) => (
            <Skeleton key={i} className="h-20" />
          ))}
        </div>
      )}

      {cases && cases.length === 0 && (
        <EmptyState
          icon={FolderClosed}
          title="No cases yet"
          body="Create your first case to start guided intake, evidence organization, and complaint drafting."
          actionHref="/cases/new"
          actionLabel="Create a case"
        />
      )}

      {cases && cases.length > 0 && (
        <Card className="divide-y divide-line p-0">
          {cases.map((c) => (
            <Link
              key={c.id}
              href={`/cases/${c.id}`}
              className="flex items-center justify-between gap-4 px-5 py-4 hover:bg-ink/[0.02]"
            >
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-ink">{c.title}</p>
                <p className="font-mono text-xs text-slate-light">
                  Updated {new Date(c.updated_at).toLocaleDateString()}
                </p>
              </div>
              <div className="flex shrink-0 items-center gap-2">
                <CaseUrgencyBadge urgency={c.urgency} />
                <CaseStatusBadge status={c.status} />
              </div>
            </Link>
          ))}
        </Card>
      )}
    </div>
  );
}
