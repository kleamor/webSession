import Link from "next/link";
import { apiAuthed } from "@/lib/api";
import { verifySession } from "@/lib/dal";
import { CancelButton } from "@/components/CancelButton";
import { cancelEnrollment } from "./actions";

type Student = { id: number; name: string };
type Enrollment = { id: number; courseTitle: string; credits?: number; studentName: string };

export default async function MyCoursesRestPage({ searchParams }: { searchParams: Promise<{ error?: string }> }) {
  const user = await verifySession();
  const { error } = await searchParams;
  if (user.studentId === null) {
    return <section className="space-y-4"><h1 className="font-serif text-4xl font-bold text-emerald-950">My courses · REST</h1><p>This account does not have a student profile.</p></section>;
  }
  const student = await apiAuthed<Student>(`/students/${user.studentId}`);
  const mine = await apiAuthed<Enrollment[]>(`/students/${user.studentId}/enrollments`);

  return (
    <section className="space-y-6">
      <h1 className="font-serif text-4xl font-bold text-emerald-950">My courses · REST</h1>
      {error === "cancel" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">Could not cancel this enrollment.</p>}
      <h2 className="text-xl font-semibold text-emerald-950">{student.name}</h2>
      {mine.length ? (
        <ul className="space-y-3">
          {mine.map(({ id, courseTitle }) => (
            <li key={id} className="flex items-center justify-between gap-4 rounded-2xl border border-emerald-900/10 bg-white p-5">
              <strong>{courseTitle}</strong>
              <form action={cancelEnrollment.bind(null, String(id))}><CancelButton /></form>
            </li>
          ))}
        </ul>
      ) : <p>You are not enrolled in any courses yet.</p>}
      <Link className="text-sky-700 underline" href="/my-courses">
        Compare GraphQL version
      </Link>
    </section>
  );
}
