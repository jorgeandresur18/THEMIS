import { randomUUID } from "node:crypto";

const allowed = new Set([
  "POST auth/invitations/accept", "POST auth/login", "POST auth/logout",
  "GET auth/me", "GET admin/audit-events",
  "DELETE auth/me",
  "GET admin/sources", "POST admin/sources", "GET admin/imports", "POST admin/imports",
  "GET cases", "POST cases",
]);
const uuid = "[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}";
const financeRoutes: [RegExp, string[]][] = [
  [new RegExp(`^cases/${uuid}/(?:payments|obligations)$`, "i"), ["GET", "POST"]],
  [new RegExp(`^cases/${uuid}/obligations/${uuid}$`, "i"), ["PATCH", "DELETE"]],
  [new RegExp(`^cases/${uuid}/payments/${uuid}$`, "i"), ["PATCH"]],
  [new RegExp(`^cases/${uuid}/payments/${uuid}/void$`, "i"), ["POST"]],
  [new RegExp(`^cases/${uuid}/payments/${uuid}/allocations$`, "i"), ["PUT"]],
];
// Canal A (HER-06), solo POST. ADR-0027 D27-04 (024-F.22, E2-H01): la comprobación del estado de
// un envío anterior también pasa por el proxy; ninguna otra ruta nueva.
const researchRoutes = new Set([
  "research/s0/opening", "research/s0/events", "research/s0/submissions",
  "research/s0/submissions/status", "research/s0/withdrawals",
]);
const periodCollection = new RegExp(`^cases/${uuid}/(?:work-periods|affiliation-periods)$`, "i");
const periodDetail = new RegExp(`^cases/${uuid}/(?:work-periods|affiliation-periods)/${uuid}$`, "i");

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
  const importDetail = request.method === "GET" &&
    /^admin\/imports\/[0-9a-f-]{36}(?:\/errors)?$/i.test(path);
  const caseDetail = ["GET", "PATCH", "DELETE"].includes(request.method) &&
    /^cases\/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(path);
  const finance = financeRoutes.some(([pattern, methods]) =>
    methods.includes(request.method) && pattern.test(path)
  );
  const periods = (["GET", "POST"].includes(request.method) && periodCollection.test(path)) ||
    (["PATCH", "DELETE"].includes(request.method) && periodDetail.test(path));
  // HER-06 canal A: anónimo; nunca se reenvían cookies ni credenciales en ningún sentido.
  const research = request.method === "POST" && researchRoutes.has(path);
  if (!research && !directory && !importDetail && !caseDetail && !finance && !periods && !allowed.has(`${request.method} ${path}`)) {
    return problem(404, "Ruta no disponible");
  }
  const upload = request.method === "POST" && path === "admin/imports";

  const headers = new Headers();
  const forwarded = research ? ["content-type", "origin"] : ["content-type", "cookie", "origin", "x-csrf-token"];
  for (const name of forwarded) {
    const value = request.headers.get(name);
    if (value !== null && (!directory || name !== "cookie")) headers.set(name, value);
  }

  try {
    let body: Uint8Array<ArrayBuffer> | undefined;
    if (request.body) {
      const reader = request.body.getReader();
      const limit = upload ? 20 * 1024 * 1024 + 16 * 1024 : finance || research ? 16 * 1024 : 4096;
      const chunks: Uint8Array[] = [];
      let length = 0;
      try {
        for (;;) {
          const { done, value } = await reader.read();
          if (done) break;
          if (length + value.length > limit) {
            void reader.cancel();
            return problem(413, "Solicitud demasiado grande");
          }
          chunks.push(value);
          length += value.length;
        }
      } finally {
        reader.releaseLock();
      }
      body = new Uint8Array(length);
      let offset = 0;
      for (const chunk of chunks) {
        body.set(chunk, offset);
        offset += chunk.length;
      }
    }
    const search = ["admin/audit-events", "admin/imports", "companies", "cases"].includes(path)
      ? new URL(request.url).search : "";
    const api = await fetch(`http://api:8000/v1/${path}${search}`, {
      method: request.method, headers, body, cache: "no-store", redirect: "error",
      signal: AbortSignal.timeout(upload ? 30000 : 8000),
    });
    const outgoing = new Headers({ "Cache-Control": "no-store" });
    for (const name of ["content-type", "x-request-id", "retry-after"]) {
      const value = api.headers.get(name);
      if (value !== null) outgoing.set(name, value);
    }
    const location = api.headers.get("location");
    if (location?.startsWith("/v1/admin/imports/")) outgoing.set("Location", `/api${location}`);
    if (!research) for (const cookie of api.headers.getSetCookie()) outgoing.append("Set-Cookie", cookie);
    return new Response(api.body, { status: api.status, headers: outgoing });
  } catch {
    return problem(503, "Servicio no disponible");
  }
}

export const GET = proxy;
export const POST = proxy;
export const PATCH = proxy;
export const PUT = proxy;
export const DELETE = proxy;
