import { randomUUID } from "node:crypto";

const allowed = new Set([
  "POST auth/invitations/accept", "POST auth/login", "POST auth/logout",
  "GET auth/me", "GET admin/audit-events",
]);

function problem(status: number, title: string) {
  const id = randomUUID();
  return Response.json(
    { type: "about:blank", status, title, detail: title, request_id: id, instance: `urn:uuid:${id}` },
    { status, headers: {
      "Content-Type": "application/problem+json", "Cache-Control": "no-store", "X-Request-ID": id,
    } },
  );
}

async function proxy(request: Request, context: { params: Promise<{ segments: string[] }> }) {
  const path = (await context.params).segments.join("/");
  const directory = request.method === "GET" &&
    (path === "companies" || /^companies\/[0-9a-f-]{36}$/i.test(path));
  if (!directory && !allowed.has(`${request.method} ${path}`)) return problem(404, "Ruta no disponible");

  const headers = new Headers();
  for (const name of ["content-type", "cookie", "origin", "x-csrf-token"]) {
    const value = request.headers.get(name);
    if (value !== null && (!directory || name !== "cookie")) headers.set(name, value);
  }

  try {
    let body: Uint8Array<ArrayBuffer> | undefined;
    if (request.body) {
      const reader = request.body.getReader();
      const bytes = new Uint8Array(4096);
      let length = 0;
      try {
        for (;;) {
          const { done, value } = await reader.read();
          if (done) break;
          if (length + value.length > bytes.length) {
            void reader.cancel();
            return problem(413, "Solicitud demasiado grande");
          }
          bytes.set(value, length);
          length += value.length;
        }
      } finally {
        reader.releaseLock();
      }
      body = bytes.subarray(0, length);
    }
    const search = path === "admin/audit-events" || path === "companies" ? new URL(request.url).search : "";
    const api = await fetch(`http://api:8000/v1/${path}${search}`, {
      method: request.method, headers, body, cache: "no-store", redirect: "error",
      signal: AbortSignal.timeout(8000),
    });
    const outgoing = new Headers({ "Cache-Control": "no-store" });
    for (const name of ["content-type", "x-request-id", "retry-after"]) {
      const value = api.headers.get(name);
      if (value !== null) outgoing.set(name, value);
    }
    for (const cookie of api.headers.getSetCookie()) outgoing.append("Set-Cookie", cookie);
    return new Response(api.body, { status: api.status, headers: outgoing });
  } catch {
    return problem(503, "Servicio no disponible");
  }
}

export const GET = proxy;
export const POST = proxy;
