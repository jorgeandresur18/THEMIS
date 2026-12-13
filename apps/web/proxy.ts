import { NextResponse, type NextRequest } from "next/server";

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
  return NextResponse.next();
}
