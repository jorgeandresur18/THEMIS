import { NextResponse, type NextRequest } from "next/server";
import { isInternalPath, isPublicPilot } from "./lib/public-profile";
import { isResearchPage, newNonce, researchCsp } from "./lib/research-csp";

export function proxy(request: NextRequest) {
  const port = process.env.THEMIS_WEB_PORT;
  const host = request.headers.get("host");
  const origin = request.headers.get("origin");
  const allowed = port !== undefined &&
    (host === `127.0.0.1:${port}` || host === `localhost:${port}`);

  if (!allowed || (origin && origin !== `http://${host}`)) {
    return NextResponse.json(
      { type: "urn:themis:problem:invalid_origin", title: "Origen no autorizado", status: 403 },
      { status: 403, headers: {
        "Content-Type": "application/problem+json",
        "Cache-Control": "no-store",
      } },
    );
  }
  // 032: el perfil público del piloto no expone los módulos internos.
  if (isPublicPilot(process.env) && isInternalPath(request.nextUrl.pathname)) {
    return NextResponse.json(
      { type: "about:blank", title: "No encontrado", status: 404 },
      { status: 404, headers: { "Content-Type": "application/problem+json", "Cache-Control": "no-store" } },
    );
  }
  if (isResearchPage(request.nextUrl.pathname)) {
    // 024-F.1 E0.3: CSP con nonce por petición. Next.js lee el nonce de la cabecera de la
    // petición y lo aplica a sus scripts; las páginas científicas ya son dinámicas.
    const csp = researchCsp(newNonce(), process.env.NODE_ENV === "development");
    const headers = new Headers(request.headers);
    headers.set("Content-Security-Policy", csp);
    const response = NextResponse.next({ request: { headers } });
    response.headers.set("Content-Security-Policy", csp);
    return response;
  }
  return NextResponse.next();
}
