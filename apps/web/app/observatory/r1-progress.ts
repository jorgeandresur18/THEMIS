// 056: seguimiento público de la recopilación R1 del cuestionario de THEMIS.
//
// El panel privado de investigación deja una vez por día hábil `r1-progress.json` (formato
// THEMIS-R1-PROGRESS v1) en una carpeta que la web monta en solo lectura. Solo trae el estado de
// la campaña, sus fechas, la meta y las respuestas válidas redondeadas hacia abajo a la decena:
// por debajo del umbral de divulgación dice «Menos de 10» y nunca una cifra exacta. No trae
// resultados: los resultados nacionales, provinciales y sectoriales solo se publicarán tras el
// cierre, con el control de divulgación del estudio y una autorización propia, nunca porque se
// alcance una cantidad de respuestas. Hasta entonces cualquier otro contenido se rechaza.
// Sin dependencias: lo comprueban las pruebas de node.

export const R1_PROGRESS_FORMAT = "THEMIS-R1-PROGRESS v1";

export type CampaignStatus = "draft" | "open" | "paused" | "closed";

export interface R1Progress {
  readonly study: string;
  readonly source: string;
  readonly status: CampaignStatus;
  readonly opensOn: string;
  readonly deadline: string;
  readonly goal: number;
  readonly threshold: number;
  readonly belowThreshold: boolean;
  readonly atLeast: number;
  readonly updatedOn: string;
}

/** Niveles de resultados previstos; ninguno está publicado mientras el formato sea v1. */
export const RESULT_LEVELS: readonly { readonly key: string; readonly title: string }[] = [
  { key: "national", title: "Nacional" },
  { key: "provincial", title: "Provincial" },
  { key: "sectoral", title: "Por actividad económica" },
];

const DATE = /^\d{4}-\d{2}-\d{2}$/;
const STATUSES: readonly CampaignStatus[] = ["draft", "open", "paused", "closed"];

function isDate(value: unknown): value is string {
  if (typeof value !== "string" || !DATE.test(value)) return false;
  const [y, m, d] = value.split("-").map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  return date.getUTCFullYear() === y && date.getUTCMonth() === m - 1 && date.getUTCDate() === d;
}

function isCount(value: unknown): value is number {
  return typeof value === "number" && Number.isInteger(value) && value >= 0;
}

/** Archivo del panel ya leído; cualquier forma inesperada o con resultados lo anula (`null`). */
export function parseR1Progress(text: string): R1Progress | null {
  let doc: Record<string, unknown>;
  try {
    const parsed: unknown = JSON.parse(text);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return null;
    doc = parsed as Record<string, unknown>;
  } catch {
    return null;
  }
  const participation = doc.participation as Record<string, unknown> | null | undefined;
  const results = doc.results as Record<string, unknown> | null | undefined;
  const { threshold, goal } = doc;
  if (doc.format !== R1_PROGRESS_FORMAT || typeof doc.study !== "string" || typeof doc.source !== "string") return null;
  if (!STATUSES.includes(doc.status as CampaignStatus)) return null;
  if (!isDate(doc.opens_on) || !isDate(doc.deadline) || !isDate(doc.updated_on)) return null;
  if (!isCount(goal) || goal === 0 || !isCount(threshold) || threshold < 10) return null;
  if (!participation || typeof participation !== "object") return null;
  const { at_least: atLeast, below_threshold: below } = participation;
  if (!isCount(atLeast) || atLeast % threshold !== 0 || typeof below !== "boolean" || below !== (atLeast === 0)) return null;
  // v1 nunca trae resultados: publicar exigirá otra versión del formato y su propia autorización.
  if (!results || typeof results !== "object" || results.status !== "not_published" || Object.keys(results).length !== 1) return null;
  return {
    study: doc.study,
    source: doc.source,
    status: doc.status as CampaignStatus,
    opensOn: doc.opens_on,
    deadline: doc.deadline,
    goal,
    threshold,
    belowThreshold: below,
    atLeast,
    updatedOn: doc.updated_on,
  };
}

const MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
  "septiembre", "octubre", "noviembre", "diciembre"] as const;

export function longDate(iso: string): string {
  const [y, m, d] = iso.split("-").map(Number);
  return `${d} de ${MONTHS[m - 1]} de ${y}`;
}

export function participationText(p: R1Progress): string {
  return p.belowThreshold
    ? `Menos de ${p.threshold} participaciones`
    : `Al menos ${p.atLeast.toLocaleString("es-EC")} participaciones válidas`;
}

export function statusText(p: R1Progress): string {
  switch (p.status) {
    case "open": return "Recopilación abierta";
    case "paused": return "Recopilación en pausa";
    case "closed": return "Recopilación cerrada";
    default: return "Recopilación en preparación";
  }
}

/** Porcentaje de la meta alcanzado por la cifra redondeada (entero, nunca más de 100). */
export function goalPercent(p: R1Progress): number {
  return Math.min(100, Math.floor((p.atLeast * 100) / p.goal));
}
