"use server";

import { redirect } from "next/navigation";
import { API_URL } from "@/lib/api";
import { saveToken } from "@/lib/session";

export type RegisterState = { error?: string; success?: boolean; name?: string; email?: string } | undefined;

export async function register(_previous: RegisterState, formData: FormData): Promise<RegisterState> {
  const name = String(formData.get("name") ?? "").trim();
  const email = String(formData.get("email") ?? "").trim().toLowerCase();
  const password = String(formData.get("password") ?? "");
  if (name.length < 2 || !email || password.length < 15) {
    return { error: "Enter a name, valid e-mail, and password of at least 15 characters.", name, email };
  }
  try {
    const response = await fetch(`${API_URL}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
      cache: "no-store",
    });
    if (response.status === 409) return { error: "An account with this e-mail already exists.", name, email };
    if (!response.ok) return { error: "Could not create the account. Check the details and try again.", name, email };
    const login = await fetch(`${API_URL}/auth/login`, { method: "POST", body: new URLSearchParams({ username: email, password }), cache: "no-store" });
    if (!login.ok) return { success: true, name, email };
    await saveToken(((await login.json()) as { access_token: string }).access_token, 15 * 60);
  } catch {
    return { error: "The API is unavailable. Try again later.", name, email };
  }
  redirect("/my-courses");
}
