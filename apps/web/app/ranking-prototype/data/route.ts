// 038: conjunto FICTICIO del explorador, generado en local por research/ranking
// (`python -m ranking_proto.export`) en research/ranking/out/, que no se versiona. Solo lo lee
// el servidor local; el cliente lo valida (model.ts, parseDataset) antes de usarlo.
import { existsSync } from "node:fs";
import { readFile, stat } from "node:fs/promises";
import { join } from "node:path";
import { repositoryRoot } from "../../../lib/h11-snapshot";

const FILE = "SYN-RANK-0.1.json";
const MAX_BYTES = 4 * 1024 * 1024;

export const dynamic = "force-dynamic";

export async function GET() {
  const repository = repositoryRoot(process.cwd(), (dir) => existsSync(join(dir, "AGENTS.md")));
  const path = join(repository, "research", "ranking", "out", FILE);
  try {
    if ((await stat(path)).size <= MAX_BYTES) {
      return new Response(new Uint8Array(await readFile(path)), {
        headers: {
          "Content-Type": "application/json",
          "Cache-Control": "no-store",
          "X-Robots-Tag": "noindex, nofollow",
        },
      });
    }
  } catch {
    // Sin el archivo generado, 404 sin revelar la ruta.
  }
  return new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });
}
