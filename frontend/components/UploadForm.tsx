"use client";

import { FormEvent, useState } from "react";
import { uploadApi } from "../utils/api";
import { useAuth } from "./AuthContext";

export function UploadForm() {
  const { token, apiKey } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!file) {
      setError("Bitte Datei auswählen");
      return;
    }
    setLoading(true);
    setMessage(null);
    setError(null);
    try {
      const response = await uploadApi.uploadDocument(file, token, apiKey);
      setMessage(`Document ${response.filename} mit ${response.chunks_indexed} Chunks indexiert.`);
      setFile(null);
    } catch (err) {
      console.error(err);
      setError("Upload fehlgeschlagen");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="space-y-3" onSubmit={handleSubmit}>
      <input
        type="file"
        className="w-full text-sm"
        onChange={(event) => setFile(event.target.files?.[0] ?? null)}
      />
      <button className="rounded bg-brand px-4 py-2 font-semibold disabled:opacity-50" disabled={loading}>
        {loading ? "Verarbeite..." : "Hochladen"}
      </button>
      {message && <p className="text-sm text-emerald-400">{message}</p>}
      {error && <p className="text-sm text-rose-400">{error}</p>}
    </form>
  );
}
