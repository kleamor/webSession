import "server-only";
import { readToken } from "@/lib/session";

export const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function apiRequest(path: string, init: RequestInit = {}): Promise<Response> {
  const token = await readToken();
  if (!token) throw new Error("Authentication required");
  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${token}`);
  return fetch(`${API_URL}${path}`, { ...init, headers, cache: "no-store" });
}

export async function api<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  if (!response.ok) throw new Error(`REST request failed: ${response.status}`);
  return response.json() as Promise<T>;
}

export async function apiAuthed<T>(path: string): Promise<T> {
  const response = await apiRequest(path);
  if (!response.ok) throw new Error(`REST request failed: ${response.status}`);
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
