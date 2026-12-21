"use client";

import { useEffect, useState } from "react";

const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000/ws";
const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function RealtimeCourseCounter({ courseId }: { courseId: string }) {
  const [likes, setLikes] = useState<number | null>(null);
  const [enrolled, setEnrolled] = useState<number | null>(null);
  const [status, setStatus] = useState("переподключение...");

  useEffect(() => {
    let stopped = false;
    let delay = 1000;
    let timer: number | undefined;
    let socket: WebSocket | undefined;

    async function refresh() {
      const [course, stats] = await Promise.all([
        fetch(`${API}/courses/${encodeURIComponent(courseId)}`).then((r) => r.json() as Promise<{ likes: number }>),
        fetch(`${API}/stats/courses`).then((r) => r.json() as Promise<{ courseId: string; enrolled: number }[]>),
      ]);
      setLikes(course.likes);
      setEnrolled(stats.find((item) => item.courseId === courseId)?.enrolled ?? 0);
    }

    function retry() {
      if (stopped) return;
      setStatus("переподключение...");
      timer = window.setTimeout(connect, delay);
      delay = Math.min(delay * 2, 30000);
    }

    async function connect() {
      try {
        await refresh();
        const response = await fetch("/api/ws-ticket", { method: "POST", cache: "no-store" });
        if (response.status === 401) return setStatus("войдите, чтобы видеть обновления");
        if (!response.ok) return retry();
        const { ticket } = (await response.json()) as { ticket: string };
        if (stopped) return;
        socket = new WebSocket(`${WS_URL}?ticket=${encodeURIComponent(ticket)}`);
        socket.onopen = () => { delay = 1000; setStatus("онлайн"); void refresh(); };
        socket.onmessage = (event) => {
          const data = JSON.parse(String(event.data)) as { courseId?: string; likes?: number; enrolled?: number };
          if (data.courseId !== courseId) return;
          if (data.likes !== undefined) setLikes(data.likes);
          if (data.enrolled !== undefined) setEnrolled(data.enrolled);
        };
        socket.onclose = retry;
      } catch {
        retry();
      }
    }

    void connect();
    return () => {
      stopped = true;
      window.clearTimeout(timer);
      socket?.close();
    };
  }, [courseId]);

  return <p className="text-sm text-emerald-950/65" aria-live="polite">{enrolled ?? "–"} enrolled · {likes ?? "–"} likes · {status}</p>;
}
