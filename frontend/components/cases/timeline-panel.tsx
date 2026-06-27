"use client";

import { useEffect, useState } from "react";
import { Plus, Trash2, Bot, User as UserIcon } from "lucide-react";
import { listTimeline, createTimelineEvent, deleteTimelineEvent } from "@/services/timeline";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/ui/empty-state";
import { Clock } from "lucide-react";
import type { TimelineEvent } from "@/types";

export function TimelinePanel({ caseId }: { caseId: string }) {
  const [events, setEvents] = useState<TimelineEvent[] | null>(null);
  const [newDate, setNewDate] = useState("");
  const [newDescription, setNewDescription] = useState("");

  async function refresh() {
    const data = await listTimeline(caseId);
    setEvents(data);
  }

  useEffect(() => {
    refresh();
  }, [caseId]);

  async function handleAdd() {
    if (!newDate || !newDescription.trim()) return;
    await createTimelineEvent(caseId, newDate, newDescription.trim());
    setNewDate("");
    setNewDescription("");
    await refresh();
  }

  async function handleDelete(eventId: string) {
    await deleteTimelineEvent(caseId, eventId);
    await refresh();
  }

  if (events === null) {
    return <Skeleton className="h-64" />;
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-2">
        <Input type="date" value={newDate} onChange={(e) => setNewDate(e.target.value)} className="w-44" />
        <Input
          value={newDescription}
          onChange={(e) => setNewDescription(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAdd()}
          placeholder="Describe the event…"
          className="flex-1"
        />
        <Button size="md" onClick={handleAdd} disabled={!newDate || !newDescription.trim()}>
          <Plus className="h-4 w-4" />
        </Button>
      </div>

      {events.length === 0 ? (
        <EmptyState icon={Clock} title="No events yet" body="Events you add and key case activity will appear here in order." />
      ) : (
        <ol className="relative space-y-5 border-l border-line pl-5">
          {events.map((event) => (
            <li key={event.id} className="group relative">
              <span className="absolute -left-[25px] top-1 h-2.5 w-2.5 rounded-full bg-ink" />
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-mono text-xs text-slate-light">
                    {new Date(event.event_date).toLocaleDateString()}
                  </p>
                  <p className="mt-0.5 text-sm text-ink">{event.description}</p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  {event.created_by === "ai" ? (
                    <Bot className="h-3.5 w-3.5 text-slate-light" />
                  ) : (
                    <UserIcon className="h-3.5 w-3.5 text-slate-light" />
                  )}
                  <button
                    onClick={() => handleDelete(event.id)}
                    aria-label="Delete event"
                    className="opacity-0 transition-opacity hover:text-danger group-hover:opacity-100"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
