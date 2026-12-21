"use client";

import Link from "next/link";
import { useActionState } from "react";
import { askAi } from "./actions";

export function AssistantForm({ kind, title }: { kind: string; title: string }) {
  const [state, action, pending] = useActionState(askAi, undefined);
  return (
    <form action={action} className="space-y-3 rounded-2xl border border-emerald-900/10 bg-white p-5">
      <input type="hidden" name="kind" value={kind} />
      <label className="grid gap-2 font-semibold">{title}<input name="text" required maxLength={kind === "search" ? 200 : 500} className="rounded-lg border p-2 font-normal" /></label>
      <button disabled={pending} className="rounded-xl bg-emerald-700 px-4 py-2 font-semibold text-white disabled:opacity-50">{pending ? "Loading…" : "Send"}</button>
      {state?.error && <p role="alert" className="text-red-700">{state.error}</p>}
      {state?.answer && <p>{state.answer}</p>}
      <ul>{state?.links?.map((link) => <li key={link.courseId}><Link className="text-sky-700 underline" href={`/courses/${link.courseId}`}>{link.label}</Link></li>)}</ul>
    </form>
  );
}
