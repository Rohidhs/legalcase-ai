"use client";

import { useEffect, useRef, useState } from "react";
import { Send, Sparkles } from "lucide-react";
import { sendIntakeMessage } from "@/services/intake";
import { ApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import type { ConversationTurn } from "@/types";

export function IntakeChat({
  caseId,
  caseTitle,
  isComplete,
  onFactsExtracted,
  onIntakeComplete,
}: {
  caseId: string;
  caseTitle: string;
  isComplete: boolean;
  onFactsExtracted: (facts: Record<string, string>) => void;
  onIntakeComplete: () => void;
}) {
  const [messages, setMessages] = useState<ConversationTurn[]>([
    {
      role: "assistant",
      content: `I've read what you wrote about "${caseTitle}". Let's fill in a few details so we can put together a strong case file — what would you like to add first?`,
    },
  ]);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isSending]);

  async function handleSend() {
    const trimmed = input.trim();
    if (!trimmed || isSending) return;

    const historyForRequest = messages; // everything before this new message
    const userTurn: ConversationTurn = { role: "user", content: trimmed };
    setMessages((prev) => [...prev, userTurn]);
    setInput("");
    setError(null);
    setIsSending(true);

    try {
      const response = await sendIntakeMessage(caseId, trimmed, historyForRequest);
      setMessages((prev) => [...prev, { role: "assistant", content: response.reply }]);
      if (Object.keys(response.extracted_facts).length > 0) {
        onFactsExtracted(response.extracted_facts);
      }
      if (response.is_complete) {
        onIntakeComplete();
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Couldn't reach the assistant. Try again.");
    } finally {
      setIsSending(false);
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="flex h-[520px] flex-col rounded-card border border-line bg-surface">
      <div className="flex items-center gap-2 border-b border-line px-4 py-3">
        <Sparkles className="h-4 w-4 text-seal" />
        <p className="text-sm font-medium text-ink">Guided intake</p>
        {isComplete && (
          <span className="ml-auto rounded-full bg-success/10 px-2.5 py-0.5 text-xs font-medium text-success">
            Enough to classify
          </span>
        )}
      </div>

      <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto px-4 py-4">
        {messages.map((m, i) => (
          <div key={i} className={cn("flex", m.role === "user" ? "justify-end" : "justify-start")}>
            <div
              className={cn(
                "max-w-[80%] rounded-card px-3.5 py-2 text-sm leading-relaxed",
                m.role === "user" ? "bg-ink text-paper" : "bg-ink/[0.05] text-ink"
              )}
            >
              {m.content}
            </div>
          </div>
        ))}
        {isSending && (
          <div className="flex justify-start">
            <div className="rounded-card bg-ink/[0.05] px-3.5 py-2 text-sm text-slate">Thinking…</div>
          </div>
        )}
      </div>

      {error && <p className="px-4 pb-1 text-xs text-danger">{error}</p>}

      <div className="flex items-end gap-2 border-t border-line p-3">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={1}
          placeholder="Type your answer…"
          className="max-h-28 flex-1 resize-none rounded-md border border-line bg-paper px-3 py-2 text-sm text-ink placeholder:text-slate-light focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ink/30"
        />
        <Button size="sm" onClick={handleSend} disabled={isSending || !input.trim()}>
          <Send className="h-4 w-4" />
        </Button>
      </div>
    </div>
  );
}
