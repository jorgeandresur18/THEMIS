// Organización visual del prototipo: etapas, bloques y reparto de opciones entre combobox y
// tarjetas. Son textos y agrupaciones de interfaz, no del instrumento: no cambian preguntas,
// opciones, códigos, saltos ni estados. Los títulos de etapa, de bloque y de las secciones de
// la hoja de información son propios del prototipo y quedan sujetos a revisión (CP-10).

import { cantonOptions, provinces } from "./catalog.ts";
import { visibleOptions, type FlowState, type Step } from "./flow.ts";
import { ITEM_BY_ID, type ItemId, type Option } from "./instrument.ts";
import { ACTIVITY_SEARCH_TERMS, type SearchOption } from "./search.ts";

export const STAGES = [
  "Información",
  "Requisitos",
  "Trabajo de referencia",
  "Preguntas",
  "Revisión y envío",
] as const;

export function stageOf(step: Step): number {
  if (step === "consent") return 0;
  if (step === "f1" || step === "f2") return 1;
  if (step === "guide") return 2;
  if (step === "review" || step === "confirm") return 4;
  return 3;
}

/** Bloques temáticos según las secciones de duración del cuestionario §7. */
export const BLOCKS: readonly { readonly title: string; readonly items: readonly ItemId[] }[] = [
  { title: "Lugar de trabajo", items: ["Q1", "Q2", "Q3"] },
  { title: "Actividad del lugar", items: ["Q4"] },
  { title: "Contratación y jornada", items: ["Q5", "Q6", "Q7", "Q8", "Q9"] },
  { title: "Afiliación al IESS", items: ["Q10", "Q11a", "Q11b", "Q11c"] },
  { title: "Pagos y vacaciones", items: ["Q12", "Q13", "Q14", "Q15.01"] },
];

export function blockOf(id: ItemId): string {
  return BLOCKS.find((b) => b.items.includes(id))?.title ?? "";
}

/** Títulos de sección para los párrafos de la hoja de información, en su orden. */
export const CONSENT_HEADINGS: readonly string[] = [
  "El estudio",
  "Su participación",
  "Qué se pregunta y qué riesgos tiene",
  "Uso de las respuestas",
  "Responsable, tratamiento y conservación",
];
export const WITHDRAWAL_HEADING = "Retiro";

/** Etiquetas internas del párrafo de responsable (consentimiento §1), que se destacan. */
export const CONSENT_LEAD_INS: readonly string[] = [
  "Quién trata los datos y cómo puede contactarle:",
  "Cómo se tratarán:",
  "Cuánto tiempo se conservarán:",
];

/** Ítems cuyas opciones sustantivas se eligen en un combobox con búsqueda. */
export const COMBOBOX_ITEMS: readonly ItemId[] = ["Q2", "Q3", "Q4"];

export interface SplitOptions {
  /** Opciones del combobox (unidades territoriales o grupos de actividad). */
  readonly list: SearchOption[];
  /** Resto de opciones visibles, como tarjetas (especiales, NA, NS y PNR). */
  readonly cards: Option[];
}

/**
 * Reparte las opciones visibles del ítem sin añadir ni quitar ninguna: la unión de `list` y
 * `cards` es exactamente `visibleOptions`, en el mismo orden relativo.
 */
export function splitOptions(id: ItemId, state: FlowState): SplitOptions {
  const all = visibleOptions(ITEM_BY_ID[id], state);
  if (!COMBOBOX_ITEMS.includes(id)) return { list: [], cards: all };
  let listCodes: Set<string>;
  let terms: Record<string, readonly string[]> = {};
  if (id === "Q2") listCodes = new Set(provinces().map((p) => p.code));
  else if (id === "Q3") {
    const province = state.answers.Q2;
    const cantons = typeof province === "string" ? cantonOptions(province) : [];
    listCodes = new Set(cantons.map((c) => c.code));
    terms = Object.fromEntries(cantons.map((c) => [c.code, c.terms ?? []]));
  } else {
    listCodes = new Set(ITEM_BY_ID.Q4.codes);
    terms = { ...ACTIVITY_SEARCH_TERMS };
  }
  return {
    list: all.filter((o) => listCodes.has(o.code)).map((o) => ({ ...o, terms: terms[o.code] ?? [] })),
    cards: all.filter((o) => !listCodes.has(o.code)),
  };
}

/** Divide un texto en partes normales y marcadores pendientes entre corchetes. */
export function markPending(text: string): { readonly text: string; readonly pending: boolean }[] {
  return text.split(/(\[[^\]]+\])/).filter(Boolean).map((part) => ({ text: part, pending: part.startsWith("[") }));
}
