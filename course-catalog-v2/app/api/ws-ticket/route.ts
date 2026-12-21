import { API_URL } from "@/lib/api";
import { readToken } from "@/lib/session";

export async function POST(request: Request) {
  if (request.headers.get("origin") !== (process.env.FRONTEND_ORIGIN ?? "http://localhost:3000")) {
    return Response.json({ error: "Forbidden origin" }, { status: 403 });
  }
  const token = await readToken();
  if (!token) return Response.json({ error: "Authentication required" }, { status: 401 });
  try {
    const response = await fetch(`${API_URL}/ws/ticket`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    if (!response.ok) return Response.json({ error: "Could not create WebSocket ticket" }, { status: response.status });
    return Response.json(await response.json(), { headers: { "Cache-Control": "no-store" } });
  } catch {
    return Response.json({ error: "API unavailable" }, { status: 503 });
  }
}
