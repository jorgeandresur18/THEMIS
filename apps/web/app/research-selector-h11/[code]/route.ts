// Modo H11 (ADR-0029): sirve la instantánea local del buscador desde fuera del repositorio.
// Sin THEMIS_H11_ACT y THEMIS_H11_SNAPSHOT_DIR responde 404, igual que ante cualquier fallo.
import { existsSync } from "node:fs";
import { readFile, stat } from "node:fs/promises";
import { join } from "node:path";
import { h11SnapshotFile, repositoryRoot } from "../../../lib/h11-snapshot";

const MAX_BYTES = 32 * 1024 * 1024;
const headers = {
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex, nofollow",
  "Content-Type": "application/json",
};

export async function GET(request: Request, context: { params: Promise<{ code: string }> }) {
  const { code } = await context.params;
  const repository = repositoryRoot(process.cwd(), (dir) => existsSync(join(dir, "AGENTS.md")));
  const file = h11SnapshotFile(process.env, code.replace(/\.json$/, ""), request.headers.get("host"),
    repository);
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
