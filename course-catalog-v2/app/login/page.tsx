"use client";

import { useActionState } from "react";
import Link from "next/link";
import { login } from "./actions";

export default function LoginPage() {
  const [state, action, pending] = useActionState(login, undefined);
  return (
    <section className="mx-auto max-w-sm rounded-3xl border border-emerald-950/10 bg-white/80 p-8 shadow-xl">
      <h1 className="font-serif text-3xl font-bold">Log in</h1>
      <p className="mt-2 text-sm text-emerald-950/70">Use your course catalog account.</p>
      <form action={action} className="mt-6 flex flex-col gap-4">
        <label className="text-sm font-semibold">E-mail
          <input name="email" type="email" autoComplete="username" required defaultValue={state?.email} className="mt-1 w-full rounded-xl border p-3 font-normal" />
        </label>
        <label className="text-sm font-semibold">Password
          <input name="password" type="password" autoComplete="current-password" required className="mt-1 w-full rounded-xl border p-3 font-normal" />
        </label>
        {state?.error && <p role="alert" className="text-sm text-red-700">{state.error}</p>}
        <button disabled={pending} className="rounded-xl bg-emerald-700 p-3 font-semibold text-white disabled:opacity-50">{pending ? "Logging in…" : "Log in"}</button>
      </form>
      <p className="mt-5 text-sm">New here? <Link className="text-sky-700 underline" href="/register">Create an account</Link></p>
    </section>
  );
}
