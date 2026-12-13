const headers = { "Cache-Control": "no-store" };

export async function GET() {
  try {
    const upstream = await fetch("http://api:8000/v1/health", {
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(3500),
    });
    if (upstream.status === 200) {
      return new Response(upstream.body, {
        headers: { ...headers, "Content-Type": "application/json" },
      });
    }
  } catch {
    // The public response never includes internal addresses or errors.
  }
  return Response.json(
    { type: "urn:themis:problem:unavailable", title: "Servicio no disponible", status: 503 },
    { status: 503, headers: { ...headers, "Content-Type": "application/problem+json" } },
  );
}
