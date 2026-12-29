// 039: agregados ligeros del observatorio (panorama, territorio, sectores y fuentes). Solo los
// archivos de esta lista y solo si la construcción vigente los declara expuestos con su huella.
import { exposedFile, JSON_HEADERS, notFound } from "../../store";

const FILES = new Set(["panorama.json", "territory.json", "sectors.json", "sources.json"]);

export const dynamic = "force-dynamic";

export async function GET(_request: Request, context: { params: Promise<{ file: string }> }) {
  const { file } = await context.params;
  if (!FILES.has(file)) return notFound();
  const bytes = await exposedFile(file);
  return bytes ? new Response(new Uint8Array(bytes), { headers: JSON_HEADERS }) : notFound();
}
