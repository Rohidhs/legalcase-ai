"use client";

import { useEffect, useState } from "react";
import { Users, FolderClosed, TrendingUp, Tag } from "lucide-react";
import { getAnalytics } from "@/services/admin";
import { StatCard } from "@/components/dashboard/stat-card";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { Analytics } from "@/types";

export default function AdminAnalyticsPage() {
  const [data, setData] = useState<Analytics | null>(null);

  useEffect(() => {
    getAnalytics().then(setData);
  }, []);

  if (!data) {
    return (
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[...Array(4)].map((_, i) => (
          <Skeleton key={i} className="h-[88px]" />
        ))}
      </div>
    );
  }

  const statusEntries = Object.entries(data.cases_by_status);
  const categoryEntries = Object.entries(data.cases_by_category).sort((a, b) => b[1] - a[1]);

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Total users" value={data.total_users} icon={Users} />
        <StatCard label="Total cases" value={data.total_cases} icon={FolderClosed} />
        <StatCard label="Cases (last 30 days)" value={data.cases_last_30_days} icon={TrendingUp} />
        <StatCard label="Most common category" value={data.most_common_category ?? "—"} icon={Tag} />
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Cases by status</CardTitle>
          </CardHeader>
          {statusEntries.length === 0 ? (
            <p className="text-sm text-slate">No cases yet.</p>
          ) : (
            <div className="space-y-2.5">
              {statusEntries.map(([status, count]) => (
                <BarRow key={status} label={status} value={count} max={data.total_cases} />
              ))}
            </div>
          )}
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Cases by category</CardTitle>
          </CardHeader>
          {categoryEntries.length === 0 ? (
            <p className="text-sm text-slate">No classified cases yet.</p>
          ) : (
            <div className="space-y-2.5">
              {categoryEntries.map(([category, count]) => (
                <BarRow key={category} label={category} value={count} max={data.total_cases} />
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

function BarRow({ label, value, max }: { label: string; value: number; max: number }) {
  const pct = max > 0 ? Math.round((value / max) * 100) : 0;
  return (
    <div>
      <div className="mb-1 flex justify-between text-sm">
        <span className="text-ink">{label}</span>
        <span className="font-mono text-xs text-slate-light">{value}</span>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-ink/[0.06]">
        <div className="h-full rounded-full bg-seal" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
