// Modo H11 (ADR-0029): sirve la instantánea local del buscador desde fuera del repositorio.
// Sin THEMIS_H11_ACT y THEMIS_H11_SNAPSHOT_DIR responde 404, igual que ante cualquier fallo.
import { existsSync } from "node:fs";
import { readFile, stat } from "node:fs/promises";
import { join } from "node:path";
import { H11_MAX_SNAPSHOT_BYTES as MAX_BYTES } from "../../research-prototype/employer";
import { h11SnapshotFile, repositoryRoot } from "../../../lib/h11-snapshot";
const headers = {
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex, nofollow",
  "Content-Type": "application/json",
};

export async function GET(request: Request, context: { params: Promise<{ code: string }> }) {
  const { code } = await context.params;
  const repository = repositoryRoot(process.cwd(), (dir) => existsSync(join(dir, "AGENTS.md")));
  // ADR-0030: el proxy público añade X-Themis-Public; sin el acta de publicación, 404.
  const viaPublicProxy = request.headers.get("x-themis-public") !== null;
  const file = h11SnapshotFile(process.env, code.replace(/\.json$/, ""), request.headers.get("host"),
    repository, viaPublicProxy);
  if (file !== null) {
    try {
      if ((await stat(file)).size <= MAX_BYTES) {
        return new Response(new Uint8Array(await readFile(file)), { headers });
      }
    } catch {
      // Nunca se revela la ruta ni el motivo.
    }
  }
  return new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });
}
