"use client";

import { useEffect, useState } from "react";
import { Sparkles, Trash2, Plus } from "lucide-react";
import { listTasks, createTask, updateTask, deleteTask, generateTasks } from "@/services/tasks";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/ui/empty-state";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import type { CaseTaskItem } from "@/types";

export function TasksPanel({ caseId }: { caseId: string }) {
  const [tasks, setTasks] = useState<CaseTaskItem[] | null>(null);
  const [newTitle, setNewTitle] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);

  async function refresh() {
    const data = await listTasks(caseId);
    setTasks(data);
  }

  useEffect(() => {
    refresh();
  }, [caseId]);

  async function handleAdd() {
    const trimmed = newTitle.trim();
    if (!trimmed) return;
    await createTask(caseId, trimmed);
    setNewTitle("");
    await refresh();
  }

  async function handleToggle(task: CaseTaskItem) {
    await updateTask(caseId, task.id, { is_done: !task.is_done });
    await refresh();
  }

  async function handleDelete(taskId: string) {
    await deleteTask(caseId, taskId);
    await refresh();
  }

  async function handleGenerate() {
    setIsGenerating(true);
    try {
      await generateTasks(caseId);
      await refresh();
    } finally {
      setIsGenerating(false);
    }
  }

  if (tasks === null) {
    return <Skeleton className="h-64" />;
  }

  const pending = tasks.filter((t) => !t.is_done);
  const done = tasks.filter((t) => t.is_done);

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        <Input
          value={newTitle}
          onChange={(e) => setNewTitle(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAdd()}
          placeholder="Add a task…"
        />
        <Button size="md" onClick={handleAdd} disabled={!newTitle.trim()}>
          <Plus className="h-4 w-4" />
        </Button>
        <Button variant="secondary" size="md" onClick={handleGenerate} disabled={isGenerating}>
          <Sparkles className="h-4 w-4" />
          {isGenerating ? "Generating…" : "Suggest tasks"}
        </Button>
      </div>

      {tasks.length === 0 ? (
        <EmptyState
          icon={Sparkles}
          title="No tasks yet"
          body='Add your own, or click "Suggest tasks" for a starter list based on your case.'
        />
      ) : (
        <div className="space-y-2">
          {[...pending, ...done].map((task) => (
            <div
              key={task.id}
              className={cn(
                "flex items-start gap-3 rounded-card border border-line bg-surface p-3.5",
                task.is_done && "opacity-60"
              )}
            >
              <input
                type="checkbox"
                checked={task.is_done}
                onChange={() => handleToggle(task)}
                className="mt-0.5 h-4 w-4 shrink-0 accent-ink"
              />
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <p className={cn("text-sm font-medium text-ink", task.is_done && "line-through")}>
                    {task.title}
                  </p>
                  {task.source === "ai_generated" && <Badge tone="neutral">Suggested</Badge>}
                </div>
                {task.description && <p className="mt-1 text-xs text-slate">{task.description}</p>}
              </div>
              <button
                onClick={() => handleDelete(task.id)}
                aria-label={`Delete ${task.title}`}
                className="shrink-0 rounded-md p-1 text-slate-light hover:bg-danger/10 hover:text-danger"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
