"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

type AuthState = {
  token: string | null;
  apiKey: string | null;
  setToken: (token: string | null) => void;
  setApiKey: (key: string | null) => void;
};

const AuthContext = createContext<AuthState | undefined>(undefined);

const TOKEN_KEY = "rag-chatbot-token";
const API_KEY_KEY = "rag-chatbot-api-key";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setTokenState] = useState<string | null>(null);
  const [apiKey, setApiKeyState] = useState<string | null>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;
    setTokenState(localStorage.getItem(TOKEN_KEY));
    setApiKeyState(localStorage.getItem(API_KEY_KEY));
  }, []);

  const setToken = useCallback((value: string | null) => {
    setTokenState(value);
    if (typeof window !== "undefined") {
      value ? localStorage.setItem(TOKEN_KEY, value) : localStorage.removeItem(TOKEN_KEY);
    }
  }, []);

  const setApiKey = useCallback((value: string | null) => {
    setApiKeyState(value);
    if (typeof window !== "undefined") {
      value ? localStorage.setItem(API_KEY_KEY, value) : localStorage.removeItem(API_KEY_KEY);
    }
  }, []);

  const value = useMemo(() => ({ token, apiKey, setToken, setApiKey }), [token, apiKey, setToken, setApiKey]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
