import { Tag } from "lucide-react";
import { Card, CardHeader, CardTitle } from "@/components/ui/card";
import type { Category } from "@/types";

export function ClassificationCard({
  categoryId,
  subcategoryId,
  confidence,
  rationale,
  categories,
}: {
  categoryId: number | null;
  subcategoryId: number | null;
  confidence: number | null;
  rationale: string | null;
  categories: Category[];
}) {
  if (!categoryId) return null;

  const category = categories.find((c) => c.id === categoryId);
  const subcategory = category?.subcategories.find((s) => s.id === subcategoryId);

  return (
    <Card>
      <CardHeader>
        <CardTitle>Classification</CardTitle>
      </CardHeader>
      <div className="flex items-center gap-2">
        <Tag className="h-4 w-4 text-seal" />
        <span className="case-stamp">
          {category?.name ?? "Unknown"} · {subcategory?.name ?? "Unknown"}
        </span>
      </div>
      {confidence !== null && (
        <p className="mt-2 text-xs text-slate-light">Confidence: {Math.round(confidence * 100)}%</p>
      )}
      {rationale && <p className="mt-3 text-sm leading-relaxed text-ink/80">{rationale}</p>}
    </Card>
  );
}
