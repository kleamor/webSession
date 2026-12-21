"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { apiRequest } from "@/lib/api";
import { verifySession } from "@/lib/dal";

export async function cancelEnrollment(enrollmentId: string) {
  await verifySession();
  const response = await apiRequest(`/enrollments/${encodeURIComponent(enrollmentId)}`, { method: "DELETE" });
  if (response.status === 401) redirect("/login");
  if (!response.ok) redirect("/my-courses-rest?error=cancel");
  revalidatePath("/my-courses");
  revalidatePath("/my-courses-rest");
}
