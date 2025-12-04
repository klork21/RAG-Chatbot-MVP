"use client";

import { FormEvent, useState } from "react";
import { authApi } from "../utils/api";
import { useAuth } from "./AuthContext";

export function LoginPanel() {
  const { token, setToken } = useAuth();
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("changeme");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const response = await authApi.login(username, password);
      setToken(response.access_token);
    } catch (err) {
      console.error(err);
      setError("Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3">
      <h2 className="font-semibold text-lg">JWT Login</h2>
      {token ? (
        <p className="text-sm text-emerald-400">Token aktiv</p>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-2">
          <input
            className="w-full rounded bg-slate-800 border border-slate-700 px-3 py-2"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />
          <input
            className="w-full rounded bg-slate-800 border border-slate-700 px-3 py-2"
            type="password"
            placeholder="Passwort"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          {error && <p className="text-sm text-rose-400">{error}</p>}
          <button
            disabled={loading}
            className="w-full rounded bg-brand px-3 py-2 font-semibold disabled:opacity-50"
          >
            {loading ? "Login..." : "Login"}
          </button>
        </form>
      )}
    </div>
  );
}
