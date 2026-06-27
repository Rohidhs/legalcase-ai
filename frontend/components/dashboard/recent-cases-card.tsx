import Link from "next/link";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import { CaseStatusBadge } from "@/components/cases/case-badges";
import { EmptyState } from "@/components/ui/empty-state";
import { FolderClosed } from "lucide-react";
import type { CaseListItem } from "@/types";

export function RecentCasesCard({ cases }: { cases: CaseListItem[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent cases</CardTitle>
        <Link href="/cases" className="text-sm font-medium text-slate hover:text-ink">
          View all
        </Link>
      </CardHeader>

      {cases.length === 0 ? (
        <EmptyState
          icon={FolderClosed}
          title="No cases yet"
          body="Start your first case to begin guided intake and complaint drafting."
          actionHref="/cases/new"
          actionLabel="Create a case"
        />
      ) : (
        <div className="divide-y divide-line">
          {cases.slice(0, 5).map((c) => (
            <Link
              key={c.id}
              href={`/cases/${c.id}`}
              className="flex items-center justify-between py-3 first:pt-0 last:pb-0 hover:bg-ink/[0.02]"
            >
              <div>
                <p className="text-sm font-medium text-ink">{c.title}</p>
                <p className="font-mono text-xs text-slate-light">
                  Updated {new Date(c.updated_at).toLocaleDateString()}
                </p>
              </div>
              <CaseStatusBadge status={c.status} />
            </Link>
          ))}
        </div>
      )}
    </Card>
  );
}
