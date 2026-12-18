// Catálogo territorial SINTÉTICO SYN-CAT-v1 para el prototipo (mismos datos ficticios que
// themis.research.domain.catalog). No usa ni reproduce los catálogos oficiales locales.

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

export function isRegularProvince(code: unknown): boolean {
  return UNITS.some((u) => u.code === code && u.level === "province" && u.selectable);
}

export function provinces(): readonly Unit[] {
  return UNITS.filter((u) => u.level === "province" && u.selectable);
}

export function cantonsOf(province: string): readonly Unit[] {
  return UNITS.filter((u) => u.level === "canton" && u.parent === province && u.selectable);
}

export function unitName(code: string): string | undefined {
  return UNITS.find((u) => u.code === code)?.name;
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
