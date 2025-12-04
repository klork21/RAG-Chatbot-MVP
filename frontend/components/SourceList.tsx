"use client";

import { SearchChunk } from "../utils/types";

export function SourceList({ sources }: { sources: SearchChunk[] }) {
  return (
    <ul className="space-y-2">
      {sources.map((source) => (
        <li key={source.chunk_id} className="bg-slate-900 border border-slate-800 rounded-lg p-3">
          <div className="flex justify-between text-xs text-slate-400">
            <span>{source.filename}</span>
            <span>Score: {source.score.toFixed(2)}</span>
          </div>
          <p className="text-sm text-slate-100 whitespace-pre-line mt-2">{source.text}</p>
        </li>
      ))}
    </ul>
  );
}
