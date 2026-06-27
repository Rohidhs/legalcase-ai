import Link from "next/link";
import { ArrowRight, Scale, FileText, Search, Upload, ListChecks, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";

const categories = [
  { name: "Consumer", examples: "Refunds, damaged goods, billing disputes" },
  { name: "Cyber", examples: "UPI fraud, phishing, fake job scams" },
  { name: "Employment", examples: "Unpaid salary, stipend, wrongful termination" },
  { name: "Rental", examples: "Deposit disputes, eviction, agreement conflicts" },
];

const steps = [
  { icon: FileText, title: "Describe what happened", body: "Explain your issue in plain language — no legal phrasing needed." },
  { icon: Search, title: "Answer a few follow-ups", body: "We ask only what's missing: dates, amounts, names, proof you already have." },
  { icon: Upload, title: "Add your evidence", body: "Upload screenshots, bills, or chats. We read and organize them for you." },
  { icon: ListChecks, title: "Get your case file", body: "A classified case, drafted complaint, and a clear list of next steps." },
];

export default function LandingPage() {
  return (
    <div className="bg-paper">
      {/* Nav */}
      <header className="flex items-center justify-between px-6 py-5 md:px-10">
        <div className="flex items-center gap-2 font-display text-lg font-semibold text-ink">
          <Scale className="h-5 w-5 text-seal" strokeWidth={2.25} />
          LegalCase AI
        </div>
        <div className="flex items-center gap-3">
          <Link href="/login" className="text-sm font-medium text-slate hover:text-ink">
            Sign in
          </Link>
          <Link href="/register">
            <Button size="sm">Start a case</Button>
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="px-6 pb-16 pt-8 md:px-10 md:pb-24 md:pt-12">
        <div className="mx-auto grid max-w-6xl gap-12 md:grid-cols-2 md:items-center">
          <div>
            <span className="case-stamp">Citizen complaint assistant — not a law firm</span>
            <h1 className="mt-5 font-display text-4xl font-semibold leading-[1.1] text-ink md:text-5xl">
              Turn what happened into a complaint that's ready to send.
            </h1>
            <p className="mt-5 max-w-md text-base leading-relaxed text-slate">
              Describe your issue, answer a few guided questions, and upload your evidence.
              LegalCase AI organizes the facts and drafts a formal complaint, email, or
              notice — built around your case, not a generic template.
            </p>
            <div className="mt-8 flex items-center gap-4">
              <Link href="/register">
                <Button size="lg">
                  Start your case <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <a href="#how-it-works" className="text-sm font-medium text-slate hover:text-ink">
                See how it works
              </a>
            </div>
          </div>

          {/* Signature element: informal note → formal letter, side by side */}
          <div className="relative">
            <div className="grid gap-4 sm:grid-cols-[1fr_auto_1fr] sm:items-center">
              <div className="rotate-[-1.5deg] rounded-card border border-line bg-surface p-5 shadow-card">
                <p className="font-mono text-[10px] uppercase tracking-wider text-slate-light">Your words</p>
                <p className="mt-3 font-body text-[15px] leading-relaxed text-ink/80">
                  "my landlord wont give back my deposit, its been 2 months and he keeps
                  ignoring my texts. i moved out in good condition"
                </p>
              </div>

              <div className="flex justify-center text-seal sm:rotate-0">
                <ArrowRight className="h-6 w-6 hidden sm:block" />
                <div className="h-6 w-px bg-line sm:hidden" />
              </div>

              <div className="rounded-card border border-seal/30 bg-surface p-5 shadow-card">
                <div className="mb-3 flex items-center justify-between">
                  <p className="font-mono text-[10px] uppercase tracking-wider text-seal">Drafted complaint</p>
                  <span className="case-stamp">Rental · Deposit</span>
                </div>
                <p className="font-display text-sm leading-relaxed text-ink">
                  Subject: Refund of Security Deposit — [Property Address]
                  <br />
                  <br />
                  I am writing to formally request the return of my security deposit
                  of ₹[amount], paid on [date]. I vacated the premises on [date] in good
                  condition, and have not received a response since…
                </p>
              </div>
            </div>
            <div className="bg-ledger-lines pointer-events-none absolute -inset-x-6 -inset-y-10 -z-10 opacity-60" aria-hidden />
          </div>
        </div>
      </section>

      {/* Categories */}
      <section className="border-t border-line bg-surface px-6 py-16 md:px-10">
        <div className="mx-auto max-w-6xl">
          <h2 className="font-display text-2xl font-semibold text-ink">Built for the complaints citizens actually face</h2>
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {categories.map((c) => (
              <div key={c.name} className="rounded-card border border-line p-5">
                <p className="font-display text-lg font-semibold text-ink">{c.name}</p>
                <p className="mt-1.5 text-sm text-slate">{c.examples}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="px-6 py-16 md:px-10">
        <div className="mx-auto max-w-6xl">
          <h2 className="font-display text-2xl font-semibold text-ink">How it works</h2>
          <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map((step, i) => {
              const Icon = step.icon;
              return (
                <div key={step.title} className="relative rounded-card border border-line bg-surface p-5">
                  <Icon className="h-5 w-5 text-seal" />
                  <p className="mt-3 font-display text-base font-semibold text-ink">{step.title}</p>
                  <p className="mt-1.5 text-sm leading-relaxed text-slate">{step.body}</p>
                  {i < steps.length - 1 && (
                    <div className="absolute right-[-13px] top-1/2 hidden -translate-y-1/2 text-line lg:block">
                      <ArrowRight className="h-5 w-5" />
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Disclaimer */}
      <section className="border-t border-line px-6 py-12 md:px-10">
        <div className="mx-auto flex max-w-3xl items-start gap-3 rounded-card border border-line bg-surface p-5">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-slate" />
          <p className="text-sm leading-relaxed text-slate">
            LegalCase AI provides general informational assistance, complaint drafting
            support, and case organization features. It is not a substitute for a
            licensed legal professional, and it does not guarantee any outcome.
          </p>
        </div>
      </section>

      {/* CTA */}
      <section className="px-6 pb-20 md:px-10">
        <div className="mx-auto max-w-6xl rounded-card bg-ink px-8 py-12 text-center text-paper">
          <h2 className="font-display text-2xl font-semibold">Ready to put your case in order?</h2>
          <p className="mx-auto mt-2 max-w-md text-sm text-paper/70">
            It takes a few minutes to start, and you can pick it back up anytime.
          </p>
          <Link href="/register" className="mt-6 inline-block">
            <Button size="lg" className="bg-paper text-ink hover:bg-paper/90">
              Start your case <ArrowRight className="h-4 w-4" />
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
