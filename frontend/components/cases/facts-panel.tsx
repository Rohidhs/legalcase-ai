"use client";

import { useEffect, useState } from "react";
import { IntakeChat } from "@/components/cases/intake-chat";
import { FactsList } from "@/components/cases/facts-list";
import { ClassificationCard } from "@/components/cases/classification-card";
import { listCaseFacts, classifyCase } from "@/services/intake";
import { listCategories } from "@/services/categories";
import { ApiError } from "@/lib/api";
import { Skeleton } from "@/components/ui/skeleton";
import type { CaseDetail, CaseFact, Category } from "@/types";

export function FactsPanel({ caseDetail, onCaseUpdated }: { caseDetail: CaseDetail; onCaseUpdated: (c: CaseDetail) => void }) {
  const [facts, setFacts] = useState<CaseFact[] | null>(null);
  const [categories, setCategories] = useState<Category[]>([]);
  const [readyToClassify, setReadyToClassify] = useState(caseDetail.status !== "intake");
  const [isClassifying, setIsClassifying] = useState(false);
  const [classifyError, setClassifyError] = useState<string | null>(null);

  useEffect(() => {
    listCaseFacts(caseDetail.id).then(setFacts);
    listCategories().then(setCategories);
  }, [caseDetail.id]);

  function handleFactsExtracted() {
    listCaseFacts(caseDetail.id).then(setFacts);
  }

  async function handleClassify() {
    setIsClassifying(true);
    setClassifyError(null);
    try {
      const updated = await classifyCase(caseDetail.id);
      onCaseUpdated(updated);
    } catch (err) {
      setClassifyError(err instanceof ApiError ? err.message : "Couldn't classify this case. Try again.");
    } finally {
      setIsClassifying(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="lg:col-span-2">
        <IntakeChat
          caseId={caseDetail.id}
          caseTitle={caseDetail.title}
          isComplete={readyToClassify}
          onFactsExtracted={handleFactsExtracted}
          onIntakeComplete={() => setReadyToClassify(true)}
        />
      </div>

      <div className="space-y-6">
        {classifyError && <p className="text-sm text-danger">{classifyError}</p>}

        <ClassificationCard
          categoryId={caseDetail.category_id}
          subcategoryId={caseDetail.subcategory_id}
          confidence={caseDetail.classification_confidence}
          rationale={caseDetail.classification_rationale}
          categories={categories}
        />

        {facts === null ? (
          <Skeleton className="h-48" />
        ) : (
          <FactsList
            facts={facts}
            canClassify={readyToClassify && !caseDetail.category_id}
            isClassifying={isClassifying}
            onClassify={handleClassify}
          />
        )}
      </div>
    </div>
  );
}
