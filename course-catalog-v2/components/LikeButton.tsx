import { likeCourse } from "@/app/courses/actions";
import { Button } from "@/components/ui/button";

type LikeButtonProps = {
  courseId: string;
  initialLikes: number;
};

export function LikeButton({ courseId, initialLikes }: LikeButtonProps) {
  return (
    <form action={likeCourse.bind(null, courseId)}>
      <Button
        type="submit"
        className="rounded-full border-emerald-950/15 bg-sky-100 px-4 text-sky-900 hover:bg-sky-200"
        variant="outline"
      >
        ♥ {initialLikes}
      </Button>
    </form>
  );
}
