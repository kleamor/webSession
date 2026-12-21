"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { apiRequest } from "@/lib/api";
import { verifySession } from "@/lib/dal";

export async function likeCourse(courseId: string) {
  await verifySession();
  const response = await apiRequest(`/courses/${encodeURIComponent(courseId)}/like`, { method: "POST" });
  if (response.status === 401) redirect("/login");
  if (!response.ok) redirect(`/courses/${encodeURIComponent(courseId)}?error=like`);
  revalidatePath(`/courses/${encodeURIComponent(courseId)}`);
}

export async function enrollInCourse(courseId: string) {
  const user = await verifySession();
  if (user.studentId === null) redirect("/courses?error=no-student-profile");
  const response = await apiRequest("/enrollments", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ courseId, studentId: user.studentId }),
  });
  if (response.status === 401) redirect("/login");
  if (response.status === 409) redirect(`/courses/${encodeURIComponent(courseId)}?enrollment=exists`);
  if (!response.ok) redirect(`/courses/${encodeURIComponent(courseId)}?enrollment=error`);
  revalidatePath("/my-courses");
  redirect("/my-courses?enrollment=created");
}
