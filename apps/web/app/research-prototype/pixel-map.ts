// 030 (ADR-0032, Propuesto): mapa de píxeles de provincias y cantones (SYN-MAP-DPA2026, formato
// THEMIS-PIXMAP v1), generado por scripts/research/build_pixel_map.py desde la cartografía
// oficial del INEC y servido desde la carpeta de custodia. Solo códigos DPA oficiales; no usa la
// ubicación de la persona ni servicios de mapas externos. Es una ayuda para señalar con el dedo o
// el ratón: la búsqueda por nombre sigue siendo la vía accesible y la que siempre funciona.
//
// Pensado para reutilizarse más adelante con intensidades (`fill` por código), sin rankings.

export const MAP_FORMAT = "THEMIS-PIXMAP v1";
const ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";

export interface PixelGrid {
  readonly width: number;
  readonly height: number;
  /** Códigos DPA, en el orden del alfabeto de las celdas. */
  readonly legend: readonly string[];
  readonly rows: readonly string[];
}

/** Tramo horizontal de celdas de un mismo código. */
export interface Run {
  readonly code: string;
  readonly x: number;
  readonly y: number;
  readonly length: number;
}

export interface PixelMap {
  readonly national: PixelGrid;
  /** Galápagos, en un recuadro aparte. */
  readonly inset: PixelGrid;
  /** Mapa cantonal por provincia; las que no lo tienen usan solo la lista. */
  readonly provinces: Readonly<Record<string, PixelGrid>>;
  readonly attribution: string;
}

function grid(raw: unknown): PixelGrid | null {
  const g = raw as Partial<PixelGrid> | null;
  if (!g || !Number.isInteger(g.width) || !Number.isInteger(g.height) || !Array.isArray(g.legend)
    || !Array.isArray(g.rows)) return null;
  const { width, height, legend, rows } = g as PixelGrid;
  if (width < 1 || width > 200 || height < 1 || height > 200 || rows.length !== height
    || legend.length > ALPHABET.length || !legend.every((c) => typeof c === "string" && /^[0-9]{2,4}$/.test(c))) {
    return null;
  }
  const allowed = new Set([".", ...ALPHABET.slice(0, legend.length)]);
  for (const row of rows) {
    if (typeof row !== "string" || row.length !== width || [...row].some((ch) => !allowed.has(ch))) return null;
  }
  return { width, height, legend, rows };
}

/** Mapa ya comprobado por su huella; cualquier forma inesperada lo anula (`null`). */
export function parsePixelMap(text: string, catalog: string): PixelMap | null {
  let doc: Record<string, unknown>;
  try {
    doc = JSON.parse(text) as Record<string, unknown>;
  } catch {
    return null;
  }
  if (doc?.format !== MAP_FORMAT || doc.catalog !== catalog || typeof doc.attribution !== "string") return null;
  const national = grid(doc.national);
  const inset = grid(doc.inset);
  if (!national || !inset || typeof doc.provinces !== "object" || doc.provinces === null) return null;
  const provinces: Record<string, PixelGrid> = {};
  for (const [code, raw] of Object.entries(doc.provinces as Record<string, unknown>)) {
    const g = grid(raw);
    if (!/^[0-9]{2}$/.test(code) || !g || !g.legend.every((c) => c.startsWith(code))) return null;
    provinces[code] = g;
  }
  return { national, inset, provinces, attribution: doc.attribution };
}

/** Tramos horizontales del mapa: pocos rectángulos en lugar de una celda por píxel. */
export function runsOf(g: PixelGrid): Run[] {
  const runs: Run[] = [];
  g.rows.forEach((row, y) => {
    let x = 0;
    while (x < row.length) {
      const ch = row[x];
      let end = x + 1;
      while (end < row.length && row[end] === ch) end++;
      if (ch !== ".") runs.push({ code: g.legend[ALPHABET.indexOf(ch)], x, y, length: end - x });
      x = end;
    }
  });
  return runs;
}

/** Códigos que aparecen en el mapa (una provincia o cantón muy pequeño podría no tener celdas). */
export function codesOf(g: PixelGrid): Set<string> {
  return new Set(runsOf(g).map((r) => r.code));
}
