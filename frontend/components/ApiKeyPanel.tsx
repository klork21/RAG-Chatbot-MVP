"use client";

import { useAuth } from "./AuthContext";

export function ApiKeyPanel() {
  const { apiKey, setApiKey } = useAuth();

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-2">
      <h2 className="font-semibold text-lg">API Key (optional)</h2>
      <p className="text-sm text-slate-400">
        Für Upload und Admin-Aktionen kannst du alternativ einen API-Key verwenden.
      </p>
      <input
        className="w-full rounded bg-slate-800 border border-slate-700 px-3 py-2"
        placeholder="x-api-key"
        value={apiKey ?? ""}
        onChange={(e) => setApiKey(e.target.value || null)}
      />
    </div>
  );
}
