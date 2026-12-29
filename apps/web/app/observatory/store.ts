// 039: acceso del servidor local a los agregados del observatorio (HERMES, fuentes abiertas).
// Los datos se leen de una carpeta de custodia fuera del repositorio
// (THEMIS_OBSERVATORY_DATA_DIR = <custodia>/procesados). Solo se sirven los archivos que la
// construcción declara en `exposed` de build-manifest.json y solo si su huella coincide. Las
// fuentes con licencia pendiente (custody-only/) nunca se leen desde aquí.
import { createHash } from "node:crypto";
import { existsSync } from "node:fs";
import { readFile, stat } from "node:fs/promises";
import { isAbsolute, join, relative, resolve } from "node:path";
import { repositoryRoot } from "../../lib/h11-snapshot";
import { acceptsObservatoryBuild } from "../../lib/public-profile";
import { fold, type IndexDoc } from "./model";

const MANIFEST_FORMAT = "HERMES-OBS-BUILD v1";
// 039-A: el índice con las organizaciones del SUIOS ocupa unos 95 MB (621 080 filas).
const MAX_BYTES = 160 * 1024 * 1024;
const BUILD_RE = /^[0-9]{8}T[0-9]{6}Z$/;

interface Build {
  readonly id: string;
  readonly web: string;
  readonly exposed: Readonly<Record<string, string>>;
}

let cachedBuild: { at: number; build: Build | null } | null = null;
const fileCache = new Map<string, Buffer>();
let indexCache: { build: string; doc: IndexDoc; folded: string[] } | null = null;

function dataDir(): string | null {
  const dir = process.env.THEMIS_OBSERVATORY_DATA_DIR;
  if (!dir || !isAbsolute(dir)) return null;
  const repository = repositoryRoot(process.cwd(), (d) => existsSync(join(d, "AGENTS.md")));
  const rel = relative(resolve(repository), resolve(dir));
  // Nunca dentro del repositorio.
  if (rel === "" || (!rel.startsWith("..") && !isAbsolute(rel))) return null;
  return resolve(dir);
}

function sha256(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}


/** Construcción vigente según current.json, comprobada contra la huella del manifiesto. */
export async function currentBuild(): Promise<Build | null> {
  if (cachedBuild && Date.now() - cachedBuild.at < 30_000) return cachedBuild.build;
  let build: Build | null = null;
  const dir = dataDir();
  if (dir) {
    try {
      const pointer = JSON.parse(await readFile(join(dir, "current.json"), "utf8")) as { build?: string; manifest_sha256?: string };
      if (typeof pointer.build === "string" && BUILD_RE.test(pointer.build)) {
        const raw = await readFile(join(dir, pointer.build, "build-manifest.json"));
        const manifest = JSON.parse(raw.toString("utf8")) as { format?: string; profile?: string; exposed?: Record<string, string> };
        if (sha256(raw) === pointer.manifest_sha256 && manifest.format === MANIFEST_FORMAT && manifest.exposed &&
          acceptsObservatoryBuild(manifest.profile, process.env)) {
          build = { id: pointer.build, web: join(dir, pointer.build, "web"), exposed: manifest.exposed };
        }
      }
    } catch {
      build = null;
    }
  }
  if (build?.id !== cachedBuild?.build?.id) {
    fileCache.clear();
    indexCache = null;
  }
  cachedBuild = { at: Date.now(), build };
  return build;
}

/** Bytes de un archivo expuesto, con su huella comprobada; `null` ante cualquier fallo. */
export async function exposedFile(name: string): Promise<Buffer | null> {
  const build = await currentBuild();
  if (!build || !Object.hasOwn(build.exposed, name)) return null;
  const key = `${build.id}/${name}`;
  const hit = fileCache.get(key);
  if (hit) return hit;
  try {
    const path = join(build.web, ...name.split("/"));
    if ((await stat(path)).size > MAX_BYTES) return null;
    const bytes = await readFile(path);
    if (sha256(bytes) !== build.exposed[name]) return null;
    // El índice grande no se guarda como bytes: se analiza una vez (companyIndex).
    if (!name.startsWith("companies/index")) {
      if (fileCache.size > 48) fileCache.delete(fileCache.keys().next().value as string);
      fileCache.set(key, bytes);
    }
    return bytes;
  } catch {
    return null;
  }
}

/** Índice de organizaciones en memoria del servidor; el navegador nunca lo descarga entero. */
export async function companyIndex(): Promise<{ doc: IndexDoc; folded: string[] } | null> {
  const build = await currentBuild();
  if (!build) return null;
  if (indexCache?.build === build.id) return indexCache;
  const bytes = await exposedFile("companies/index.json");
  if (!bytes) return null;
  try {
    const doc = JSON.parse(bytes.toString("utf8")) as IndexDoc;
    if (!Array.isArray(doc.rows) || !Array.isArray(doc.columns)) return null;
    indexCache = { build: build.id, doc, folded: doc.rows.map((r) => fold(String(r[1] ?? ""))) };
    return indexCache;
  } catch {
    return null;
  }
}

/** Ficha de una organización, leída de su fragmento. */
export async function companyDetail(id: string): Promise<unknown> {
  // E: expediente SCVS; R: RUC de sociedad del SRI; O: código SUIOS (039-A).
  if (!/^(E[0-9]{1,12}|R[0-9]{13}|O[0-9]{10})$/.test(id)) return null;
  // Mismo reparto que research/observatory (assemble.shard_of): dos primeros hex del SHA-256.
  const shard = createHash("sha256").update(id).digest("hex").slice(0, 2);
  const bytes = await exposedFile(`companies/detail/${shard}.json`);
  if (!bytes) return null;
  try {
    const doc = JSON.parse(bytes.toString("utf8")) as { items?: Record<string, unknown> };
    return doc.items && Object.hasOwn(doc.items, id) ? doc.items[id] : null;
  } catch {
    return null;
  }
}

export const JSON_HEADERS = {
  "Content-Type": "application/json",
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex, nofollow",
} as const;

export function notFound(): Response {
  return new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });
}
