// 030 (ADR-0032, Propuesto): ocupación principal (Q4b, V21) con la clasificación oficial CIUO 08
// del INEC. El catálogo es un archivo externo de custodia (scripts/research/build_ciuo_catalog.py)
// que el servidor comprueba por su huella; nunca se copia en el repositorio ni en `public/`.
//
// La búsqueda es local y solo en memoria: la consulta y el título elegido nunca se envían. Solo
// se guarda el código del subgrupo principal (dos dígitos) del título, `ciuo_XX`. La búsqueda no
// clasifica a nadie: la persona elige siempre un título visible de la lista oficial.

import { normalize } from "./search.ts";

export const CIUO_FORMAT = "THEMIS-CIUO v1";

export interface OccupationGroup {
  readonly code: string;
  readonly name: string;
}

export interface OccupationCatalog {
  readonly groups: readonly OccupationGroup[];
  /** Títulos oficiales con su subgrupo principal. */
  readonly titles: readonly { readonly title: string; readonly group: string }[];
  readonly attribution: string;
}

/** Catálogo ya comprobado por su huella; cualquier forma inesperada lo anula (`null`). */
export function parseOccupations(text: string, version: string, groups: readonly string[]): OccupationCatalog | null {
  let doc: { format?: unknown; catalog?: unknown; groups?: unknown; titles?: unknown; attribution?: unknown };
  try {
    doc = JSON.parse(text) as typeof doc;
  } catch {
    return null;
  }
  if (doc?.format !== CIUO_FORMAT || doc.catalog !== version || !Array.isArray(doc.groups)
    || !Array.isArray(doc.titles) || typeof doc.attribution !== "string") return null;
  const known = new Set(groups);
  const parsedGroups: OccupationGroup[] = [];
  for (const g of doc.groups as { code?: unknown; name?: unknown }[]) {
    if (typeof g?.code !== "string" || typeof g.name !== "string" || !known.has(g.code)) return null;
    parsedGroups.push({ code: g.code, name: g.name });
  }
  if (parsedGroups.length !== known.size) return null;
  const titles: { title: string; group: string }[] = [];
  for (const t of doc.titles as unknown[]) {
    if (!Array.isArray(t) || t.length !== 2 || typeof t[0] !== "string" || typeof t[1] !== "string"
      || !known.has(t[1])) return null;
    titles.push({ title: t[0], group: t[1] });
  }
  return titles.length ? { groups: parsedGroups, titles, attribution: doc.attribution } : null;
}

/**
 * Raíz de una palabra para comparar sin género ni número: «enfermera», «enfermeros» y
 * «enfermero» comparten «enfermer». Solo amplía coincidencias; no cambia lo que se elige.
 */
export function stem(word: string): string {
  let w = word;
  if (w.length > 4 && w.endsWith("es")) w = w.slice(0, -2);
  else if (w.length > 3 && w.endsWith("s")) w = w.slice(0, -1);
  if (w.length > 3 && /[aoe]$/.test(w)) w = w.slice(0, -1);
  return w;
}

/**
 * Sinónimos breves y documentados del habla común hacia palabras de los títulos oficiales. Solo
 * amplían la búsqueda (la palabra original también se busca); pendientes de revisión metodológica.
 */
export const OCCUPATION_SYNONYMS: Readonly<Record<string, readonly string[]>> = {
  docente: ["profesor", "maestro"],
  obrero: ["peon", "operario"],
  chofer: ["conductor"],
  doctor: ["medico"],
};

/** Palabras de enlace que no cuentan al buscar ni al ordenar. */
const MINOR: ReadonlySet<string> = new Set(["de", "del", "la", "las", "el", "los", "y", "e", "en", "a", "o", "u", "para", "con", "por"]);

const SYNONYMS_BY_STEM: ReadonlyMap<string, readonly string[]> = new Map(
  Object.entries(OCCUPATION_SYNONYMS).map(([word, others]) => [stem(word), others.map(stem)]),
);

export interface OccupationHit {
  readonly index: number;
  readonly title: string;
  readonly group: string;
}

/** Títulos que contienen todas las palabras de la consulta (por su raíz o un sinónimo). */
export function searchOccupations(
  catalog: OccupationCatalog, query: string, limit = 40,
): { hits: OccupationHit[]; more: boolean } {
  const q = normalize(query);
  if (q.length < 2) return { hits: [], more: false };
  // Por palabra de la consulta: la propia palabra primero y después sus sinónimos, en su orden.
  const alternatives = q.split(" ").filter((t) => !MINOR.has(t))
    .map((token) => [...new Set([stem(token), ...(SYNONYMS_BY_STEM.get(stem(token)) ?? [])])]);
  if (!alternatives.length) return { hits: [], more: false };
  const scored: { hit: OccupationHit; score: number }[] = [];
  catalog.titles.forEach(({ title, group }, index) => {
    const words = normalize(title).split(" ").filter((w) => !MINOR.has(w));
    const stems = words.map(stem);
    let quality = 0;
    let position = 0;
    for (const options of alternatives) {
      let best = Infinity;
      let at = -1;
      options.forEach((o, rank) => {
        stems.forEach((s, i) => {
          // Palabra igual (0) antes que comienzo de palabra (1); un sinónimo pesa más (2 por rango).
          const q = s === o ? 0 : s.startsWith(o) || words[i].startsWith(o) ? 1 : Infinity;
          if (q + rank * 2 < best) { best = q + rank * 2; at = i; }
        });
      });
      if (at < 0) return;
      quality += best;
      position += at;
    }
    scored.push({ hit: { index, title, group }, score: (quality + Math.min(position, 4)) * 100 + words.length });
  });
  scored.sort((a, b) => a.score - b.score || a.hit.index - b.hit.index);
  return { hits: scored.slice(0, limit).map((s) => s.hit), more: scored.length > limit };
}

// Nombres de los grupos del catálogo activo, para describir la respuesta guardada.
let groupNames: ReadonlyMap<string, string> = new Map();

export function activateOccupations(catalog: OccupationCatalog | null): void {
  groupNames = new Map((catalog?.groups ?? []).map((g) => [`ciuo_${g.code}`, g.name]));
}

/** Nombre del grupo de un código `ciuo_XX`, si el catálogo está cargado. */
export function occupationGroupName(code: string): string | undefined {
  return groupNames.get(code);
}
