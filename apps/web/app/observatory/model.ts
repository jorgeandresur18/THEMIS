// 039: modelo puro del observatorio laboral experimental (HERMES, datos oficiales abiertos).
// Sin dependencias: lo usan el servidor, el cliente y las pruebas (node --test).
//
// Reglas que este módulo hace cumplir:
// - Un valor ausente es `null` y se muestra como «Sin dato», nunca como cero.
// - Los importes llegan como cadenas decimales (ADR-0007): se muestran y se comparan como cadenas.
// - No hay puntuación global ni combinación de indicadores (RB-13): los componentes de evidencia
//   se describen uno a uno, sin función de verdad, indeterminación o falsedad.

export const WEB_FORMAT = "HERMES-OBS-WEB v1";
/** Convención de lectura de THEMIS, no oficial del INEC: CV mayor que este valor se marca como
 *  estimación de baja precisión y no se colorea en el mapa. */
export const CV_THRESHOLD = 15;
export const PAGE_SIZE = 25;
export const MAX_COMPARE = 3;

export type Cell = string | number | null;

export interface IndexDoc {
  readonly format: string;
  readonly build: string;
  readonly columns: readonly string[];
  readonly rows: readonly Cell[][];
  readonly scvs_year: number | null;
  readonly sri_version: string | null;
  readonly employees_warning: number | null;
  readonly segments: Readonly<Record<string, string>>;
  readonly ciiu: Readonly<Record<string, string>>;
}

/** Columnas del índice, en el orden de research/observatory (assemble.INDEX_COLUMNS). */
export const COL = {
  id: 0, name: 1, ruc: 2, province: 3, canton: 4, section: 5, segment: 6, year: 7, revenue: 8,
  employees: 9, sources: 10, sriStatus: 11,
} as const;

export function fold(s: string): string {
  return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
}

// ---------------------------------------------------------------------------------------------
// Números

/** Compara dos cadenas decimales sin convertirlas a coma flotante. `null` va siempre al final. */
export function compareDecimal(a: string | null | undefined, b: string | null | undefined): number {
  const na = a === null || a === undefined || a === "";
  const nb = b === null || b === undefined || b === "";
  if (na || nb) return na === nb ? 0 : na ? 1 : -1;
  const sa = a.startsWith("-") ? -1 : 1;
  const sb = b.startsWith("-") ? -1 : 1;
  const [ia, fa = ""] = a.replace(/^[-+]/, "").split(".");
  const [ib, fb = ""] = b.replace(/^[-+]/, "").split(".");
  const za = ia.replace(/^0+(?=\d)/, "");
  const zb = ib.replace(/^0+(?=\d)/, "");
  const isZero = (i: string, f: string) => /^0*$/.test(i) && /^0*$/.test(f);
  const ea = isZero(za, fa) ? 0 : sa;
  const eb = isZero(zb, fb) ? 0 : sb;
  if (ea !== eb) return ea < eb ? -1 : 1;
  if (ea === 0) return 0;
  let mag: number;
  if (za.length !== zb.length) mag = za.length < zb.length ? -1 : 1;
  else if (za !== zb) mag = za < zb ? -1 : 1;
  else {
    const len = Math.max(fa.length, fb.length);
    const pa = fa.padEnd(len, "0");
    const pb = fb.padEnd(len, "0");
    mag = pa === pb ? 0 : pa < pb ? -1 : 1;
  }
  return ea * mag;
}

const GROUP = /\B(?=(\d{3})+(?!\d))/g;

/** Agrupa una cadena decimal con el formato de Ecuador (punto de miles, coma decimal). */
export function formatDecimal(v: string | number | null | undefined, digits?: number): string {
  if (v === null || v === undefined || v === "") return "Sin dato";
  let s = String(v);
  if (digits !== undefined) {
    const n = Number(s);
    if (!Number.isFinite(n)) return "Sin dato";
    s = n.toFixed(digits);
  }
  const neg = s.startsWith("-");
  const [i, f] = s.replace(/^[-+]/, "").split(".");
  const body = i.replace(GROUP, ".") + (f ? `,${f}` : "");
  return neg ? `−${body}` : body;
}

export function formatMoney(v: string | null | undefined): string {
  if (v === null || v === undefined || v === "") return "Sin dato";
  const [i] = v.split(".");
  return `US$ ${formatDecimal(i)}`;
}

export function formatPct(v: string | number | null | undefined, digits = 1): string {
  return v === null || v === undefined || v === "" ? "Sin dato" : `${formatDecimal(v, digits)} %`;
}

/** Abreviatura legible de un recuento grande, solo para tarjetas (la tabla da la cifra exacta). */
export function formatCompact(v: string | number | null | undefined): string {
  if (v === null || v === undefined || v === "") return "Sin dato";
  const n = Number(v);
  if (!Number.isFinite(n)) return "Sin dato";
  if (Math.abs(n) >= 1e6) return `${formatDecimal(n / 1e6, 2)} M`;
  if (Math.abs(n) >= 1e4) return `${formatDecimal(n / 1e3, 1)} mil`;
  return formatDecimal(Math.round(n));
}

// ---------------------------------------------------------------------------------------------
// Explorador empresarial (se ejecuta en el servidor sobre el índice completo)

export type SortKey = "name" | "revenue" | "employees";
export type SourceFilter = "" | "scvs" | "sri" | "both" | "sri_only";

export interface CompanyQuery {
  readonly q: string;
  readonly province: string;
  readonly canton: string;
  readonly section: string;
  readonly segment: string;
  readonly source: SourceFilter;
  readonly status: string;
  readonly sort: SortKey;
  readonly page: number;
}

export const EMPTY_QUERY: CompanyQuery = {
  q: "", province: "", canton: "", section: "", segment: "", source: "", status: "", sort: "name", page: 1,
};

const PARAM = /^[A-Za-z0-9_]{0,24}$/;

/** Lectura estricta de los parámetros de búsqueda; lo inválido se descarta. */
export function parseQuery(params: URLSearchParams): CompanyQuery {
  const pick = (k: string, re = PARAM) => {
    const v = params.get(k) ?? "";
    return re.test(v) ? v : "";
  };
  const q = (params.get("q") ?? "").slice(0, 80);
  const source = pick("source");
  const sort = pick("sort");
  const page = Number.parseInt(params.get("page") ?? "1", 10);
  return {
    q,
    province: pick("province", /^([0-9]{2})?$/),
    canton: pick("canton", /^([0-9]{4})?$/),
    section: pick("section", /^[A-U]?$/),
    segment: pick("segment", /^[0-4]?$/),
    source: (["scvs", "sri", "both", "sri_only"].includes(source) ? source : "") as SourceFilter,
    status: pick("status", /^(active|inactive|suspended)?$/),
    sort: (["revenue", "employees"].includes(sort) ? sort : "name") as SortKey,
    page: Number.isFinite(page) && page >= 1 && page <= 100_000 ? page : 1,
  };
}

export function searchCompanies(rows: readonly Cell[][], folded: readonly string[], query: CompanyQuery,
  size = PAGE_SIZE): { total: number; page: number; pages: number; rows: Cell[][] } {
  const q = fold(query.q);
  const digits = /^[0-9]{3,13}$/.test(q) ? q : "";
  const hits: number[] = [];
  for (let i = 0; i < rows.length; i++) {
    const r = rows[i];
    if (q) {
      if (digits ? !String(r[COL.ruc] ?? "").startsWith(digits) : !folded[i].includes(q)) continue;
    }
    if (query.province && r[COL.province] !== query.province) continue;
    if (query.canton && r[COL.canton] !== query.canton) continue;
    if (query.section && r[COL.section] !== query.section) continue;
    if (query.segment && r[COL.segment] !== query.segment) continue;
    const src = r[COL.sources];
    if (query.source === "scvs" && src === "R") continue;
    if (query.source === "sri" && src === "S") continue;
    if (query.source === "both" && src !== "SR") continue;
    if (query.source === "sri_only" && src !== "R") continue;
    if (query.status && r[COL.sriStatus] !== query.status) continue;
    hits.push(i);
  }
  if (query.sort === "revenue") {
    // Mayor a menor; los nulos (sin estado financiero) siempre al final.
    const v = (i: number) => rows[i][COL.revenue] as string | null;
    hits.sort((a, b) => Number(v(a) === null) - Number(v(b) === null) || compareDecimal(v(b), v(a)) || a - b);
  } else if (query.sort === "employees") {
    const e = (i: number) => rows[i][COL.employees] as number | null;
    hits.sort((a, b) => (e(a) === null ? 1 : 0) - (e(b) === null ? 1 : 0) || (e(b) ?? 0) - (e(a) ?? 0) || a - b);
  }
  const pages = Math.max(1, Math.ceil(hits.length / size));
  const page = Math.min(query.page, pages);
  return {
    total: hits.length, page, pages,
    rows: hits.slice((page - 1) * size, page * size).map((i) => rows[i]),
  };
}

export function toggleCompare(list: readonly string[], id: string): string[] {
  if (list.includes(id)) return list.filter((x) => x !== id);
  return list.length >= MAX_COMPARE ? [...list] : [...list, id];
}

// ---------------------------------------------------------------------------------------------
// Explorador territorial

export interface Estimate {
  readonly value: string | null;
  readonly se?: string | null;
  readonly low?: string | null;
  readonly high?: string | null;
  readonly cv?: string | null;
}

export interface IndicatorMeta {
  readonly id: string;
  readonly label: string;
  readonly unit: string;
  readonly source: string;
  readonly period: string;
  readonly period_status?: string | null;
  readonly years?: readonly string[];
  readonly level: "province" | "canton";
  readonly kind: "rate" | "count" | "change";
  readonly estimate?: boolean;
  readonly derived?: boolean;
}

export interface TerritoryUnit {
  readonly name?: string;
  readonly province?: string;
  readonly enemdu_a?: Readonly<Record<string, Readonly<Record<string, Estimate>>>>;
  readonly reess?: { readonly latest?: string | null; readonly year_ago?: string | null; readonly jobs_latest?: string | null };
  readonly scvs?: Readonly<Record<string, number>>;
  readonly sri?: { readonly active?: number | null; readonly open_establishments?: number | null };
}

export interface TerritoryDoc {
  readonly provinces: Readonly<Record<string, TerritoryUnit>>;
  readonly cantons: Readonly<Record<string, TerritoryUnit>>;
  readonly national: TerritoryUnit & { readonly scvs?: unknown; readonly sri?: unknown };
  readonly indicators: readonly IndicatorMeta[];
}

export interface TerritoryValue {
  /** Número solo para colorear y ordenar; la cifra mostrada es `display`. */
  readonly value: number | null;
  readonly display: string;
  readonly estimate: Estimate | null;
  readonly lowPrecision: boolean;
  readonly note: string | null;
}

const NO_VALUE: TerritoryValue = { value: null, display: "Sin dato", estimate: null, lowPrecision: false, note: null };

export function territoryValue(unit: TerritoryUnit | undefined, ind: IndicatorMeta, year?: string): TerritoryValue {
  if (!unit) return NO_VALUE;
  const [src, key] = ind.id.split(".");
  if (src === "enemdu_a") {
    const est = unit.enemdu_a?.[key]?.[year ?? ind.period];
    if (!est || est.value === null || est.value === undefined) return NO_VALUE;
    const cv = est.cv === null || est.cv === undefined ? null : Number(est.cv);
    const low = cv !== null && cv > CV_THRESHOLD;
    return {
      value: Number(est.value), display: formatPct(est.value), estimate: est, lowPrecision: low,
      note: low ? `Coeficiente de variación ${formatDecimal(est.cv)} %: precisión baja (convención THEMIS > ${CV_THRESHOLD} %).` : null,
    };
  }
  if (src === "reess") {
    const r = unit.reess;
    if (!r) return NO_VALUE;
    if (key === "employment") return countValue(r.latest);
    if (key === "jobs") return countValue(r.jobs_latest);
    if (key === "growth") {
      if (!r.latest || !r.year_ago || Number(r.year_ago) === 0) return NO_VALUE;
      const g = (Number(r.latest) / Number(r.year_ago) - 1) * 100;
      return { value: g, display: `${g > 0 ? "+" : ""}${formatPct(g)}`, estimate: null, lowPrecision: false,
        note: "Derivado por THEMIS a partir de dos meses publicados del REESS." };
    }
  }
  if (src === "scvs") return countValue(unit.scvs?.[key] ?? null);
  if (src === "sri") return countValue(unit.sri?.[key as "active"] ?? null);
  return NO_VALUE;
}

function countValue(v: string | number | null | undefined): TerritoryValue {
  if (v === null || v === undefined || v === "") return NO_VALUE;
  return { value: Number(v), display: formatDecimal(v), estimate: null, lowPrecision: false, note: null };
}

export type HeatBin = 0 | 1 | 2 | 3 | 4 | "insufficient" | "none";

/** Quintiles de los valores disponibles. Sin dato → "none"; baja precisión → "insufficient". */
export function quintileBins(values: ReadonlyMap<string, TerritoryValue>): (code: string) => HeatBin {
  const sorted = [...values.values()].filter((v) => v.value !== null && !v.lowPrecision)
    .map((v) => v.value as number).sort((a, b) => a - b);
  const cuts = [1, 2, 3, 4].map((k) => sorted[Math.min(sorted.length - 1, Math.floor((k * sorted.length) / 5))]);
  return (code: string) => {
    const v = values.get(code);
    if (!v || v.value === null) return "none";
    if (v.lowPrecision) return "insufficient";
    let bin = 0;
    for (const c of cuts) if (v.value >= c) bin++;
    return Math.min(4, bin) as HeatBin;
  };
}

/** Límites de los quintiles para la leyenda (en el orden de los tramos). */
export function quintileRanges(values: ReadonlyMap<string, TerritoryValue>): [number, number][] {
  const sorted = [...values.values()].filter((v) => v.value !== null && !v.lowPrecision)
    .map((v) => v.value as number).sort((a, b) => a - b);
  if (sorted.length === 0) return [];
  const bin = quintileBins(values);
  const ranges: [number, number][] = [];
  for (const [code, v] of values) {
    const b = bin(code);
    if (typeof b !== "number" || v.value === null) continue;
    const r = ranges[b];
    ranges[b] = r ? [Math.min(r[0], v.value), Math.max(r[1], v.value)] : [v.value, v.value];
  }
  return ranges;
}

// ---------------------------------------------------------------------------------------------
// Fichas y componentes de evidencia (preparación neutrosófica, sin función T/I/F)

export interface SriRecord {
  readonly ruc: string;
  readonly name: string;
  readonly status: "active" | "inactive" | "suspended" | "other";
  readonly province: string | null;
  readonly canton: string | null;
  readonly ciiu: string | null;
  readonly since: string | null;
  readonly open_establishments: number;
  readonly establishments: number;
}

export interface ScvsYear {
  readonly year: number;
  readonly employees: number | null;
  readonly segment: string | null;
  readonly ingresos_ventas: string | null;
  readonly utilidad_neta: string | null;
  readonly utilidad_an_imp: string | null;
  readonly activos: string | null;
  readonly patrimonio: string | null;
}

export interface ScvsRecord extends Omit<ScvsYear, "year"> {
  readonly exp: string;
  readonly ruc: string | null;
  readonly name: string;
  readonly type: string;
  readonly province: string | null;
  readonly year?: number;
  readonly ciiu?: string | null;
  readonly section?: string | null;
  readonly dup_ruc: boolean;
}

export interface CompanyDetail {
  readonly scvs?: ScvsRecord;
  readonly history?: readonly ScvsYear[];
  readonly sri?: SriRecord | null;
  readonly ambiguous_scvs_link?: boolean;
}

export type EvidenceState = "ok" | "warning" | "missing" | "info";

export interface EvidenceComponent {
  readonly id: "quality" | "absence" | "discrepancy" | "coverage" | "uncertainty" | "temporal";
  readonly label: string;
  readonly state: EvidenceState;
  readonly detail: string;
}

export const EVIDENCE_LABEL: Readonly<Record<EvidenceComponent["id"], string>> = {
  quality: "Calidad de la fuente",
  absence: "Ausencias",
  discrepancy: "Discrepancias entre fuentes",
  coverage: "Cobertura",
  uncertainty: "Incertidumbre",
  temporal: "Compatibilidad temporal",
};

export interface EvidenceContext {
  readonly scvsYear: number | null;
  readonly sriVersion: string | null;
  readonly employeesWarning: number | null;
  readonly validation: Readonly<Record<string, string | null | undefined>>;
}

/**
 * Componentes de evidencia de una ficha, descritos por separado. No se combinan en un valor
 * único ni se traducen a grados de verdad, indeterminación o falsedad.
 */
export function evidenceOf(d: CompanyDetail, ctx: EvidenceContext): EvidenceComponent[] {
  const s = d.scvs;
  const r = d.sri ?? null;
  const out: EvidenceComponent[] = [];
  const add = (id: EvidenceComponent["id"], state: EvidenceState, detail: string) =>
    out.push({ id, label: EVIDENCE_LABEL[id], state, detail });

  const used = [s ? "SCVS" : null, r ? "SRI" : null].filter(Boolean) as string[];
  const bad = used.filter((c) => ctx.validation[c] && ctx.validation[c] !== "ok");
  add("quality", bad.length ? "warning" : "ok", bad.length
    ? `Validación con observaciones en ${bad.join(" y ")}; véase «Fuentes y actualizaciones».`
    : `Archivos oficiales íntegros (SHA-256) y validados: ${used.join(" y ")}.`);

  const missing: string[] = [];
  if (s) {
    if (!s.ruc) missing.push("RUC en la SCVS (omitido: no tiene forma de RUC de sociedad)");
    if (s.year === undefined) missing.push("estado financiero publicado");
    else {
      if (s.ingresos_ventas === null) missing.push("ingresos por ventas");
      if (s.employees === null) missing.push("empleados declarados");
      if (s.utilidad_neta === null && s.utilidad_an_imp === null) missing.push("utilidad");
    }
  }
  if (r && !r.canton) missing.push("cantón del establecimiento matriz en el SRI");
  add("absence", missing.length ? "missing" : "ok", missing.length
    ? `Sin dato (no es cero): ${missing.join("; ")}.` : "Sin campos ausentes en las fuentes consultadas.");

  const disc: string[] = [];
  if (s && r && s.province && r.province && s.province !== r.province) {
    disc.push("la provincia del domicilio (SCVS) difiere de la del establecimiento matriz (SRI)");
  }
  if (s?.dup_ruc) disc.push("el RUC aparece en varios expedientes de la SCVS: no se enlaza con el SRI");
  if (d.ambiguous_scvs_link) disc.push("varios expedientes SCVS comparten este RUC: enlace no establecido");
  if (s && ctx.employeesWarning !== null && s.employees !== null && s.employees > ctx.employeesWarning) {
    disc.push(`empleados declarados por encima de ${formatDecimal(ctx.employeesWarning)} (posible error de captura en la fuente; no se corrige)`);
  }
  add("discrepancy", disc.length ? "warning" : "ok", disc.length
    ? `${disc.join("; ")}.` : "Sin discrepancias detectadas entre los campos comparables.");

  add("coverage", s && r ? "ok" : "info", s && r
    ? "Presente en la SCVS y en el RUC del SRI, enlazada por RUC exacto."
    : s ? "Solo en la SCVS: sin registro en el RUC del SRI con el mismo RUC, o RUC omitido o ambiguo."
      : "Solo en el RUC del SRI: no figura en la SCVS (puede no estar bajo su control).");

  add("uncertainty", "info", "Registros administrativos declarados, no muestras: sin error de muestreo. "
    + "Las cifras financieras son las declaradas por la compañía; THEMIS no las audita.");

  if (s && r) {
    const sriYear = ctx.sriVersion ? Number(ctx.sriVersion.slice(0, 4)) : null;
    const gap = s.year !== undefined && sriYear !== null ? sriYear - s.year : null;
    add("temporal", gap !== null && gap > 1 ? "warning" : "info",
      `Estado financiero del año fiscal ${s.year ?? "—"}; catastro del SRI con versión ${ctx.sriVersion ?? "—"}`
      + `${gap !== null && gap > 1 ? `: ${gap} años de distancia` : ""}. Se describen por separado.`);
  } else {
    add("temporal", "info", s
      ? `Año fiscal del último estado financiero: ${s.year ?? "sin estado"}.`
      : `Versión del catastro del SRI: ${ctx.sriVersion ?? "—"}.`);
  }
  return out;
}

/** Indicadores laborales de THEMIS (propuesta 037): sin datos del estudio en el observatorio. */
export const STUDY_INDICATORS: readonly string[] = [
  "Afiliación al IESS declarada por las personas",
  "Pagos dentro del plazo",
  "Décimo tercer sueldo",
  "Décimo cuarto sueldo",
  "Vacaciones pagadas",
  "Descuentos explicados",
];

export const SRI_STATUS_LABEL: Readonly<Record<string, string>> = {
  active: "Activo", inactive: "Pasivo", suspended: "Suspendido", other: "Otro",
};

export const SOURCES_LABEL: Readonly<Record<string, string>> = {
  S: "SCVS", R: "SRI", SR: "SCVS y SRI",
};
