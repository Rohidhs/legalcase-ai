"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { createCase } from "@/services/cases";
import { ApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { FormError } from "@/components/ui/form-error";
import { Card } from "@/components/ui/card";

const caseSchema = z.object({
  title: z.string().min(3, "Give your case a short title").max(255),
  description: z.string().min(10, "Add a bit more detail about what happened"),
  city: z.string().optional(),
  state: z.string().optional(),
  amount_involved: z.string().optional(),
  incident_date: z.string().optional(),
  urgency: z.enum(["low", "normal", "high"]),
});

type CaseValues = z.infer<typeof caseSchema>;

export function NewCaseForm() {
  const router = useRouter();
  const [serverError, setServerError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<CaseValues>({
    resolver: zodResolver(caseSchema),
    defaultValues: { urgency: "normal" },
  });

  async function onSubmit(values: CaseValues) {
    setServerError(null);
    try {
      const created = await createCase({
        title: values.title,
        description: values.description,
        city: values.city || null,
        state: values.state || null,
        amount_involved: values.amount_involved ? Number(values.amount_involved) : null,
        incident_date: values.incident_date || null,
        urgency: values.urgency,
      });
      router.push(`/cases/${created.id}`);
    } catch (err) {
      setServerError(err instanceof ApiError ? err.message : "Couldn't create the case. Try again.");
    }
  }

  return (
    <Card className="max-w-2xl">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
        <FormError message={serverError} />

        <div>
          <Label htmlFor="title">Case title</Label>
          <Input id="title" placeholder="e.g. Salary not paid for two months" {...register("title")} />
          {errors.title && <p className="mt-1 text-xs text-danger">{errors.title.message}</p>}
        </div>

        <div>
          <Label htmlFor="description">What happened?</Label>
          <textarea
            id="description"
            rows={5}
            placeholder="Describe the issue in your own words — facts, dates, and what you've tried so far."
            className="w-full rounded-md border border-line bg-surface px-3 py-2 text-sm text-ink placeholder:text-slate-light focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ink/30 focus-visible:border-ink"
            {...register("description")}
          />
          {errors.description && <p className="mt-1 text-xs text-danger">{errors.description.message}</p>}
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="city">City</Label>
            <Input id="city" {...register("city")} />
          </div>
          <div>
            <Label htmlFor="state">State</Label>
            <Input id="state" {...register("state")} />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <Label htmlFor="amount_involved">Amount involved (₹)</Label>
            <Input id="amount_involved" type="number" step="0.01" {...register("amount_involved")} />
          </div>
          <div>
            <Label htmlFor="incident_date">Date of incident</Label>
            <Input id="incident_date" type="date" {...register("incident_date")} />
          </div>
        </div>

        <div>
          <Label htmlFor="urgency">Urgency</Label>
          <select
            id="urgency"
            className="h-10 w-full rounded-md border border-line bg-surface px-3 text-sm text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ink/30"
            {...register("urgency")}
          >
            <option value="low">Low</option>
            <option value="normal">Normal</option>
            <option value="high">High — needs attention soon</option>
          </select>
        </div>

        <div className="flex justify-end gap-3 pt-2">
          <Button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Creating case…" : "Create case"}
          </Button>
        </div>
      </form>
    </Card>
  );
}
