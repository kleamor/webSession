import { redirect } from "next/navigation";
import { apiAuthed } from "@/lib/api";
import { verifySession } from "@/lib/dal";
import { createCourse, deleteCourse, updateCourse } from "./actions";

type Course = { id: string; title: string; description: string; credits: number; level: string; isElective: boolean };

export default async function AdminPage({ searchParams }: { searchParams: Promise<{ error?: string }> }) {
  const user = await verifySession();
  if (user.role !== "admin") redirect("/courses");
  const { error } = await searchParams;
  const courses = await apiAuthed<Course[]>("/courses?page_size=100");
  return (
    <section className="space-y-8">
      <div>
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-sky-700">Administrator</p>
        <h1 className="mt-2 font-serif text-4xl font-black text-emerald-950">Manage courses</h1>
      </div>
      {error === "enrollments" && <p role="alert" className="rounded-xl bg-amber-50 p-4 text-amber-900">This course has enrollments. Cancel them before deleting the course.</p>}
      {error === "delete" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">The course could not be deleted.</p>}
      {error === "update" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">The course could not be updated.</p>}
      {error === "duplicate" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">That course ID is already in use.</p>}
      {error === "create" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">The course could not be created.</p>}
      {error === "invalid" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">Enter valid course details.</p>}
      {error === "api" && <p role="alert" className="rounded-xl bg-red-50 p-4 text-red-800">The API is unavailable. Try again later.</p>}
      <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_minmax(18rem,0.8fr)]">
        <div className="space-y-3">
          <h2 className="text-xl font-semibold text-emerald-950">Catalog</h2>
          {courses.map((course) => (
            <article key={course.id} className="space-y-4 rounded-2xl border border-emerald-900/10 bg-white p-5">
              <div className="flex items-start justify-between gap-4"><div><p className="font-semibold">{course.title}</p><p className="text-sm text-emerald-950/60">{course.id} · {course.level} · {course.credits} credits</p></div>
                <form action={deleteCourse.bind(null, course.id)}><button className="rounded-lg border border-red-900/20 px-3 py-2 text-sm font-semibold text-red-800">Delete</button></form>
              </div>
              <details>
                <summary className="cursor-pointer text-sm font-semibold text-sky-800">Edit course</summary>
                <form action={updateCourse.bind(null, course.id)} className="mt-4 grid gap-3">
                  <label className="grid gap-1 text-sm font-semibold">Title<input name="title" required minLength={2} maxLength={200} defaultValue={course.title} className="rounded-lg border p-2 font-normal" /></label>
                  <label className="grid gap-1 text-sm font-semibold">Description<textarea name="description" required maxLength={10000} rows={3} defaultValue={course.description} className="rounded-lg border p-2 font-normal" /></label>
                  <label className="grid gap-1 text-sm font-semibold">Credits<input name="credits" type="number" min={1} max={100} required defaultValue={course.credits} className="rounded-lg border p-2 font-normal" /></label>
                  <label className="grid gap-1 text-sm font-semibold">Level<select name="level" defaultValue={course.level} className="rounded-lg border p-2 font-normal"><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select></label>
                  <label className="flex items-center gap-2 text-sm"><input name="isElective" type="checkbox" defaultChecked={course.isElective} /> Elective</label>
                  <button className="rounded-xl bg-sky-700 p-3 font-semibold text-white">Save changes</button>
                </form>
              </details>
            </article>
          ))}
        </div>
        <div className="rounded-2xl border border-emerald-900/10 bg-white p-6">
          <h2 className="text-xl font-semibold text-emerald-950">Add a course</h2>
          <form action={createCourse} className="mt-5 grid gap-4">
            <label className="grid gap-1 text-sm font-semibold">ID<input name="id" required pattern="[A-Za-z0-9][A-Za-z0-9_-]*" maxLength={80} className="rounded-lg border p-2 font-normal" /></label>
            <label className="grid gap-1 text-sm font-semibold">Title<input name="title" required minLength={2} maxLength={200} className="rounded-lg border p-2 font-normal" /></label>
            <label className="grid gap-1 text-sm font-semibold">Description<textarea name="description" required maxLength={10000} rows={4} className="rounded-lg border p-2 font-normal" /></label>
            <label className="grid gap-1 text-sm font-semibold">Credits<input name="credits" type="number" min={1} max={100} required className="rounded-lg border p-2 font-normal" /></label>
            <label className="grid gap-1 text-sm font-semibold">Level<select name="level" className="rounded-lg border p-2 font-normal"><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select></label>
            <label className="flex items-center gap-2 text-sm"><input name="isElective" type="checkbox" /> Elective</label>
            <button className="rounded-xl bg-emerald-700 p-3 font-semibold text-white">Add course</button>
          </form>
        </div>
      </div>
    </section>
  );
}
