// 038: mapa de píxeles y catálogo DPA 2026 para el explorador, con las mismas restricciones de
// custodia que el cuestionario (ADR-0031, ADR-0032): se leen de una carpeta fuera del repositorio
// (THEMIS_RANKING_TERRITORY_DIR), solo estos dos archivos y solo si su huella es la anclada. Nunca
// se copian en el repositorio ni en `public/`. Sin la variable o ante cualquier fallo, 404 y el
// explorador sigue sin mapa, con los códigos de provincia.
import { createHash } from "node:crypto";
import { existsSync } from "node:fs";
import { readFile, stat } from "node:fs/promises";
import { join } from "node:path";
import {
  DPA_CATALOG_SHA256, DPA_CATALOG_VERSION, MAP_SHA256, MAP_VERSION,
} from "../../../research-prototype/instrument";
import { dpaCatalogFile, repositoryRoot } from "../../../../lib/h11-snapshot";

const FILES: Readonly<Record<string, string>> = {
  [`${MAP_VERSION}.json`]: MAP_SHA256,
  [`${DPA_CATALOG_VERSION}.json`]: DPA_CATALOG_SHA256,
};
const MAX_BYTES = 2 * 1024 * 1024;
/** Autorización del uso local de estos archivos en el prototipo: PROMPT 038. */
const ACT = "RANK-038";

export async function GET(_request: Request, context: { params: Promise<{ file: string }> }) {
  const { file } = await context.params;
  const expected = Object.hasOwn(FILES, file) ? FILES[file] : undefined;
  const repository = repositoryRoot(process.cwd(), (dir) => existsSync(join(dir, "AGENTS.md")));
  const env = { THEMIS_H11_ACT: ACT, THEMIS_H11_SNAPSHOT_DIR: process.env.THEMIS_RANKING_TERRITORY_DIR };
  // dpaCatalogFile rechaza las rutas relativas y las que están dentro del repositorio.
  const path = expected ? dpaCatalogFile(env, file, repository) : null;
  if (path !== null) {
    try {
      if ((await stat(path)).size <= MAX_BYTES) {
        const bytes = await readFile(path);
        if (createHash("sha256").update(bytes).digest("hex") === expected) {
          return new Response(new Uint8Array(bytes), {
            headers: {
              "Cache-Control": "private, max-age=3600",
              "X-Robots-Tag": "noindex, nofollow",
              "Content-Type": "application/json",
            },
          });
        }
      }
    } catch {
      // Nunca se revela la ruta ni el motivo.
    }
  }
  return new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });
}
