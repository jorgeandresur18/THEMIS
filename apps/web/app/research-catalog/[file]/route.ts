// 030 (ADR-0032, Propuesto): catálogo CIUO 08 y mapa de píxeles de S1 v0.3, servidos desde la
// carpeta de custodia (fuera del repositorio), igual que el catálogo DPA 2026 de la página. Solo
// estos dos archivos, y solo si su huella es la anclada. Sin el acta H11 o ante cualquier fallo
// responde 404, sin revelar la ruta ni el motivo.
import { createHash } from "node:crypto";
import { existsSync } from "node:fs";
import { readFile, stat } from "node:fs/promises";
import { join } from "node:path";
import {
  CIUO_CATALOG_SHA256, CIUO_CATALOG_VERSION, MAP_SHA256, MAP_VERSION,
} from "../../research-prototype/instrument";
import { dpaCatalogFile, repositoryRoot } from "../../../lib/h11-snapshot";

const FILES: Readonly<Record<string, string>> = {
  [`${CIUO_CATALOG_VERSION}.json`]: CIUO_CATALOG_SHA256,
  [`${MAP_VERSION}.json`]: MAP_SHA256,
};
const MAX_BYTES = 2 * 1024 * 1024;
const headers = {
  // Archivo inmutable por su nombre y su huella: se puede reutilizar durante la sesión.
  "Cache-Control": "private, max-age=3600",
  "X-Robots-Tag": "noindex, nofollow",
  "Content-Type": "application/json",
};

export async function GET(_request: Request, context: { params: Promise<{ file: string }> }) {
  const { file } = await context.params;
  const expected = Object.hasOwn(FILES, file) ? FILES[file] : undefined;
  const repository = repositoryRoot(process.cwd(), (dir) => existsSync(join(dir, "AGENTS.md")));
  const path = expected ? dpaCatalogFile(process.env, file, repository) : null;
  if (path !== null) {
    try {
      if ((await stat(path)).size <= MAX_BYTES) {
        const bytes = await readFile(path);
        if (createHash("sha256").update(bytes).digest("hex") === expected) {
          return new Response(new Uint8Array(bytes), { headers });
        }
      }
    } catch {
      // Nunca se revela la ruta ni el motivo.
    }
  }
  return new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });
}
