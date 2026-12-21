import { verifySession } from "@/lib/dal";
import { AssistantForm } from "./AssistantForm";

export default async function AssistantPage() {
  await verifySession();
  return (
    <section className="mx-auto max-w-2xl space-y-5">
      <h1 className="font-serif text-4xl font-black text-emerald-950">Assistant</h1>
      <AssistantForm kind="recommend" title="Your interests" />
      <AssistantForm kind="ask" title="Question about the catalog" />
      <AssistantForm kind="search" title="Search by meaning" />
    </section>
  );
}
