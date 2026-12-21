"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { API_URL } from "@/lib/api";
import { readToken } from "@/lib/session";
import { verifySession } from "@/lib/dal";

async function adminToken() {
  const user = await verifySession();
  if (user.role !== "admin") redirect("/courses");
  const token = await readToken();
  if (!token) redirect("/login");
  return token;
}

export async function createCourse(formData: FormData) {
  const token = await adminToken();
  const course = {
    id: String(formData.get("id") ?? "").trim(),
    title: String(formData.get("title") ?? "").trim(),
    description: String(formData.get("description") ?? "").trim(),
    credits: Number(formData.get("credits")),
    level: String(formData.get("level") ?? "beginner"),
    isElective: formData.get("isElective") === "on",
  };
  if (!course.id || course.title.length < 2 || course.description.length < 1 || !Number.isInteger(course.credits) || course.credits < 1) {
    redirect("/admin?error=invalid");
  }
  let response: Response;
  try {
    response = await fetch(`${API_URL}/courses`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: JSON.stringify(course),
      cache: "no-store",
    });
  } catch {
    redirect("/admin?error=api");
  }
  if (response.status === 409) redirect("/admin?error=duplicate");
  if (!response.ok) redirect("/admin?error=create");
  revalidatePath("/courses");
  revalidatePath("/admin");
}

export async function deleteCourse(courseId: string) {
  const token = await adminToken();
  const response = await fetch(`${API_URL}/courses/${encodeURIComponent(courseId)}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  revalidatePath("/courses");
  revalidatePath("/admin");
  if (!response.ok) redirect(`/admin?error=${response.status === 409 ? "enrollments" : "delete"}`);
}

export async function updateCourse(courseId: string, formData: FormData) {
  const token = await adminToken();
  const response = await fetch(`${API_URL}/courses/${encodeURIComponent(courseId)}`, {
    method: "PUT",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      title: String(formData.get("title") ?? "").trim(),
      description: String(formData.get("description") ?? "").trim(),
      credits: Number(formData.get("credits")),
      level: String(formData.get("level") ?? "beginner"),
      isElective: formData.get("isElective") === "on",
    }),
    cache: "no-store",
  });
  revalidatePath("/courses");
  revalidatePath("/admin");
  if (!response.ok) redirect(`/admin?error=update`);
}
