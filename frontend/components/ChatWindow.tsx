"use client";

import { FormEvent, useState } from "react";
import { chatApi } from "../utils/api";
import { ChatMessage, SearchChunk } from "../utils/types";
import { useAuth } from "./AuthContext";
import { SourceList } from "./SourceList";

export function ChatWindow() {
  const { token } = useAuth();
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sources, setSources] = useState<SearchChunk[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!input.trim()) return;
    if (!token) {
      setError("Bitte zuerst einloggen");
      return;
    }
    setLoading(true);
    setError(null);
    const historyPayload = messages.map((msg) => ({ role: msg.role, content: msg.content }));
    const newQuestion: ChatMessage = { role: "user", content: input };
    setMessages((prev) => [...prev, newQuestion]);
    try {
      const response = await chatApi.chat({ query: input, history: historyPayload }, token);
      const assistantMessage: ChatMessage = { role: "assistant", content: response.answer };
      setMessages((prev) => [...prev, assistantMessage]);
      setSources(response.sources);
      setInput("");
    } catch (err) {
      console.error(err);
      setError("Chat fehlgeschlagen");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="space-y-4">
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 min-h-[360px] flex flex-col gap-3">
        {messages.length === 0 && <p className="text-slate-500">Noch keine Nachrichten.</p>}
        {messages.map((msg, idx) => (
          <div key={idx} className={`rounded-lg p-3 ${msg.role === "user" ? "bg-slate-800" : "bg-slate-950 border border-slate-800"}`}>
            <p className="text-xs uppercase tracking-wide text-slate-400">{msg.role}</p>
            <p className="text-sm whitespace-pre-line">{msg.content}</p>
          </div>
        ))}
      </div>
      <form onSubmit={handleSubmit} className="flex gap-3">
        <input
          className="flex-1 rounded border border-slate-700 bg-slate-900 px-3 py-2"
          placeholder="Frage stellen..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <button className="px-4 py-2 rounded bg-brand font-semibold disabled:opacity-50" disabled={loading}>
          {loading ? "Senden..." : "Senden"}
        </button>
      </form>
      {error && <p className="text-sm text-rose-400">{error}</p>}
      {sources.length > 0 && (
        <div>
          <h3 className="font-semibold mb-2">Quellen</h3>
          <SourceList sources={sources} />
        </div>
      )}
    </section>
  );
}
