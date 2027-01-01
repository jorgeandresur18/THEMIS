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
  readonly suios_version?: string | null;
  readonly sdh_cut?: string | null;
  readonly institutions?: readonly string[];
  readonly employees_warning: number | null;
  readonly segments: Readonly<Record<string, string>>;
  readonly ciiu: Readonly<Record<string, string>>;
}

/** Columnas del índice, en el orden de research/observatory (assemble.INDEX_COLUMNS). */
export const COL = {
  id: 0, name: 1, ruc: 2, province: 3, canton: 4, section: 5, segment: 6, year: 7, revenue: 8,
  employees: 9, sources: 10, sriStatus: 11, kind: 12, regStatus: 13, inst: 14, link: 15,
} as const;

// 039-A: tipos de organización respaldados por las fuentes. «mercantil» = compañía bajo control de
// la SCVS; las demás proceden de la clasificación oficial del SUIOS. No se deduce del nombre.
export const ORG_TYPE_LABEL: Readonly<Record<string, string>> = {
  mercantil: "Sociedad mercantil (SCVS)",
  fundacion: "Fundación",
  corporacion_1: "Corporación de primer grado",
  corporacion_2: "Corporación de segundo grado",
  corporacion_3: "Corporación de tercer grado",
  otras_os: "Otras formas de organización social",
  no_determinado: "Tipo no determinado",
};
export const ORG_TYPES = Object.keys(ORG_TYPE_LABEL);

/** Estado registral del SUIOS (no equivale al estado tributario ni al societario). */
export const REG_STATUS_LABEL: Readonly<Record<string, string>> = {
  registered: "Registrada", in_process: "En proceso de registro", dissolved: "Disuelta",
  liquidated: "Liquidada", agreement_ended: "Convenio finalizado", other: "Otro estado",
};

export const LINK_LABEL: Readonly<Record<string, string>> = {
  ruc_suios: "RUC exacto (SUIOS = SRI)",
  ruc_sdh2022: "RUC exacto del registro SDH 2022 para el mismo código SUIOS",
  candidate: "Coincidencia pendiente de confirmación (denominación idéntica)",
};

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
export type SourceFilter = "" | "scvs" | "sri" | "both" | "sri_only" | "suios" | "suios_only";
const SOURCE_FILTERS: readonly SourceFilter[] = ["scvs", "sri", "both", "sri_only", "suios", "suios_only"];
/** Cobertura de datos: una sola fuente, varias fuentes enlazadas por RUC o coincidencia pendiente. */
export type CoverageFilter = "" | "single" | "multi" | "candidate";

export interface CompanyQuery {
  readonly q: string;
  readonly province: string;
  readonly canton: string;
  readonly section: string;
  readonly segment: string;
  readonly source: SourceFilter;
  readonly status: string;
  readonly kind: string;
  readonly reg: string;
  readonly inst: string;
  readonly coverage: CoverageFilter;
  readonly sort: SortKey;
  readonly page: number;
}

export const EMPTY_QUERY: CompanyQuery = {
  q: "", province: "", canton: "", section: "", segment: "", source: "", status: "", kind: "", reg: "",
  inst: "", coverage: "", sort: "name", page: 1,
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
    source: ((SOURCE_FILTERS as readonly string[]).includes(source) ? source : "") as SourceFilter,
    status: pick("status", /^(active|inactive|suspended)?$/),
    kind: ORG_TYPES.includes(pick("kind")) ? pick("kind") : "",
    reg: Object.hasOwn(REG_STATUS_LABEL, pick("reg")) ? pick("reg") : "",
    inst: pick("inst", /^([0-9]{1,3})?$/),
    coverage: (["single", "multi", "candidate"].includes(pick("coverage")) ? pick("coverage") : "") as CoverageFilter,
    sort: (["revenue", "employees"].includes(sort) ? sort : "name") as SortKey,
    page: Number.isFinite(page) && page >= 1 && page <= 100_000 ? page : 1,
  };
}

/** Fuentes en las que figura una fila del índice: S (SCVS), R (SRI), O (SUIOS). */
export function sourcesOf(code: Cell): { scvs: boolean; sri: boolean; suios: boolean; count: number } {
  const s = String(code ?? "");
  const scvs = s.includes("S");
  const sri = s.includes("R");
  const suios = s.includes("O");
  return { scvs, sri, suios, count: Number(scvs) + Number(sri) + Number(suios) };
}

export function sourcesLabel(code: Cell): string {
  const s = sourcesOf(code);
  return [s.scvs ? "SCVS" : null, s.sri ? "SRI" : null, s.suios ? "SUIOS" : null].filter(Boolean).join(" y ") || "Sin fuente";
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
    const src = sourcesOf(r[COL.sources]);
    if (query.source === "scvs" && !src.scvs) continue;
    if (query.source === "sri" && !src.sri) continue;
    if (query.source === "both" && !(src.scvs && src.sri)) continue;
    if (query.source === "sri_only" && !(src.sri && src.count === 1)) continue;
    if (query.source === "suios" && !src.suios) continue;
    if (query.source === "suios_only" && !(src.suios && src.count === 1)) continue;
    if (query.status && r[COL.sriStatus] !== query.status) continue;
    if (query.kind && (r[COL.kind] ?? "no_determinado") !== query.kind) continue;
    if (query.reg && r[COL.regStatus] !== query.reg) continue;
    if (query.inst && String(r[COL.inst] ?? "") !== query.inst) continue;
    if (query.coverage === "single" && src.count !== 1) continue;
    if (query.coverage === "multi" && src.count < 2) continue;
    if (query.coverage === "candidate" && r[COL.link] !== "candidate") continue;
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
  /** 039-A: organizaciones sociales del SUIOS con provincia o cantón asignados. */
  readonly suios?: {
    readonly all?: number; readonly registered?: number; readonly with_ruc?: number; readonly linked?: number;
    readonly by_type?: Readonly<Record<string, number>>; readonly by_institution?: Readonly<Record<string, number>>;
  };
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
  if (src === "suios") return suiosValue(unit.suios, key);
  return NO_VALUE;
}

/** 039-A: un territorio sin registros en el SUIOS no tiene la clave `suios`: «Sin dato», nunca cero. */
function suiosValue(u: TerritoryUnit["suios"], key: string): TerritoryValue {
  if (!u) return NO_VALUE;
  if (key === "all" || key === "registered") return countValue(u[key] ?? null);
  if (key === "fundacion") return countValue(u.by_type?.fundacion ?? null);
  if (key === "corporacion") {
    const t = u.by_type ?? {};
    const parts = ["corporacion_1", "corporacion_2", "corporacion_3"].filter((k) => t[k] !== undefined);
    return parts.length ? countValue(parts.reduce((a, k) => a + (t[k] ?? 0), 0)) : NO_VALUE;
  }
  if (key === "linked_pct") {
    if (!u.all || u.linked === undefined) return NO_VALUE;
    const pct = (u.linked / u.all) * 100;
    return { value: pct, display: formatPct(pct), estimate: null, lowPrecision: false,
      note: `Derivado por THEMIS: ${formatDecimal(u.linked)} de ${formatDecimal(u.all)} organizaciones del SUIOS con RUC exacto encontrado en el SRI o la SCVS. Es cobertura del enlace entre fuentes, no un indicador de cumplimiento.` };
  }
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

/** 039-A: registro normalizado del SUIOS (HERMES-OBS-OS v1). Sin domicilio ni personas. */
export interface SuiosRecord {
  readonly code: string;
  readonly name: string;
  readonly ruc: string | null;
  readonly ruc_note: "absent" | "juridical" | "natural_form" | "malformed" | "scientific";
  readonly type: string;
  readonly classification: string | null;
  readonly status: string | null;
  readonly status_label: string | null;
  readonly agreement: string | null;
  readonly date: string | null;
  readonly date_raw?: string | null;
  readonly institution: string;
  readonly province: string | null;
  readonly canton: string | null;
  readonly location_note: string | null;
  readonly scope: string | null;
  readonly shared_ruc?: boolean;
  readonly conflict?: boolean;
}

export interface Suios2022 {
  readonly ruc: string | null;
  readonly ruc_note: string;
  readonly institution: string | null;
  readonly classification: string | null;
  readonly scope: string | null;
  readonly purpose: string | null;
  readonly updated: string | null;
  readonly status: string | null;
  readonly status_label: string | null;
  readonly province: string | null;
  readonly canton: string | null;
}

export interface SgdpnAct {
  readonly kind: "personeria" | "certificacion";
  readonly number: string | null;
  readonly date: string | null;
  readonly service: string | null;
  readonly province: string | null;
}

export interface CandidateRef {
  readonly id: string;
  readonly name: string;
  readonly ruc?: string | null;
  readonly code?: string;
  readonly province: string | null;
  readonly sources?: string;
  readonly status?: string | null;
  readonly same_province?: boolean;
}

export interface CompanyDetail {
  readonly scvs?: ScvsRecord;
  readonly history?: readonly ScvsYear[];
  readonly sri?: SriRecord | null;
  readonly ambiguous_scvs_link?: boolean;
  readonly suios?: SuiosRecord;
  readonly suios_link?: { readonly basis: "ruc_suios" | "ruc_sdh2022"; readonly ruc: string | null };
  readonly suios_2022?: Suios2022;
  readonly sgdpn_acts?: readonly SgdpnAct[];
  readonly sgdpn_acts_total?: number;
  readonly entity_candidates?: readonly CandidateRef[];
  readonly entity_candidates_total?: number;
  readonly suios_candidates?: readonly CandidateRef[];
  readonly homonyms_in_suios?: number;
  readonly suios_ruc_status?: "shared_in_suios" | "not_found_in_sri_scvs";
}

/** Nombre mostrado de una ficha, con la prioridad SCVS → SRI → SUIOS. */
export function detailName(d: CompanyDetail): string {
  return d.scvs?.name ?? d.sri?.name ?? d.suios?.name ?? "Sin denominación";
}

export function detailRuc(d: CompanyDetail): string | null {
  return d.scvs?.ruc ?? d.sri?.ruc ?? d.suios?.ruc ?? null;
}

// ---------------------------------------------------------------------------------------------
// 039-A: estado de cada fuente para una organización (sin inferencias de irregularidad)

export type SourceState = "registered" | "not_found" | "no_coverage" | "unavailable" | "candidate";

export const SOURCE_STATE_LABEL: Readonly<Record<SourceState, string>> = {
  registered: "Registrado en la fuente",
  not_found: "No encontrado en la fuente",
  no_coverage: "Fuente sin cobertura para esta organización",
  unavailable: "Información no disponible",
  candidate: "Coincidencia pendiente de confirmación",
};

export interface SourceStatus {
  readonly source: "SRI" | "SCVS" | "SUIOS" | "OTRAS";
  readonly state: SourceState;
  readonly detail: string;
}

/** 051: `available` limita el resultado a las fuentes de la construcción (la pública solo trae el SRI). */
export function sourceStates(d: CompanyDetail, available?: ReadonlySet<string>): SourceStatus[] {
  const ruc = detailRuc(d);
  const sriCandidates = (d.entity_candidates ?? []).filter((c) => (c.sources ?? "").includes("R"));
  const scvsCandidates = (d.entity_candidates ?? []).filter((c) => (c.sources ?? "").includes("S"));
  const sri: SourceStatus = d.sri
    ? { source: "SRI", state: "registered", detail: `Sociedad en el catastro del RUC (${SRI_STATUS_LABEL[d.sri.status] ?? d.sri.status}).` }
    : ruc
      ? { source: "SRI", state: "not_found", detail: "Ninguna sociedad del catastro del RUC tiene este RUC." }
      : sriCandidates.length
        ? { source: "SRI", state: "candidate", detail: "Sin RUC registrado; hay sociedades del RUC con la misma denominación normalizada, sin confirmar." }
        : { source: "SRI", state: "unavailable", detail: "Sin RUC registrado en las fuentes: no se puede buscar en el catastro del RUC." };
  const scvs: SourceStatus = d.scvs
    ? { source: "SCVS", state: "registered", detail: `Compañía bajo control de la SCVS (expediente ${d.scvs.exp}).` }
    : scvsCandidates.length
      ? { source: "SCVS", state: "candidate", detail: "Hay compañías de la SCVS con la misma denominación normalizada, sin confirmar." }
      : d.suios
        ? { source: "SCVS", state: "no_coverage", detail: "La SCVS no registra fundaciones, corporaciones ni otras organizaciones sociales sin fines de lucro." }
        : { source: "SCVS", state: "not_found", detail: "No figura en la SCVS con este RUC (puede no estar bajo su control)." };
  const suios: SourceStatus = d.suios
    ? { source: "SUIOS", state: "registered", detail: `Organización social registrada en el SUIOS (código ${d.suios.code}).` }
    : d.suios_candidates?.length
      ? { source: "SUIOS", state: "candidate", detail: "Hay organizaciones del SUIOS con la misma denominación normalizada y sin RUC, sin confirmar." }
      : d.scvs
        ? { source: "SUIOS", state: "no_coverage", detail: "El SUIOS registra organizaciones sociales sin fines de lucro, no compañías mercantiles." }
        : { source: "SUIOS", state: "not_found", detail: "Ningún registro del SUIOS tiene este RUC (muchas organizaciones del SUIOS no informan su RUC)." };
  return [sri, scvs, suios].filter((x) => !available || available.has(x.source));
}

// ---------------------------------------------------------------------------------------------
// 039-A: estado de la información por campo (preparación metodológica; sin fórmula neutrosófica)

export type InfoCategory = "confirmed" | "absent" | "contradictory" | "not_comparable" | "pending";

export const INFO_CATEGORY_LABEL: Readonly<Record<InfoCategory, string>> = {
  confirmed: "Información confirmada",
  absent: "Información ausente",
  contradictory: "Información contradictoria",
  not_comparable: "Información no comparable",
  pending: "Información pendiente de validación",
};

export interface InfoState {
  readonly field: string;
  readonly category: InfoCategory;
  readonly detail: string;
}

const compact = (s: string) => fold(s).replace(/[^a-z0-9]/g, "");

export function informationStates(d: CompanyDetail): InfoState[] {
  const out: InfoState[] = [];
  const candidate = Boolean(d.entity_candidates?.length || d.suios_candidates?.length);
  const values = (pairs: [string, string | null | undefined][]) =>
    pairs.filter((p): p is [string, string] => typeof p[1] === "string" && p[1] !== "");
  const describe = (vs: [string, string][]) => vs.map(([s, v]) => `${s}: ${v}`).join(" · ");

  const rucs = values([["SCVS", d.scvs?.ruc], ["SRI", d.sri?.ruc], ["SUIOS", d.suios?.ruc], ["SDH 2022", d.suios_2022?.ruc]]);
  const distinct = new Set(rucs.map(([, v]) => v));
  out.push(rucs.length === 0
    ? { field: "RUC", category: candidate ? "pending" : "absent", detail: candidate
      ? "Sin RUC en las fuentes; solo hay coincidencias candidatas por denominación." : "Ninguna fuente informa un RUC institucional." }
    : distinct.size > 1
      ? { field: "RUC", category: "contradictory", detail: `RUC distintos entre fuentes: ${describe(rucs)}.` }
      : { field: "RUC", category: "confirmed", detail: `${[...distinct][0]} (${rucs.map(([s]) => s).join(", ")}).` });

  const names = values([["SCVS", d.scvs?.name], ["SRI", d.sri?.name], ["SUIOS", d.suios?.name]]);
  const nameSet = new Set(names.map(([, v]) => compact(v)));
  out.push(nameSet.size > 1
    ? { field: "Denominación", category: "contradictory", detail: `Denominaciones distintas: ${describe(names)}.` }
    : { field: "Denominación", category: "confirmed", detail: names.length > 1 ? "Coincide en todas las fuentes enlazadas." : `Una sola fuente (${names[0]?.[0] ?? "—"}).` });

  const provs = values([["SCVS (domicilio)", d.scvs?.province], ["SRI (matriz)", d.sri?.province], ["SUIOS (sede)", d.suios?.province]]);
  const provSet = new Set(provs.map(([, v]) => v));
  out.push(provs.length === 0
    ? { field: "Provincia", category: "absent", detail: "Ninguna fuente asigna una provincia del catálogo DPA." }
    : provSet.size > 1
      ? { field: "Provincia", category: "not_comparable", detail: "Domicilio (SCVS), establecimiento matriz (SRI) y sede registrada (SUIOS) no son el mismo concepto: difieren y se muestran por separado." }
      : { field: "Provincia", category: "confirmed", detail: provs.length > 1 ? "Coincide en las fuentes enlazadas." : `Una sola fuente (${provs[0][0]}).` });

  const states = values([["estado tributario (SRI)", d.sri ? SRI_STATUS_LABEL[d.sri.status] : null], ["estado registral (SUIOS)", d.suios?.status_label]]);
  out.push(states.length === 0
    ? { field: "Estado", category: "absent", detail: "Sin estado en las fuentes consultadas (la SCVS no lo publica en estos archivos)." }
    : states.length > 1
      ? { field: "Estado", category: "not_comparable", detail: `${describe(states)}. Son registros con significados distintos y no se combinan.` }
      : { field: "Estado", category: "confirmed", detail: `${states[0][0]}: ${states[0][1]} (una sola fuente).` });

  const kind = d.suios?.classification ?? (d.scvs ? d.scvs.type : null);
  out.push(kind
    ? { field: "Tipo de organización", category: "confirmed", detail: `${kind} (${d.suios?.classification ? "SUIOS" : "SCVS"}).` }
    : { field: "Tipo de organización", category: "absent", detail: d.suios ? "El SUIOS no publica la clasificación de esta organización." : "El catastro del RUC no publica el tipo de sociedad." });

  if (d.suios?.date_raw) {
    out.push({ field: "Fecha de constitución o acuerdo", category: "pending", detail: `Fecha publicada no válida («${d.suios.date_raw}»): no se corrige.` });
  } else {
    const dates = values([["acuerdo o constitución (SUIOS)", d.suios?.date], ["inicio de actividades (SRI)", d.sri?.since]]);
    out.push(dates.length === 0
      ? { field: "Fecha de constitución o acuerdo", category: "absent", detail: "Sin fecha en las fuentes consultadas." }
      : dates.length > 1
        ? { field: "Fecha de constitución o acuerdo", category: "not_comparable", detail: `${describe(dates)}. Fechas de actos distintos.` }
        : { field: "Fecha de constitución o acuerdo", category: "confirmed", detail: `${dates[0][0]}: ${dates[0][1]}.` });
  }

  const linkedSources = [d.scvs, d.sri, d.suios].filter(Boolean).length;
  out.push(d.suios_link
    ? { field: "Vinculación entre fuentes", category: "confirmed", detail: LINK_LABEL[d.suios_link.basis] }
    : candidate
      ? { field: "Vinculación entre fuentes", category: "pending", detail: LINK_LABEL.candidate }
      : linkedSources > 1
        ? { field: "Vinculación entre fuentes", category: "confirmed", detail: "RUC exacto y único (SCVS = SRI)." }
        : { field: "Vinculación entre fuentes", category: "absent", detail: "Una sola fuente: no hay vinculación." });
  return out;
}

export type EvidenceState = "ok" | "warning" | "missing" | "info";

/** 039-B: etiqueta breve del estado de un componente de evidencia (el detalle va en un desplegable). */
export const EVIDENCE_STATE_SHORT: Readonly<Record<EvidenceState, string>> = {
  ok: "Sin observaciones", warning: "Revisar", missing: "Datos ausentes", info: "Informativo",
};

// ---------------------------------------------------------------------------------------------
// 039-B: presentación de la ficha según el tipo de organización y la cobertura de las fuentes

/** Tipo de organización respaldado por las fuentes (SUIOS o SCVS); nunca se deduce del nombre. */
export function orgKindOf(d: CompanyDetail): string {
  if (d.suios) return d.suios.type;
  if (d.scvs) return "mercantil";
  return "no_determinado";
}

/** Familia de presentación de la ficha: sociedad mercantil, organización social o solo tributaria. */
export function sheetFamily(d: CompanyDetail): "mercantil" | "social" | "tributaria" {
  if (d.scvs) return "mercantil";
  if (d.suios) return "social";
  return "tributaria";
}

/** Recorte explícito del procesador (texto anómalo por encima del límite); el original sigue en la custodia. */
export const TRUNCATION_MARK = " […]";
/** Longitud a partir de la cual un texto se presenta en un bloque desplegable. */
export const LONG_TEXT = 320;

export interface TextBlock {
  readonly text: string;
  readonly long: boolean;
  readonly preview: string;
  readonly truncated: boolean;
}

export function textBlock(text: string | null | undefined): TextBlock | null {
  if (!text || !text.trim()) return null;
  const long = text.length > LONG_TEXT;
  const cut = long ? text.slice(0, LONG_TEXT) : text;
  const preview = long ? `${cut.slice(0, Math.max(cut.lastIndexOf(" "), LONG_TEXT - 40)).trimEnd()}…` : text;
  return { text, long, preview, truncated: text.endsWith(TRUNCATION_MARK) };
}

/** Estado de «otras instituciones» (SDH 2022 por código SUIOS exacto; SGDPN solo por denominación). */
export function otherInstitutionsState(d: CompanyDetail): SourceStatus | null {
  const sdh = d.suios_2022;
  const acts = d.sgdpn_acts?.length ?? 0;
  if (sdh) {
    return { source: "OTRAS", state: "registered", detail: `Registro histórico de la SDH (agosto de 2022) con el mismo código SUIOS${acts ? `; además, ${acts} acto(s) de la SGDPN con denominación idéntica, sin confirmar` : ""}.` };
  }
  if (acts) return { source: "OTRAS", state: "candidate", detail: `${acts} acto(s) de la SGDPN con denominación idéntica, sin RUC ni código común: sin confirmar.` };
  if (d.suios) return { source: "OTRAS", state: "not_found", detail: "Sin registro histórico SDH 2022 para este código ni actos de la SGDPN con esta denominación." };
  return { source: "OTRAS", state: "no_coverage", detail: "SDH 2022 y SGDPN registran organizaciones sociales; no cubren sociedades sin registro en el SUIOS." };
}

// ---------------------------------------------------------------------------------------------
// 039-B: cronología institucional (solo fechas publicadas por fuentes oficiales; nada se infiere)

/** event: fecha del acontecimiento; update: actualización registrada en la fuente; cut: corte o versión de la fuente; download: descarga por THEMIS. */
export type TimelineKind = "event" | "update" | "cut" | "download";

export const TIMELINE_KIND_LABEL: Readonly<Record<TimelineKind, string>> = {
  event: "Acontecimiento", update: "Actualización registral", cut: "Corte o versión de la fuente", download: "Descarga por THEMIS",
};

export interface TimelineItem {
  /** ISO 8601 parcial (AAAA, AAAA-MM o AAAA-MM-DD), tal como lo publica la fuente. */
  readonly date: string;
  readonly kind: TimelineKind;
  readonly label: string;
  readonly source: string;
  readonly historical?: boolean;
}

export interface TimelineContext {
  readonly sriVersion: string | null;
  readonly scvsYear: number | null;
  readonly suiosVersion: string | null;
  readonly sdhCut: string | null;
  /** Fecha de la última descarga de cada fuente (AAAA-MM-DD), del manifiesto. */
  readonly downloads: Readonly<Record<string, string | null | undefined>>;
}

const ISO_PARTIAL = /^\d{4}(-\d{2}(-\d{2})?)?$/;

export function timelineOf(d: CompanyDetail, ctx: TimelineContext): TimelineItem[] {
  const out: TimelineItem[] = [];
  const push = (date: string | null | undefined, item: Omit<TimelineItem, "date">) => {
    if (date && ISO_PARTIAL.test(date)) out.push({ date, ...item });
  };
  if (d.suios) {
    push(d.suios.date, { kind: "event", label: "Acuerdo ministerial o constitución (SUIOS)", source: "SUIOS" });
  }
  if (d.sri) push(d.sri.since, { kind: "event", label: "Inicio de actividades tributarias", source: "SRI" });
  if (d.scvs?.year) push(String(d.scvs.year), { kind: "event", label: "Último estado financiero publicado (año fiscal)", source: "SCVS" });
  if (d.suios_2022) {
    push(d.suios_2022.updated, { kind: "update", label: "Última actualización registral conocida (registro de 2022)", source: "SDH", historical: true });
    push(ctx.sdhCut, { kind: "cut", label: "Corte del registro histórico SDH", source: "SDH", historical: true });
  }
  if (d.sri) push(ctx.sriVersion, { kind: "cut", label: "Versión del catastro del RUC", source: "SRI" });
  // Descargas: una sola entrada por fecha, con las fuentes descargadas ese día.
  const downloads = new Map<string, string[]>();
  const dl = (label: string, date: string | null | undefined) => {
    if (date && ISO_PARTIAL.test(date)) downloads.set(date, [...(downloads.get(date) ?? []), label]);
  };
  if (d.scvs) dl("SCVS", ctx.downloads.SCVS);
  if (d.sri) dl("SRI", ctx.downloads.SRI);
  if (d.suios) dl("SUIOS", ctx.downloads.SUIOS ?? ctx.suiosVersion);
  if (d.suios_2022) dl("SDH 2022", ctx.downloads["SDH-OS"]);
  for (const [date, labels] of downloads) {
    out.push({ date, kind: "download", label: `Descarga de los datos por THEMIS (${labels.join(", ")})`, source: labels.join(" · ") });
  }
  const rank: Record<TimelineKind, number> = { event: 0, update: 1, cut: 2, download: 3 };
  return out.sort((a, b) => a.date.localeCompare(b.date) || rank[a.kind] - rank[b.kind]);
}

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
  readonly suiosVersion?: string | null;
  readonly employeesWarning: number | null;
  readonly validation: Readonly<Record<string, string | null | undefined>>;
  /** 051: fuentes presentes en la construcción; sin él, las tres registrales. */
  readonly available?: ReadonlySet<string>;
}

/** Texto obligatorio cuando solo hay una fuente: nunca «sin discrepancias». */
export const SINGLE_SOURCE = "Comparación no disponible: una sola fuente consultada.";

/**
 * Componentes de evidencia de una ficha, descritos por separado. No se combinan en un valor
 * único ni se traducen a grados de verdad, indeterminación o falsedad.
 */
export function evidenceOf(d: CompanyDetail, ctx: EvidenceContext): EvidenceComponent[] {
  const s = d.scvs;
  const r = d.sri ?? null;
  const o = d.suios;
  const out: EvidenceComponent[] = [];
  const add = (id: EvidenceComponent["id"], state: EvidenceState, detail: string) =>
    out.push({ id, label: EVIDENCE_LABEL[id], state, detail });

  const used = [s ? "SCVS" : null, r ? "SRI" : null, o ? "SUIOS" : null].filter(Boolean) as string[];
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
  if (o) {
    if (!o.ruc) missing.push(o.ruc_note === "absent" ? "RUC en el SUIOS" : "RUC utilizable en el SUIOS (el publicado no tiene forma de RUC institucional)");
    if (!o.date) missing.push(o.date_raw ? `fecha válida en el SUIOS (publicada: «${o.date_raw}»)` : "fecha del acuerdo o de constitución en el SUIOS");
    if (!o.province) missing.push("provincia en el SUIOS");
    else if (!o.canton) missing.push("cantón en el SUIOS");
    if (!o.classification) missing.push("clasificación en el SUIOS");
  }
  add("absence", missing.length ? "missing" : "ok", missing.length
    ? `Sin dato (no es cero ni indica irregularidad): ${missing.join("; ")}.` : "Sin campos ausentes en las fuentes consultadas.");

  const disc: string[] = [];
  if (s && r && s.province && r.province && s.province !== r.province) {
    disc.push("la provincia del domicilio (SCVS) difiere de la del establecimiento matriz (SRI)");
  }
  if (o && r && o.province && r.province && o.province !== r.province) {
    disc.push("la provincia registrada en el SUIOS difiere de la del establecimiento matriz (SRI)");
  }
  if (o && r && o.status && ["dissolved", "liquidated"].includes(o.status) && r.status === "active") {
    disc.push(`estado registral «${o.status_label}» (SUIOS) y estado tributario «Activo» (SRI): registros con significados distintos; se muestran sin concluir nada`);
  }
  if (o && d.suios_2022?.ruc && o.ruc && d.suios_2022.ruc !== o.ruc) {
    disc.push("el RUC del registro SDH 2022 difiere del RUC vigente en el SUIOS para el mismo código");
  }
  if (o?.conflict) disc.push("el código SUIOS aparece en dos exportaciones con datos distintos; se conserva el primero");
  if (s?.dup_ruc) disc.push("el RUC aparece en varios expedientes de la SCVS: no se enlaza con el SRI");
  if (d.ambiguous_scvs_link) disc.push("varios expedientes SCVS comparten este RUC: enlace no establecido");
  if (d.suios_ruc_status === "shared_in_suios") disc.push("varias organizaciones del SUIOS comparten este RUC: enlace no establecido");
  if (s && ctx.employeesWarning !== null && s.employees !== null && s.employees > ctx.employeesWarning) {
    disc.push(`empleados declarados por encima de ${formatDecimal(ctx.employeesWarning)} (posible error de captura en la fuente; no se corrige)`);
  }
  if (used.length < 2 && disc.length === 0) {
    add("discrepancy", "info", SINGLE_SOURCE);
  } else {
    add("discrepancy", disc.length ? "warning" : "ok", disc.length
      ? `${disc.join("; ")}.` : `Sin discrepancias detectadas entre los campos comparables de ${used.join(", ")}.`);
  }

  const states = sourceStates(d, ctx.available);
  add("coverage", used.length > 1 ? "ok" : "info", states
    .map((x) => `${x.source}: ${SOURCE_STATE_LABEL[x.state].toLowerCase()}`).join(" · ") + ".");

  add("uncertainty", "info", "Registros administrativos declarados, no muestras: sin error de muestreo. "
    + (s ? "Las cifras financieras son las declaradas por la compañía; THEMIS no las audita. " : "")
    + (o ? "El contenido del SUIOS es el registrado por las instituciones; THEMIS solo verifica la integridad del archivo. " : "")
    + (d.entity_candidates?.length || d.suios_candidates?.length ? "Hay coincidencias por denominación sin confirmar: no se usan como vínculo." : ""));

  if (o && !s && !r) {
    add("temporal", "info", `Exportación del directorio SUIOS del ${ctx.suiosVersion ?? "—"}`
      + `${d.suios_2022 ? "; el complemento SDH es de agosto de 2022 y se muestra aparte" : ""}.`);
  } else if (o && r) {
    add("temporal", "info", `Directorio SUIOS exportado el ${ctx.suiosVersion ?? "—"}; catastro del SRI versión ${ctx.sriVersion ?? "—"}`
      + `${s ? `; estado financiero ${s.year ?? "sin estado"}` : ""}. Se describen por separado.`);
  } else if (s && r) {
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

// 056: indicadores laborales agregados de una organización a partir de R1 (contrato de la ficha).
// Por ahora ninguna construcción los trae: toda ficha muestra «Sin información suficiente». Cuando
// existan, solo podrán llegar en un bloque publicado (hermes_obs.labour) que haya superado el
// mínimo de 10 respuestas por celda, la supresión complementaria, el control de reidentificación
// y una autorización propia. Nunca se informa cuántas respuestas hay por debajo del umbral, porque
// eso revelaría la participación de alguien de esa organización.
export const LABOUR_INSUFFICIENT = "Sin información suficiente para generar indicadores laborales";
export const LABOUR_FORMAT = "THEMIS-LABOUR-ORG v1";

export interface LabourIndicator {
  readonly key: string;
  readonly label: string;
  /** Proporción publicada (0 a 1) o `null` si la celda se suprimió. */
  readonly share: number | null;
  readonly base: number | null;
}

export interface LabourBlock {
  readonly status: "insufficient" | "published";
  readonly source: string;
  readonly methodology: string;
  readonly updatedOn: string | null;
  readonly coverage: string | null;
  readonly uncertainty: string | null;
  readonly indicators: readonly LabourIndicator[];
}

export const LABOUR_SOURCE = "Cuestionario voluntario de THEMIS (R1): declaraciones de participantes, no infracciones comprobadas";
export const LABOUR_METHOD =
  "Protocolo de investigación de MNEMOSYNE (§13): proporciones con su denominador, supresión de celdas con menos de 10 respuestas y supresión complementaria";

const INSUFFICIENT_BLOCK: LabourBlock = {
  status: "insufficient",
  source: LABOUR_SOURCE,
  methodology: LABOUR_METHOD,
  updatedOn: null,
  coverage: null,
  uncertainty: null,
  indicators: [],
};

/**
 * Bloque laboral de una ficha. Solo se acepta un bloque publicado completo, con su formato, su
 * acta de publicación y cada base de al menos 10; cualquier otra cosa es «insuficiente».
 */
export function labourBlock(raw: unknown): LabourBlock {
  if (!raw || typeof raw !== "object") return INSUFFICIENT_BLOCK;
  const b = raw as Record<string, unknown>;
  if (b.format !== LABOUR_FORMAT || b.status !== "published" || typeof b.publication_act !== "string"
    || typeof b.updated_on !== "string" || typeof b.coverage !== "string" || typeof b.uncertainty !== "string"
    || !Array.isArray(b.indicators) || b.indicators.length === 0) return INSUFFICIENT_BLOCK;
  const indicators: LabourIndicator[] = [];
  for (const item of b.indicators as unknown[]) {
    const i = item as Record<string, unknown> | null;
    if (!i || typeof i.key !== "string" || typeof i.label !== "string") return INSUFFICIENT_BLOCK;
    const suppressed = i.share === null && i.base === null;
    const valid = typeof i.share === "number" && i.share >= 0 && i.share <= 1
      && typeof i.base === "number" && Number.isInteger(i.base) && i.base >= 10;
    if (!suppressed && !valid) return INSUFFICIENT_BLOCK;
    indicators.push({ key: i.key, label: i.label, share: suppressed ? null : i.share as number, base: suppressed ? null : i.base as number });
  }
  return { status: "published", source: LABOUR_SOURCE, methodology: LABOUR_METHOD, updatedOn: b.updated_on,
    coverage: b.coverage, uncertainty: b.uncertainty, indicators };
}

export const SRI_STATUS_LABEL: Readonly<Record<string, string>> = {
  active: "Activo", inactive: "Pasivo", suspended: "Suspendido", other: "Otro",
};

export const SOURCES_LABEL: Readonly<Record<string, string>> = {
  S: "SCVS", R: "SRI", SR: "SCVS y SRI", O: "SUIOS", RO: "SRI y SUIOS", SO: "SCVS y SUIOS", SRO: "SCVS, SRI y SUIOS",
};

/**
 * 052: nombre oficial en mayúsculas a forma de título. Los artículos y las preposiciones van en
 * minúscula salvo al inicio del nombre o tras un paréntesis («El Oro», «Los Ríos», «Santo Domingo de
 * los Tsáchilas»).
 */
export function titleCase(s: string): string {
  return s.toLocaleLowerCase("es").replace(/(^|[\s(-])(\p{L})/gu, (_, a: string, b: string) => a + b.toLocaleUpperCase("es"))
    .replace(/(?<=\s)(De|Del|La|Las|Los|Y|E|El)(?=\s|$)/gu, (w) => w.toLowerCase());
}
