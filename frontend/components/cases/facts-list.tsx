"use client";

import { ListChecks } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import type { CaseFact } from "@/types";

function formatFactKey(key: string) {
  return key
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

export function FactsList({
  facts,
  canClassify,
  isClassifying,
  onClassify,
}: {
  facts: CaseFact[];
  canClassify: boolean;
  isClassifying: boolean;
  onClassify: () => void;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Extracted facts</CardTitle>
        {canClassify && (
          <Button size="sm" onClick={onClassify} disabled={isClassifying}>
            {isClassifying ? "Classifying…" : "Classify case"}
          </Button>
        )}
      </CardHeader>

      {facts.length === 0 ? (
        <EmptyState
          icon={ListChecks}
          title="No facts yet"
          body="Answer a few questions in the chat and they'll show up here automatically."
        />
      ) : (
        <dl className="space-y-2.5 text-sm">
          {facts.map((fact) => (
            <div key={fact.id} className="flex justify-between gap-3 border-b border-line pb-2.5 last:border-0 last:pb-0">
              <dt className="text-slate">{formatFactKey(fact.fact_key)}</dt>
              <dd className="text-right font-medium text-ink">{fact.fact_value || "—"}</dd>
            </div>
          ))}
        </dl>
      )}
    </Card>
  );
}
