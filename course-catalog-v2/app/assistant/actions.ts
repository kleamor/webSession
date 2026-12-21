"use server";

import { apiRequest } from "@/lib/api";
import { verifySession } from "@/lib/dal";

type Link = { courseId: string; label: string };
export type AiState = { error?: string; answer?: string; links?: Link[] } | undefined;

export async function askAi(_previous: AiState, form: FormData): Promise<AiState> {
  await verifySession();
  const kind = String(form.get("kind"));
  const text = String(form.get("text") ?? "").trim();
  if (text.length < (kind === "search" ? 2 : 3)) return { error: "The request is too short." };
  try {
    const response = kind === "search"
      ? await apiRequest(`/search?q=${encodeURIComponent(text)}`)
      : await apiRequest(kind === "ask" ? "/ai/ask" : "/ai/recommend", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(kind === "ask" ? { question: text } : { interests: text }) });
    if (response.status === 429) return { error: "Too many requests. Wait a minute." };
    if (!response.ok) return { error: "AI is unavailable. Try again later." };
    const data = await response.json();
    if (kind === "search") return data.length ? { links: data.map((i: { courseId: string; title: string }) => ({ courseId: i.courseId, label: i.title })) } : { answer: "Nothing found." };
    if (kind === "ask") return { answer: data.answer, links: data.sources.map((i: { courseId: string; title: string }) => ({ courseId: i.courseId, label: i.title })) };
    return { links: data.recommendations.map((i: { courseId: string; reason: string }) => ({ courseId: i.courseId, label: `${i.courseId}: ${i.reason}` })) };
  } catch {
    return { error: "AI is unavailable. Try again later." };
  }
}
