// Catálogo territorial SINTÉTICO SYN-CAT-v1 para el prototipo (mismos datos ficticios que
// themis.research.domain.catalog). 029 (ADR-0031): con S1 v0.2 la página entrega el catálogo
// oficial DPA 2026 (provincias y cantones), leído de la carpeta de custodia y comprobado por su
// huella en el servidor; nunca se copia en el repositorio ni en `public/`.

import { normalize, type SearchOption } from "./search.ts";

export interface Unit {
  readonly code: string;
  readonly name: string;
  readonly level: "province" | "canton" | "special";
  readonly parent: string | null;
  readonly selectable: boolean;
}

export const UNITS: readonly Unit[] = [
  { code: "SYN-P01", name: "PROVINCIA SINTÉTICA A", level: "province", parent: null, selectable: true },
  { code: "SYN-P01-C01", name: "CANTÓN SINTÉTICA A1", level: "canton", parent: "SYN-P01", selectable: true },
  { code: "SYN-P01-C02", name: "CANTÓN SINTÉTICA A2", level: "canton", parent: "SYN-P01", selectable: true },
  { code: "SYN-P01-C03", name: "CANTÓN SINTÉTICA A3", level: "canton", parent: "SYN-P01", selectable: true },
  { code: "SYN-P02", name: "PROVINCIA SINTÉTICA B", level: "province", parent: null, selectable: true },
  { code: "SYN-P02-C01", name: "CANTÓN SINTÉTICA B1", level: "canton", parent: "SYN-P02", selectable: true },
  { code: "SYN-P05", name: "PROVINCIA SINTÉTICA E", level: "province", parent: null, selectable: true },
  { code: "SYN-P05-C01", name: "CANTÓN SINTÉTICA E1", level: "canton", parent: "SYN-P05", selectable: true },
  { code: "SYN-ZND-01", name: "ZONA SINTÉTICA NO DELIMITADA", level: "special", parent: null, selectable: false },
];

/** Alias de búsqueda: solo conducen al cantón; ni la consulta ni el alias se envían. */
export const ALIASES: readonly { readonly name: string; readonly canton: string }[] = [
  { name: "LOCALIDAD SINTÉTICA A1", canton: "SYN-P01-C01" },
  { name: "LOCALIDAD SINTÉTICA A2", canton: "SYN-P01-C02" },
  { name: "LOCALIDAD SINTÉTICA B1", canton: "SYN-P02-C01" },
];

// Catálogo activo: el sintético salvo que la apertura de S1 v0.2 active el DPA 2026.
let active: readonly Unit[] = UNITS;

/** Activa el catálogo de la versión servida (`null` vuelve al sintético). */
export function activateUnits(units: readonly Unit[] | null): void {
  active = units ?? UNITS;
}

/** Formato del archivo externo DPA 2026 (scripts/research/build_dpa_catalog.py). */
export const DPA_FORMAT = "THEMIS-DPA v1";

/**
 * Unidades del catálogo DPA 2026 ya comprobado por huella. Solo provincias, cantones y las
 * unidades 90, que nunca se pueden elegir; cualquier forma inesperada lo anula (`null`).
 */
export function parseDpaUnits(text: string, version: string): Unit[] | null {
  let document: { format?: unknown; catalog?: unknown; units?: unknown };
  try {
    document = JSON.parse(text) as typeof document;
  } catch {
    return null;
  }
  if (document?.format !== DPA_FORMAT || document.catalog !== version || !Array.isArray(document.units)) return null;
  const units: Unit[] = [];
  for (const raw of document.units as Record<string, unknown>[]) {
    const { code, name, level, parent, selectable } = raw ?? {};
    if (typeof code !== "string" || typeof name !== "string" || typeof selectable !== "boolean"
      || (level !== "province" && level !== "canton" && level !== "special")
      || (parent !== null && typeof parent !== "string") || selectable !== (level !== "special")) return null;
    units.push({ code, name, level, parent, selectable });
  }
  return units.length ? units : null;
}

export function isRegularProvince(code: unknown): boolean {
  return active.some((u) => u.code === code && u.level === "province" && u.selectable);
}

export function provinces(): readonly Unit[] {
  return active.filter((u) => u.level === "province" && u.selectable);
}

export function cantonsOf(province: string): readonly Unit[] {
  return active.filter((u) => u.level === "canton" && u.parent === province && u.selectable);
}

export function unitName(code: string): string | undefined {
  return active.find((u) => u.code === code)?.name;
}

/** Opciones de búsqueda de Q3: cantones de la provincia, con sus alias como términos. */
export function cantonOptions(province: string): SearchOption[] {
  return cantonsOf(province).map((u) => ({
    code: u.code,
    label: u.name,
    terms: ALIASES.filter((a) => a.canton === u.code).map((a) => a.name),
  }));
}

/** Ayuda de búsqueda de Q3: cantones regulares de la provincia elegida. */
export function searchCantons(province: string, query: string): string[] {
  if (!isRegularProvince(province)) return [];
  const q = normalize(query);
  if (!q) return [];
  const found = new Set<string>();
  for (const u of cantonsOf(province)) if (normalize(u.name).includes(q)) found.add(u.code);
  for (const a of ALIASES) {
    const inProvince = cantonsOf(province).some((u) => u.code === a.canton);
    if (inProvince && normalize(a.name).includes(q)) found.add(a.canton);
  }
  return [...found].sort();
}
