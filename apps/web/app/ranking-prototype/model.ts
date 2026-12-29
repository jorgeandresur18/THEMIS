// 038: modelo del explorador experimental de clasificación (rama work/ranking-prototype, sin
// integrar). Consume el conjunto FICTICIO que genera research/ranking (ranking_proto.export) con
// el motor de la propuesta 037: no recalcula intervalos ni grupos, solo filtra, ordena y resume.
// Sin puntuación compuesta (RB-13) ni posiciones: los grupos no son incumplimientos comprobados.

export const DATA_FORMAT = "THEMIS-RANK-PROTO v1";

export type Tier = "more" | "indistinct" | "less";
export type TierOrMissing = Tier | "insufficient";
export type Reference = "global" | "activity";

export interface Estimate {
  readonly p: number;
  /** Estimación contraída hacia la referencia (beta-binomial, fuerza m). */
  readonly adjusted: number;
  readonly low: number;
  readonly high: number;
  readonly reference: number;
  readonly tier: Tier;
}

export interface OrgCell {
  /** Personas que declaran la condición desfavorable. */
  readonly k: number;
  /** Respuestas válidas (denominador). */
  readonly n: number;
  /** Respuestas fuera del denominador: NS, PNR, OM, AB, NA o «todavía no me correspondía». */
  readonly excluded: number;
  readonly global: Estimate | null;
  readonly activity: Estimate | null;
}

export interface Organisation {
  readonly ref: string;
  readonly name: string;
  readonly province: string;
  readonly canton: string | null;
  readonly activity: string;
  readonly responses: number;
  readonly modality: Readonly<Record<string, number>>;
  readonly indicators: Readonly<Record<string, OrgCell>>;
}

export interface GroupCell {
  readonly k: number;
  readonly n: number;
  readonly excluded: number;
  readonly estimate: Estimate | null;
}

export interface Group {
  readonly responses: number;
  readonly organisations: number;
  readonly indicators: Readonly<Record<string, GroupCell>>;
}

export interface Parameters {
  readonly seed: number;
  readonly organisations: number;
  readonly n_min: number;
  readonly n_min_territory: number;
  readonly min_orgs_territory: number;
  readonly z: number;
  readonly strength: number;
  readonly dpa_sha256: string | null;
  readonly method: string;
}

export interface Dataset {
  readonly version: string;
  readonly parameters: Parameters;
  readonly indicators: readonly { code: string; label: string; variable: string }[];
  readonly activities: readonly string[];
  readonly references: Readonly<Record<string, { global: number; activity: Readonly<Record<string, number>> }>>;
  readonly responses: number;
  readonly organisations: readonly Organisation[];
  readonly groups: {
    readonly province: Readonly<Record<string, Group>>;
    readonly canton: Readonly<Record<string, Group>>;
    readonly sector: Readonly<Record<string, Group>>;
  };
}

/** Los seis indicadores de la propuesta 037, en su orden, con un rótulo corto. */
export const INDICATOR_SHORT: Readonly<Record<string, string>> = {
  "IND-AFI": "Sin afiliación al IESS",
  "IND-PAG": "Pagos fuera de plazo",
  "IND-D13": "Décimo tercero no recibido",
  "IND-D14": "Décimo cuarto no recibido",
  "IND-VAC": "Sin vacaciones pagadas",
  "IND-DES": "Descuentos no explicados",
};
export const INDICATOR_CODES = Object.keys(INDICATOR_SHORT);

export const TIER_LABEL: Readonly<Record<TierOrMissing, string>> = {
  more: "Más reportes que la referencia",
  indistinct: "Sin diferencia distinguible",
  less: "Menos reportes que la referencia",
  insufficient: "Datos insuficientes",
};
export const TIER_ORDER: readonly TierOrMissing[] = ["more", "indistinct", "less", "insufficient"];

/** Indicadores que dependen de la modalidad de contratación (037 §3, D-RK-04). */
export const MODALITY_DEPENDENT = new Set(["IND-AFI", "IND-D13", "IND-D14", "IND-VAC"]);
export const MODALITY_LABEL: Readonly<Record<string, string>> = {
  dependent_contract: "Contrato de trabajo",
  invoiced_services: "Servicios con factura",
  uninvoiced_services: "Servicios sin factura acordada",
  verbal_agreement: "Acuerdo verbal",
  paid_internship: "Pasantía pagada",
  other: "Otra",
};

/** Rótulo corto de los grupos de actividad de V20 (el completo es ACTIVITY_LABELS del instrumento). */
export const SECTOR_SHORT: Readonly<Record<string, string>> = {
  act_g01: "Agricultura y pesca",
  act_g02: "Industria, minas y servicios básicos",
  act_g03: "Construcción",
  act_g04: "Comercio",
  act_g05: "Transporte e información",
  act_g06: "Alojamiento y comidas",
  act_g07: "Finanzas y servicios profesionales",
  act_g08: "Administración pública",
  act_g09: "Enseñanza",
  act_g10: "Salud y asistencia social",
  act_g11: "Hogares empleadores",
  act_g12: "Arte, recreación y otros servicios",
};

const isNum = (v: unknown): v is number => typeof v === "number" && Number.isFinite(v);
const isProb = (v: unknown): v is number => isNum(v) && v >= 0 && v <= 1;

function estimateOk(e: unknown): boolean {
  if (e === null) return true;
  const x = e as Partial<Estimate> | undefined;
  return !!x && isProb(x.p) && isProb(x.adjusted) && isProb(x.low) && isProb(x.high) && isProb(x.reference)
    && x.low <= x.high && (x.tier === "more" || x.tier === "indistinct" || x.tier === "less");
}

function countsOk(c: unknown): boolean {
  const x = c as { k?: unknown; n?: unknown; excluded?: unknown } | undefined;
  return !!x && Number.isInteger(x.k) && Number.isInteger(x.n) && Number.isInteger(x.excluded)
    && (x.k as number) >= 0 && (x.k as number) <= (x.n as number) && (x.excluded as number) >= 0;
}

/**
 * Conjunto ficticio ya generado; cualquier forma inesperada, una organización sin prefijo SYN o
 * sin «SINTÉTICA» en el nombre (RB-14) lo anulan (`null`).
 */
export function parseDataset(text: string): Dataset | null {
  let doc: Record<string, unknown>;
  try {
    doc = JSON.parse(text) as Record<string, unknown>;
  } catch {
    return null;
  }
  if (doc?.format !== DATA_FORMAT || doc.synthetic !== true || typeof doc.version !== "string"
    || !doc.version.startsWith("SYN-") || !Array.isArray(doc.organisations) || !Array.isArray(doc.indicators)) return null;
  const codes = (doc.indicators as { code?: unknown }[]).map((i) => i?.code);
  if (codes.join() !== INDICATOR_CODES.join()) return null;
  for (const o of doc.organisations as Partial<Organisation>[]) {
    if (typeof o?.ref !== "string" || !/^SYN-ORG-[0-9]{4}$/.test(o.ref) || typeof o.name !== "string"
      || !o.name.includes("SINTÉTICA") || typeof o.province !== "string" || !/^[0-9]{2}$/.test(o.province)
      || (o.canton !== null && (typeof o.canton !== "string" || !o.canton.startsWith(o.province)))
      || typeof o.activity !== "string" || !Number.isInteger(o.responses) || typeof o.indicators !== "object") return null;
    for (const code of INDICATOR_CODES) {
      const c = (o.indicators as Record<string, OrgCell>)[code];
      if (!countsOk(c) || !estimateOk(c.global) || !estimateOk(c.activity)) return null;
    }
  }
  const groups = doc.groups as Dataset["groups"] | undefined;
  if (!groups || typeof groups.province !== "object" || typeof groups.canton !== "object" || typeof groups.sector !== "object") return null;
  for (const level of [groups.province, groups.canton, groups.sector]) {
    for (const g of Object.values(level)) {
      for (const c of Object.values(g.indicators ?? {})) if (!countsOk(c) || !estimateOk(c.estimate)) return null;
    }
  }
  return doc as unknown as Dataset;
}

export function tierOf(cell: OrgCell | undefined, reference: Reference): TierOrMissing {
  return cell?.[reference]?.tier ?? "insufficient";
}

export function estimateOf(org: Organisation, indicator: string, reference: Reference): Estimate | null {
  return org.indicators[indicator]?.[reference] ?? null;
}

export interface Summary {
  readonly organisations: number;
  readonly responses: number;
  /** Con al menos un indicador clasificado. */
  readonly classified: number;
  /** Sin ningún indicador con respuestas suficientes. */
  readonly insufficient: number;
  /** Organizaciones por grupo en cada indicador. */
  readonly distribution: Readonly<Record<string, Readonly<Record<TierOrMissing, number>>>>;
}

export function summarise(data: Dataset, reference: Reference): Summary {
  const distribution: Record<string, Record<TierOrMissing, number>> = {};
  for (const code of INDICATOR_CODES) distribution[code] = { more: 0, indistinct: 0, less: 0, insufficient: 0 };
  let classified = 0;
  for (const org of data.organisations) {
    let any = false;
    for (const code of INDICATOR_CODES) {
      const t = tierOf(org.indicators[code], reference);
      distribution[code][t] += 1;
      if (t !== "insufficient") any = true;
    }
    if (any) classified += 1;
  }
  return {
    organisations: data.organisations.length,
    responses: data.responses,
    classified,
    insufficient: data.organisations.length - classified,
    distribution,
  };
}

/** Minúsculas, sin tildes ni signos (igual que la búsqueda del cuestionario). */
export function fold(text: string): string {
  return text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
}

export interface Filters {
  readonly query: string;
  readonly province: string;
  readonly canton: string;
  readonly activity: string;
  readonly indicator: string;
  readonly availability: "all" | "classified" | "insufficient";
  readonly tier: TierOrMissing | "all";
  readonly reference: Reference;
}

export const EMPTY_FILTERS: Omit<Filters, "indicator" | "reference"> = {
  query: "", province: "", canton: "", activity: "", availability: "all", tier: "all",
};

export function filterOrganisations(orgs: readonly Organisation[], f: Filters): Organisation[] {
  const tokens = fold(f.query).split(" ").filter(Boolean);
  return orgs.filter((o) => {
    if (tokens.length) {
      const hay = `${fold(o.name)} ${fold(o.ref)}`;
      if (!tokens.every((t) => hay.includes(t))) return false;
    }
    if (f.province && o.province !== f.province) return false;
    if (f.canton && o.canton !== f.canton) return false;
    if (f.activity && o.activity !== f.activity) return false;
    const t = tierOf(o.indicators[f.indicator], f.reference);
    if (f.availability === "classified" && t === "insufficient") return false;
    if (f.availability === "insufficient" && t !== "insufficient") return false;
    if (f.tier !== "all" && t !== f.tier) return false;
    return true;
  });
}

export type SortKey = "tier" | "adjusted" | "n" | "name";

/**
 * Orden de los resultados. Por omisión, por grupo y, dentro de cada grupo, por nombre: la
 * propuesta 037 §5.4 evita los puestos numéricos. La estimación ajustada solo ordena; nunca se
 * muestra como posición.
 */
export function sortOrganisations(list: readonly Organisation[], key: SortKey, indicator: string,
  reference: Reference, descending = true): Organisation[] {
  const rank = (o: Organisation) => TIER_ORDER.indexOf(tierOf(o.indicators[indicator], reference));
  const adjusted = (o: Organisation) => estimateOf(o, indicator, reference)?.adjusted ?? -1;
  const n = (o: Organisation) => o.indicators[indicator]?.n ?? 0;
  const byName = (a: Organisation, b: Organisation) => a.name.localeCompare(b.name, "es");
  const sign = descending ? -1 : 1;
  const cmp: Record<SortKey, (a: Organisation, b: Organisation) => number> = {
    tier: (a, b) => (rank(a) - rank(b)) * -sign || byName(a, b),
    adjusted: (a, b) => {
      // Sin estimación, siempre al final.
      const x = adjusted(a);
      const y = adjusted(b);
      if (x < 0 || y < 0) return (y < 0 ? 0 : 1) - (x < 0 ? 0 : 1) || byName(a, b);
      return (x - y) * sign || byName(a, b);
    },
    n: (a, b) => (n(a) - n(b)) * sign || byName(a, b),
    name: (a, b) => byName(a, b) * -sign,
  };
  return [...list].sort(cmp[key]);
}

/** Tramo del mapa de calor (proporción del territorio), o el estado sin valor. */
export type HeatBin = 0 | 1 | 2 | 3 | 4 | "insufficient" | "none";
export const HEAT_EDGES = [0.1, 0.2, 0.3, 0.4] as const;

export function heatBin(cell: GroupCell | undefined): HeatBin {
  if (!cell) return "none";
  if (!cell.estimate) return "insufficient";
  const p = cell.estimate.p;
  const i = HEAT_EDGES.findIndex((edge) => p < edge);
  return (i === -1 ? 4 : i) as HeatBin;
}

export function heatLabel(bin: HeatBin): string {
  if (bin === "none") return "Sin respuestas simuladas";
  if (bin === "insufficient") return "Datos insuficientes";
  const lo = bin === 0 ? 0 : HEAT_EDGES[bin - 1];
  const hi = bin === 4 ? null : HEAT_EDGES[bin];
  return hi === null ? `${pct(lo)} o más` : `${pct(lo)} a menos de ${pct(hi)}`;
}

export function pct(value: number, digits = 0): string {
  return `${(value * 100).toLocaleString("es-EC", { maximumFractionDigits: digits, minimumFractionDigits: digits })} %`;
}

/**
 * Relación entre dos intervalos. Solo «separados» o «superpuestos»: unos intervalos separados no
 * demuestran por sí solos una diferencia (comparaciones múltiples, D-RK-03).
 */
export function overlap(a: Estimate | null, b: Estimate | null): "separate" | "overlap" | "unknown" {
  if (!a || !b) return "unknown";
  return a.high < b.low || b.high < a.low ? "separate" : "overlap";
}

/** Frase para una persona sin conocimientos estadísticos. */
export function plainSentence(cell: OrgCell, reference: Reference, nMin: number): string {
  const e = cell[reference];
  if (!e) {
    return cell.n === 0
      ? "No hay respuestas válidas para este indicador."
      : `Solo ${cell.n} ${cell.n === 1 ? "respuesta válida" : "respuestas válidas"}: hacen falta al menos ${nMin} para comparar.`;
  }
  const range = `entre ${pct(e.low)} y ${pct(e.high)}`;
  const ref = pct(e.reference);
  if (e.tier === "more") return `Con ${cell.n} respuestas, la proporción estaría ${range}: por encima de la referencia (${ref}).`;
  if (e.tier === "less") return `Con ${cell.n} respuestas, la proporción estaría ${range}: por debajo de la referencia (${ref}).`;
  return `Con ${cell.n} respuestas, la proporción estaría ${range}; incluye la referencia (${ref}), así que no se distingue de ella.`;
}

export const MAX_COMPARE = 3;

export function toggleCompare(list: readonly string[], ref: string): string[] {
  if (list.includes(ref)) return list.filter((r) => r !== ref);
  return list.length >= MAX_COMPARE ? [...list] : [...list, ref];
}
