import { NewCaseForm } from "@/components/cases/new-case-form";

export default function NewCasePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-ink">Create a new case</h1>
        <p className="mt-1 text-sm text-slate">
          Start with the basics — you'll be able to add evidence and run guided intake next.
        </p>
      </div>
      <NewCaseForm />
    </div>
  );
}
