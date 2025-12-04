"use client";

import { useEffect, useState } from "react";
import { adminApi } from "../utils/api";
import { DocumentMetadata } from "../utils/types";
import { useAuth } from "./AuthContext";

export function AdminDashboard() {
  const { token, apiKey } = useAuth();
  const [documents, setDocuments] = useState<DocumentMetadata[]>([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function fetchDocuments() {
    if (!token && !apiKey) {
      setError("JWT oder API-Key erforderlich");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await adminApi.listDocuments(token, apiKey);
      setDocuments(data.documents);
    } catch (err) {
      console.error(err);
      setError("Laden fehlgeschlagen");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchDocuments();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token, apiKey]);

  async function handleReindex() {
    if (!token && !apiKey) {
      setError("JWT oder API-Key erforderlich");
      return;
    }
    setLoading(true);
    setMessage(null);
    setError(null);
    try {
      const response = await adminApi.reindex(token, apiKey);
      setMessage(`${response.documents_indexed} Dokumente reindiziert.`);
      await fetchDocuments();
    } catch (err) {
      console.error(err);
      setError("Reindex fehlgeschlagen");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="space-y-4">
      <div className="flex items-center gap-3">
        <button className="rounded bg-brand px-4 py-2 font-semibold disabled:opacity-50" onClick={handleReindex} disabled={loading}>
          Reindex starten
        </button>
        <button className="rounded border border-slate-600 px-4 py-2" onClick={fetchDocuments} disabled={loading}>
          Aktualisieren
        </button>
      </div>
      {message && <p className="text-sm text-emerald-400">{message}</p>}
      {error && <p className="text-sm text-rose-400">{error}</p>}
      <div className="bg-slate-900 border border-slate-800 rounded-lg">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="text-slate-400 uppercase text-xs">
              <th className="px-4 py-2">Filename</th>
              <th className="px-4 py-2">Document ID</th>
              <th className="px-4 py-2">Erstellt</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.document_id} className="border-t border-slate-800">
                <td className="px-4 py-2 text-slate-100">{doc.filename}</td>
                <td className="px-4 py-2 text-slate-400">{doc.document_id}</td>
                <td className="px-4 py-2 text-slate-400">{new Date(doc.created_at).toLocaleString()}</td>
              </tr>
            ))}
            {documents.length === 0 && !loading && (
              <tr>
                <td className="px-4 py-4 text-slate-500" colSpan={3}>
                  Keine Dokumente vorhanden.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
