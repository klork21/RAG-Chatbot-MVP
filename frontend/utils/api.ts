import { ChatRequest, ChatResponse, DocumentMetadata, SearchChunk, UploadResponse } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

type RequestOptions = {
  method?: string;
  headers?: Record<string, string>;
  body?: BodyInit;
  auth?: { token?: string | null; apiKey?: string | null };
};

async function http(path: string, options: RequestOptions = {}) {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers ?? {}),
  };
  if (options.auth?.token) {
    headers.Authorization = `Bearer ${options.auth.token}`;
  }
  if (options.auth?.apiKey) {
    headers["x-api-key"] = options.auth.apiKey;
  }
  const response = await fetch(`${API_BASE}${path}`, {
    method: options.method ?? "GET",
    headers,
    body: options.body,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Request failed");
  }
  if (response.status === 204) return null;
  return response.json();
}

export const authApi = {
  async login(username: string, password: string) {
    const form = new URLSearchParams();
    form.append("username", username);
    form.append("password", password);
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      body: form,
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
    if (!response.ok) {
      throw new Error("Login failed");
    }
    return response.json() as Promise<{ access_token: string; token_type: string }>;
  },
};

export const chatApi = {
  async chat(payload: ChatRequest, token: string) {
    return http("/chat", {
      method: "POST",
      body: JSON.stringify(payload),
      auth: { token },
    }) as Promise<ChatResponse>;
  },
  async search(query: string, token: string, top_k = 5) {
    return http("/search", {
      method: "POST",
      body: JSON.stringify({ query, top_k }),
      auth: { token },
    }) as Promise<{ results: SearchChunk[] }>;
  },
};

export const uploadApi = {
  async uploadDocument(file: File, token?: string | null, apiKey?: string | null) {
    const form = new FormData();
    form.append("file", file);
    const headers: Record<string, string> = {};
    if (token) headers.Authorization = `Bearer ${token}`;
    if (apiKey) headers["x-api-key"] = apiKey;
    const response = await fetch(`${API_BASE}/upload`, {
      method: "POST",
      headers,
      body: form,
    });
    if (!response.ok) {
      throw new Error("Upload failed");
    }
    return response.json() as Promise<UploadResponse>;
  },
};

export const adminApi = {
  async listDocuments(token?: string | null, apiKey?: string | null) {
    return http("/admin/list_documents", {
      auth: { token, apiKey },
    }) as Promise<{ documents: DocumentMetadata[] }>;
  },
  async reindex(token?: string | null, apiKey?: string | null) {
    return http("/admin/reindex", {
      method: "POST",
      auth: { token, apiKey },
    }) as Promise<{ documents_indexed: number }>;
  },
};
