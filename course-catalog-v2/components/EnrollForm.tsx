import { enrollInCourse } from "@/app/courses/actions";
import { Button } from "@/components/ui/button";

type EnrollFormProps = {
  courseId: string;
};

export function EnrollForm({ courseId }: EnrollFormProps) {
  return (
    <form action={enrollInCourse.bind(null, courseId)} className="flex max-w-sm flex-col gap-3">
      <Button
        type="submit"
        className="w-fit rounded-full bg-emerald-700 px-5 hover:bg-emerald-600"
      >
        Enroll
      </Button>
    </form>
  );
}
