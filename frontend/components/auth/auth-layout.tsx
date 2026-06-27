import { Scale } from "lucide-react";

export function AuthLayout({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  return (
    <div className="grid min-h-screen md:grid-cols-2">
      <div className="relative hidden flex-col justify-between bg-ink p-10 text-paper md:flex">
        <div className="flex items-center gap-2 font-display text-xl font-semibold">
          <Scale className="h-6 w-6 text-seal" strokeWidth={2.25} />
          LegalCase AI
        </div>
        <div className="bg-ledger-lines absolute inset-0 opacity-[0.4]" aria-hidden />
        <blockquote className="relative font-display text-2xl leading-snug">
          "Turn what happened into a record that holds up — facts, evidence, and a
          properly drafted complaint, in one place."
        </blockquote>
        <p className="relative font-mono text-xs uppercase tracking-wider text-paper/60">
          Complaint drafting · Evidence organization · Case guidance
        </p>
      </div>

      <div className="flex items-center justify-center p-8">
        <div className="w-full max-w-sm">
          <h1 className="font-display text-2xl font-semibold text-ink">{title}</h1>
          <p className="mt-1 text-sm text-slate">{subtitle}</p>
          <div className="mt-8">{children}</div>
        </div>
      </div>
    </div>
  );
}
