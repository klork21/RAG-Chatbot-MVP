export type SearchChunk = {
  chunk_id: string;
  document_id: string;
  filename: string;
  text: string;
  score: number;
};

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export type ChatRequest = {
  query: string;
  history: { role: string; content: string }[];
};

export type ChatResponse = {
  answer: string;
  sources: SearchChunk[];
};

export type UploadResponse = {
  document_id: string;
  filename: string;
  chunks_indexed: number;
};

export type DocumentMetadata = {
  document_id: string;
  filename: string;
  path: string;
  created_at: string;
};
