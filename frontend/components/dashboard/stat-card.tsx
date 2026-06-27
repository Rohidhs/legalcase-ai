import { LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";

export function StatCard({
  label,
  value,
  icon: Icon,
}: {
  label: string;
  value: number | string;
  icon: LucideIcon;
}) {
  return (
    <Card className="flex items-start justify-between p-5">
      <div>
        <p className="text-sm text-slate">{label}</p>
        <p className="mt-1 font-display text-2xl font-semibold text-ink">{value}</p>
      </div>
      <div className="rounded-md bg-ink/[0.04] p-2">
        <Icon className="h-4 w-4 text-ink" />
      </div>
    </Card>
  );
}
