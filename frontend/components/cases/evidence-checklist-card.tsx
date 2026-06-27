import { Check, Circle } from "lucide-react";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import type { EvidenceChecklist } from "@/types";

export function EvidenceChecklistCard({ checklist }: { checklist: EvidenceChecklist }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Evidence checklist</CardTitle>
      </CardHeader>
      <div className="space-y-2.5">
        {checklist.covered.map((item) => (
          <div key={item.key} className="flex items-center gap-2.5 text-sm">
            <Check className="h-4 w-4 shrink-0 text-success" />
            <span className="text-ink/70 line-through">{item.label}</span>
          </div>
        ))}
        {checklist.missing.map((item) => (
          <div key={item.key} className="flex items-center gap-2.5 text-sm">
            <Circle className="h-4 w-4 shrink-0 text-slate-light" />
            <span className="text-ink">{item.label}</span>
          </div>
        ))}
        {checklist.covered.length === 0 && checklist.missing.length === 0 && (
          <p className="text-sm text-slate">Classify the case first to see a tailored checklist.</p>
        )}
      </div>
    </Card>
  );
}
