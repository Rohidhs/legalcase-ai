"use client";

import { useEffect, useState } from "react";
import { listAdminCases } from "@/services/admin";
import { Card } from "@/components/ui/card";
import { CaseStatusBadge } from "@/components/cases/case-badges";
import { Skeleton } from "@/components/ui/skeleton";
import type { AdminCase } from "@/types";

export default function AdminCasesPage() {
  const [cases, setCases] = useState<AdminCase[] | null>(null);

  useEffect(() => {
    listAdminCases().then(setCases);
  }, []);

  if (!cases) {
    return <Skeleton className="h-96" />;
  }

  return (
    <Card className="overflow-x-auto p-0">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-line text-left text-xs uppercase tracking-wide text-slate-light">
            <th className="px-5 py-3 font-medium">Title</th>
            <th className="px-5 py-3 font-medium">Owner</th>
            <th className="px-5 py-3 font-medium">Category</th>
            <th className="px-5 py-3 font-medium">Status</th>
            <th className="px-5 py-3 font-medium">Updated</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {cases.map((c) => (
            <tr key={c.id}>
              <td className="px-5 py-3 text-ink">{c.title}</td>
              <td className="px-5 py-3 text-slate">{c.owner_email}</td>
              <td className="px-5 py-3 text-slate">
                {c.category_name ? `${c.category_name} · ${c.subcategory_name}` : "—"}
              </td>
              <td className="px-5 py-3">
                <CaseStatusBadge status={c.status} />
              </td>
              <td className="px-5 py-3 font-mono text-xs text-slate-light">
                {new Date(c.updated_at).toLocaleDateString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {cases.length === 0 && <p className="px-5 py-8 text-center text-sm text-slate">No cases yet.</p>}
    </Card>
  );
}
