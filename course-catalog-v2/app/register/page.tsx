"use client";

import Link from "next/link";
import { useActionState } from "react";
import { register } from "./actions";

export default function RegisterPage() {
  const [state, action, pending] = useActionState(register, undefined);
  return (
    <section className="mx-auto max-w-sm rounded-3xl border border-emerald-950/10 bg-white/80 p-8 shadow-xl">
      <h1 className="font-serif text-3xl font-bold">Create account</h1>
      {state?.success ? (
        <p className="mt-5 text-sm text-emerald-900" role="status">
          Account created. <Link className="font-semibold underline" href="/login">Log in</Link> to continue.
        </p>
      ) : (
        <>
          <p className="mt-2 text-sm text-emerald-950/70">Register as a student to enroll in courses.</p>
          <form action={action} className="mt-6 flex flex-col gap-4">
            <label className="text-sm font-semibold">Name
              <input name="name" type="text" autoComplete="name" minLength={2} maxLength={200} required defaultValue={state?.name} className="mt-1 w-full rounded-xl border p-3 font-normal" />
            </label>
            <label className="text-sm font-semibold">E-mail
              <input name="email" type="email" autoComplete="email" required defaultValue={state?.email} className="mt-1 w-full rounded-xl border p-3 font-normal" />
            </label>
            <label className="text-sm font-semibold">Password
              <input name="password" type="password" autoComplete="new-password" minLength={12} maxLength={128} required className="mt-1 w-full rounded-xl border p-3 font-normal" />
            </label>
            {state?.error && <p role="alert" className="text-sm text-red-700">{state.error}</p>}
            <button disabled={pending} className="rounded-xl bg-emerald-700 p-3 font-semibold text-white disabled:opacity-50">{pending ? "Creating account…" : "Create account"}</button>
          </form>
        </>
      )}
      <p className="mt-5 text-sm">Already registered? <Link className="text-sky-700 underline" href="/login">Log in</Link></p>
    </section>
  );
}
