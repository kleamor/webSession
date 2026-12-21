import Link from "next/link";
import { CancelButton } from "@/components/CancelButton";
import { cancelEnrollment } from "../my-courses-rest/actions";
import { gql } from "@/lib/graphql";
import { verifySession } from "@/lib/dal";

type Student = {
  name: string;
  enrollments: { id: string; course: { title: string; credits: number; level: string } }[];
};

export default async function MyCoursesPage() {
  const user = await verifySession();
  if (user.studentId === null) {
    return <section className="space-y-4"><h1 className="font-serif text-4xl font-bold text-emerald-950">My courses · GraphQL</h1><p>This account does not have a student profile.</p></section>;
  }
  const { student } = await gql<{ student: Student | null }>(
    "query MyCourses($id: ID!) { student(id: $id) { name enrollments { id course { title credits level } } } }",
    { id: String(user.studentId) },
  );

  return (
    <section className="space-y-6">
      <h1 className="font-serif text-4xl font-bold text-emerald-950">My courses · GraphQL</h1>
      {student ? (
        <>
          <h2 className="text-xl font-semibold text-emerald-950">{student.name}</h2>
          {student.enrollments.length ? (
            <ul className="space-y-3">
              {student.enrollments.map(({ id, course }) => (
                <li key={id} className="rounded-2xl border border-emerald-900/10 bg-white p-5">
                  <strong>{course.title}</strong>
                  <p>{course.credits} credits · {course.level}</p>
                  <form action={cancelEnrollment.bind(null, id)}><CancelButton /></form>
                </li>
              ))}
            </ul>
          ) : <p>This student has no courses yet.</p>}
        </>
      ) : <p>Student profile not found.</p>}
      <Link className="text-sky-700 underline" href={`/my-courses-rest?studentId=${user.studentId}`}>
        Compare REST version
      </Link>
    </section>
  );
}
