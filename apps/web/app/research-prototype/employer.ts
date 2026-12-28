// Selector de organización empleadora (HER-10b, variante S1 sintética, R0/S0).
//
// La instantánea `SYN-UED-SEL` (formato `UED-SEL v1`, HER-10a) se descarga completa y común para
// todas las personas que llegan al ítem (opción L de D-41), se comprueba con la huella que fija la
// campaña y se busca solo en memoria. La consulta, los resultados y la organización elegida no
// salen del navegador: del envío solo forman parte V18, P18, V20 y PAR (ADR-0028 D28-07).
// Las categorías de V18 son provisionales, pendientes de revisión jurídica (OV-06-12), y los
// textos están pendientes de validación cognitiva. Solo datos sintéticos.

import { ACTIVITY_LABELS, AB, NS, OM, PNR } from "./instrument.ts";

export const SNAPSHOT_FORMAT = "UED-SEL v1";
export const NORMALIZATION_VERSION = "UED-NORM-3";
/** Ruta estática de las instantáneas, distinta de la de envío (AC28-18). */
export const SNAPSHOT_PATH = "/research-selector/";
/** Tope técnico de descarga; DU-02 sigue abierta. */
export const MAX_SNAPSHOT_BYTES = 32 * 1024 * 1024;
export const MIN_QUERY = 3;
export const MAX_QUERY = 100;
export const MAX_RESULTS = 20;

const SNAPSHOT_CODE = /^SYN-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$/;
const FINGERPRINT = /^[0-9a-f]{64}$/;
const SYNTHETIC_ID = /^SYN[0-9]{10}$/;
// Modo H11 (ADR-0029, HER-11): instantánea local con identificadores opacos, servida por
// /research-selector-h11/ solo en la interfaz de bucle local; nunca se versiona en public/.
const H11_SNAPSHOT_CODE = /^H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$/;
const H11_ID = /^(?:SYN)?[0-9]{13}$/;
export const H11_SNAPSHOT_PATH = "/research-selector-h11/";
const LOOPBACK = new Set(["localhost", "127.0.0.1"]);
// 025-G: tope de la instantánea H11 (catálogo nacional), igual que en HERMES y en la ruta local.
export const H11_MAX_SNAPSHOT_BYTES = 160 * 1024 * 1024;

/** ¿Es un pin de una instantánea H11? */
export const isH11 = (pin: Pin): boolean => H11_SNAPSHOT_CODE.test(pin.code);
const PROVINCE = /^SYN-PROV-[0-9]{2}$/;
const V20_SECTION = /^SYN-V20-([A-U])$/;

/** UED-NORM-3, definición literal compartida con HERMES (vector `normalization-vectors.json`). */
export function normalizeName(value: string): string {
  return value.toLowerCase().normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/[\p{P}\p{S}\p{Z}\p{C}]/gu, " ")
    .split(" ").filter(Boolean).join(" ");
}

// ---- V18, V20, P18 y PAR (diccionario S1 sintético, OV-06-12 a OV-06-14) ----

/** Códigos de V18 en el orden del instrumento S1 (themis.research.domain.instrument). */
export const V18_CODES: readonly string[] = [
  "SYN-V18-PRIV", "SYN-V18-PUB", "SYN-V18-EPS", "SYN-V18-NFL", "SYN-V18-OTR", "SYN-V18-INT",
  "SYN-V18-PNAT",
];
/** Grupos que la instantánea puede asignar (derivados de la fuente, nunca del nombre). */
export const V18_DERIVABLE: readonly string[] = V18_CODES.slice(0, 5);
export const V18_PNAT = "SYN-V18-PNAT";
/** Tipo declarado cuando no se encuentra o no se identifica la organización (D-36), en orden. */
export const V18_DECLARABLE: readonly string[] = [
  "SYN-V18-PRIV", "SYN-V18-PUB", "SYN-V18-EPS", "SYN-V18-NFL", "SYN-V18-INT", "SYN-V18-OTR",
];
export const V18_LABELS: Readonly<Record<string, string>> = {
  "SYN-V18-PRIV": "Empresa o sociedad privada",
  "SYN-V18-PUB": "Entidad del sector público",
  "SYN-V18-EPS": "Cooperativa u organización de la economía popular y solidaria",
  "SYN-V18-NFL": "Fundación, corporación u otra organización sin fines de lucro",
  "SYN-V18-INT": "Organismo internacional",
  "SYN-V18-OTR": "Otro tipo de organización",
  [V18_PNAT]: "Persona particular",
};

/** Tabla V03-G (diccionario §11.2): V20 usa los mismos grupos que V03 (decisión 024-F.15). */
const SECTION_GROUPS: Readonly<Record<string, readonly string[]>> = {
  act_g01: ["A"], act_g02: ["B", "C", "D", "E"], act_g03: ["F"], act_g04: ["G"],
  act_g05: ["H", "J"], act_g06: ["I"], act_g07: ["K", "L", "M", "N"], act_g08: ["O"],
  act_g09: ["P"], act_g10: ["Q"], act_g11: ["T"], act_g12: ["R", "S", "U"],
};
export const GROUP_OF_SECTION: Readonly<Record<string, string>> = Object.fromEntries(
  Object.entries(SECTION_GROUPS).flatMap(([group, sections]) => sections.map((s) => [s, group])),
);

export const DERIVED = "derived";
export const DECLARED = "declared";
export const UNKNOWN = "unknown";
export const EMPLOYER_VARIABLES = ["V18", "P18", "V20", "PAR"] as const;

/** Ítems que S1 añade a S0, como los fija la huella anclada (item_id, variable, códigos, estados). */
export const S1_ITEM_ROWS: readonly (readonly [string, string, readonly string[], readonly string[]])[] = [
  ["Q16.V18", "V18", V18_CODES, [AB, NS, OM, PNR]],
  ["Q16.P18", "P18", [DERIVED, DECLARED, UNKNOWN], []],
  ["Q16.V20", "V20", Object.keys(ACTIVITY_LABELS), [AB, NS, OM, PNR]],
  ["Q16.PAR", "PAR", [DERIVED, UNKNOWN], []],
];

export type EmployerRoute =
  | "selected" | "particular" | "not_found" | "dont_know" | "not_identified" | "refused";

/**
 * Respuesta del ítem. `route` es estado de la interfaz: no se envía. `organisation` es el
 * identificador de la entrada confirmada: solo se envía con S1 v0.2 y un listado H11 (ADR-0031),
 * para que la API lo convierta en la referencia interna; nunca se guarda en el navegador.
 */
export interface EmployerAnswer {
  readonly route: EmployerRoute;
  readonly organisation?: string;
  readonly V18: string;
  readonly P18: string;
  readonly V20: string;
  readonly PAR: string;
}

/** Valores enviados de una selección confirmada: solo los grupos de la entrada. */
export function fromSelection(entry: Entry): EmployerAnswer {
  const group = entry.v20 === null ? undefined : GROUP_OF_SECTION[V20_SECTION.exec(entry.v20)?.[1] ?? ""];
  return {
    route: "selected", V18: entry.v18, P18: DERIVED, V20: group ?? NS, PAR: group ? DERIVED : UNKNOWN,
    organisation: entry.id,
  };
}

/**
 * Valores de las demás rutas (diseño §6.1). La actividad registrada nunca se declara ni se copia
 * de V03 (OV-06-14): sin entrada confirmada, V20 es NS («no derivada»). En «no la encuentro» y
 * «prefiero no identificarla», el tipo declarado es opcional. Según el diccionario vigente
 * (R10B-09), NS solo se registra si la persona eligió «No sé» y PNR si eligió «Prefiero no
 * responder». Dejar el tipo sin marcar es una omisión: V18 es OM.
 */
export function fromRoute(route: Exclude<EmployerRoute, "selected">, declared?: string): EmployerAnswer {
  if (route === "particular") return { route, V18: V18_PNAT, P18: DECLARED, V20: NS, PAR: UNKNOWN };
  if (route === "refused") return { route, V18: PNR, P18: UNKNOWN, V20: PNR, PAR: UNKNOWN };
  if (route === "dont_know") return { route, V18: NS, P18: UNKNOWN, V20: NS, PAR: UNKNOWN };
  if (declared !== undefined && V18_DECLARABLE.includes(declared)) {
    return { route, V18: declared, P18: DECLARED, V20: NS, PAR: UNKNOWN };
  }
  const state = declared === NS || declared === PNR ? declared : OM;
  return { route, V18: state, P18: UNKNOWN, V20: NS, PAR: UNKNOWN };
}

/** Ítem presentado y dejado en blanco (OM) o no alcanzado (AB). */
export function unanswered(state: typeof OM | typeof AB): Readonly<Record<string, string>> {
  return { V18: state, P18: UNKNOWN, V20: state, PAR: UNKNOWN };
}

/** Rótulos de las rutas, comunes al ítem, la confirmación y la revisión. */
export const ROUTE_LABELS: Readonly<Record<EmployerRoute, string>> = {
  selected: "Organización elegida en la lista y confirmada",
  particular: "Trabajo o trabajé para una persona particular",
  not_found: "No la encuentro en la lista",
  dont_know: "No sé quién es mi empleador",
  not_identified: "Prefiero no decir cuál es",
  refused: "Prefiero no responder",
};

// Estados del diccionario vigente. En V18, NS y PNR son respuestas declaradas y OM es la omisión
// del tipo; V20 nunca se pregunta: NS es «no derivada». 033: los códigos (NS, PNR, OM) se
// conservan en la fila enviada, pero no se muestran a la persona.
const TYPE_STATES: Readonly<Record<string, string>> = {
  [NS]: "«No sé»",
  [PNR]: "«Prefiero no responder»",
  [OM]: "sin indicar",
};
const ACTIVITY_STATES: Readonly<Record<string, string>> = {
  [NS]: "sin dato",
  [PNR]: "«Prefiero no responder»",
};

/** 029 (ADR-0031): lo que añade una selección confirmada cuando se guarda la referencia interna. */
export const REFERENCE_SUMMARY = "y su RUC, que THEMIS convierte en un código interno protegido (no guarda el RUC ni el nombre)";

/**
 * Lo que se enviará, en categorías y estados; nunca el nombre (R10B-04). Con `reference`
 * (ADR-0031) la selección confirmada añade la referencia interna, que no es el RUC ni el nombre.
 */
export function sentSummary(answer: EmployerAnswer, reference = false): string {
  const type = V18_LABELS[answer.V18] ? `«${V18_LABELS[answer.V18]}»` : TYPE_STATES[answer.V18];
  const activity = ACTIVITY_LABELS[answer.V20] ? `«${ACTIVITY_LABELS[answer.V20]}»` : ACTIVITY_STATES[answer.V20];
  const base = `tipo de organización ${type}; actividad registrada ${activity}`;
  return reference && answer.route === "selected"
    ? `${base}; ${REFERENCE_SUMMARY}`
    : base;
}

/**
 * Respuesta declarada: la ruta que eligió la persona y lo que se enviará (R10B-09). La omisión
 * expresa («Dejar en blanco» o continuar sin responder) no es una respuesta: se envía OM y se
 * describe con `OMISSION_TEXT`.
 */
export function describeAnswer(answer: EmployerAnswer, reference = false): string {
  return `${ROUTE_LABELS[answer.route]}. Se enviará: ${sentSummary(answer, reference)}.`;
}

export const OMISSION_TEXT = "En blanco";

// ---- instantánea ----

export interface Pin {
  readonly code: string;
  readonly fingerprint: string;
}

/**
 * Instantánea sintética publicada para la demostración y el perfil desechable: release 1.0.0 del
 * generador (200 organizaciones). La reproduce `test_hermes_ued_her10a` con la semilla del archivo.
 */
export const DEMO_SELECTOR: Pin = {
  code: "SYN-UED-SEL-1.0.0",
  fingerprint: "df3bf826cb93ff14ef82fdd5fcff039a72ac39adbd20a454f87aed2134c11f5f",
};

export interface Entry {
  readonly id: string;
  readonly name: string;
  readonly trade: string | null;
  readonly province: string | null;
  readonly active: boolean;
  readonly v18: string;
  readonly v20: string | null;
  /** Formas normalizadas buscables; `former` rotula un nombre anterior. */
  readonly keys: readonly { readonly norm: string; readonly former?: string }[];
}

export interface Snapshot {
  readonly code: string;
  readonly entries: readonly Entry[];
}

const isText = (value: unknown): value is string => typeof value === "string" && value.length > 0;
const isPair = (value: unknown): value is { name: string; norm: string } =>
  typeof value === "object" && value !== null && isText((value as { name?: unknown }).name)
  && isText((value as { norm?: unknown }).norm);

function entryOf(raw: unknown, h11: boolean): Entry | null {
  if (typeof raw !== "object" || raw === null) return null;
  const e = raw as Record<string, unknown>;
  const former = e.former;
  // 025-H: en H11, un nombre real hecho solo de signos se normaliza como "" (igual que en HERMES):
  // no coincide con ninguna consulta, pero la organización sigue encontrándose por su RUC.
  const isNorm = (value: unknown): value is string => (h11 ? typeof value === "string" : isText(value));
  if (
    !isText(e.id) || !(h11 ? H11_ID : SYNTHETIC_ID).test(e.id) || !isText(e.name) || !isNorm(e.name_norm)
    || !(e.trade === null ? e.trade_norm === null : isText(e.trade) && isNorm(e.trade_norm))
    || !Array.isArray(former) || !former.every(isPair)
    || !isText(e.v18) || !V18_DERIVABLE.includes(e.v18)
    || !(e.v20 === null || (isText(e.v20) && V20_SECTION.test(e.v20)))
    || !(e.province === null || (isText(e.province) && PROVINCE.test(e.province)))
    || (e.status !== "active" && e.status !== "inactive")
  ) return null;
  return {
    id: e.id,
    name: e.name,
    trade: e.trade as string | null,
    province: e.province as string | null,
    active: e.status === "active",
    v18: e.v18,
    v20: e.v20 as string | null,
    keys: [
      { norm: e.name_norm },
      ...(e.trade_norm ? [{ norm: e.trade_norm as string }] : []),
      ...former.map((f) => ({ norm: f.norm, former: f.name })),
    ],
  };
}

/** Interpreta una instantánea ya comprobada por huella; cualquier forma inesperada la anula. */
export function parseSnapshot(text: string, code: string): Snapshot | null {
  let document: Record<string, unknown>;
  try {
    document = JSON.parse(text) as Record<string, unknown>;
  } catch {
    return null;
  }
  const rules = document?.normalization as Record<string, unknown> | undefined;
  // Un formato desconocido falla de forma cerrada (AC28-40), igual que en HERMES.
  if (document?.format !== SNAPSHOT_FORMAT || document.snapshot !== code
    || rules?.version !== NORMALIZATION_VERSION || !Array.isArray(document.entries)
    || document.entries.length === 0) return null;
  const h11 = H11_SNAPSHOT_CODE.test(code);
  const entries = document.entries.map((raw) => entryOf(raw, h11));
  return entries.every((e) => e !== null) ? { code, entries: entries as Entry[] } : null;
}

function hex(buffer: ArrayBuffer): string {
  return Array.from(new Uint8Array(buffer), (b) => b.toString(16).padStart(2, "0")).join("");
}

/**
 * Descarga común de la instantánea fijada (AC28-18): sin cookies, sin referer, sin K02 ni ningún
 * identificador. Devuelve `null` ante cualquier fallo; las demás rutas siguen disponibles (AC28-25).
 */
export async function loadSnapshot(
  pin: Pin,
  fetcher: typeof fetch = globalThis.fetch.bind(globalThis),
  hostname: string | undefined = globalThis.location?.hostname,
  published = false,
): Promise<Snapshot | null> {
  const h11 = isH11(pin);
  // H11 solo en la interfaz de bucle local o, con el acta de publicación (050: `published`, que la
  // página deriva de THEMIS_H11_PUBLICATION_ACT), desde el dominio público; el servidor exige
  // además el acta a toda petición marcada como pública. El resto, solo instantáneas sintéticas.
  if (h11 ? !(published || LOOPBACK.has(hostname ?? "")) : !SNAPSHOT_CODE.test(pin.code)) return null;
  if (!FINGERPRINT.test(pin.fingerprint)) return null;
  try {
    const response = await fetcher(`${h11 ? H11_SNAPSHOT_PATH : SNAPSHOT_PATH}${pin.code}.json`, {
      method: "GET",
      credentials: "omit",
      referrerPolicy: "no-referrer",
      mode: "same-origin",
      redirect: "error",
      signal: AbortSignal.timeout(30000),
    });
    if (!response.ok) return null;
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength > (h11 ? H11_MAX_SNAPSHOT_BYTES : MAX_SNAPSHOT_BYTES)) return null;
    if (hex(await globalThis.crypto.subtle.digest("SHA-256", bytes)) !== pin.fingerprint) return null;
    return parseSnapshot(new TextDecoder("utf-8", { fatal: true }).decode(bytes), pin.code);
  } catch {
    return null;
  }
}

export interface Hit {
  readonly entry: Entry;
  /** Nombre anterior que coincidió, para rotularlo. */
  readonly former?: string;
}

/**
 * Búsqueda local: subcadena sobre las formas normalizadas o igualdad con el identificador, de 3 a
 * 100 caracteres tras normalizar. Hasta `limit` resultados (20 por omisión), por forma normalizada
 * y posición. El identificador admite espacios, guiones y otros separadores (R10B-08, 024-F.19):
 * se compara la consulta normalizada sin espacios; la normalización UED-NORM-3 no cambia.
 */
export function searchEntries(snapshot: Snapshot, query: string, limit: number = MAX_RESULTS): Hit[] {
  const q = normalizeName(query);
  if (q.length < MIN_QUERY || q.length > MAX_QUERY) return [];
  const id = q.replaceAll(" ", "");
  // 025-G: se conservan solo los `limit` mejores (mismo orden que ordenar todo: forma
  // normalizada y posición), para que una consulta amplia no ordene cientos de miles de filas.
  const best: { hit: Hit; key: string; position: number }[] = [];
  const before = (key: string, position: number, other: { key: string; position: number }) =>
    key < other.key || (key === other.key && position < other.position);
  snapshot.entries.forEach((entry, position) => {
    let hit: Hit;
    let key: string;
    if (entry.id.toLowerCase() === id) {
      hit = { entry };
      key = q;
    } else {
      const match = entry.keys.find((k) => k.norm.includes(q));
      if (!match) return;
      hit = { entry, former: match.former };
      key = match.norm;
    }
    if (best.length === limit && !before(key, position, best[limit - 1])) return;
    let at = best.length;
    while (at > 0 && before(key, position, best[at - 1])) at -= 1;
    best.splice(at, 0, { hit, key, position });
    if (best.length > limit) best.pop();
  });
  return best.map((f) => f.hit);
}

/** Una página de resultados y si quedan más (024-F.19: aviso del límite de 20). */
export function searchPage(snapshot: Snapshot, query: string): { hits: Hit[]; more: boolean } {
  const hits = searchEntries(snapshot, query, MAX_RESULTS + 1);
  return { hits: hits.slice(0, MAX_RESULTS), more: hits.length > MAX_RESULTS };
}

export const MORE_RESULTS_TEXT =
  `Se muestran los ${MAX_RESULTS} primeros resultados. Escriba más palabras para encontrar la suya.`;

/**
 * Ejemplos de búsqueda solo para instantáneas sintéticas (código `SYN-`): ayudan a probar el
 * listado inventado y nunca se muestran con otro listado (024-F.19, auditoría UX-02-c).
 */
export const SYNTHETIC_SEARCH_EXAMPLES: readonly string[] = ["andina volcán", "gobierno autónomo", "SYN-1000000171"];

export function syntheticSearchHint(pin: Pin): string | null {
  if (!pin.code.startsWith("SYN-")) return null;
  const examples = SYNTHETIC_SEARCH_EXAMPLES.map((e) => `«${e}»`);
  return `Listado sintético de prueba: los nombres son inventados. Pruebe, por ejemplo, ${examples.slice(0, -1).join(", ")} o ${examples.at(-1)}.`;
}

/** Texto de un resultado: nombre, nombre comercial, nombre anterior, provincia y estado. */
export function hitLabel(hit: Hit): string {
  return [hit.entry.name, hitDetail(hit)].filter(Boolean).join(" · ");
}

/** 030: datos secundarios de un resultado, en una segunda línea de la lista. */
export function hitDetail({ entry, former }: Hit): string {
  return [
    entry.trade && `nombre comercial: ${entry.trade}`,
    former && `nombre anterior: ${former}`,
    entry.province && `provincia registral ${entry.province}`,
    !entry.active && "ya no está activa",
  ].filter(Boolean).join(" · ");
}
