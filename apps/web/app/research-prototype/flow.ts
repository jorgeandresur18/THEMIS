// Recorrido del instrumento S0 en el cliente (cuestionario §6): consentimiento, filtros, saltos,
// invalidaciones al volver atrás, envío explícito (PP-11) y clasificación OM/AB/SE de la rama
// vigente. Reproduce el modelo de referencia de research/mnemosyne (flow.py).
//
// No es un validador: no aplica RL-01, RL-03 ni RL-04. La admisión corresponde exclusivamente
// al backend (themis.research.domain.rules.validate_record), que en este prototipo se simula.

import { cantonsOf, isRegularProvince, provinces } from "./catalog.ts";
import { unanswered, type EmployerAnswer } from "./employer.ts";
import {
  AB, CONSENT_VERSION, INSTRUMENT_VERSION, ITEM_BY_ID, ITEM_ORDER, MULTI_PROVINCE, NA, NS, OM, PNR,
  RC1_ORDER, S1_INSTRUMENT_VERSION, S1_V03_INSTRUMENT_VERSION, SE, V06A_PROVENANCE, SPECIAL_OR_UNDETERMINED, STATE_LABELS, V13_EXCLUSIVE, type Item,
  type ItemId, type Option,
} from "./instrument.ts";

export type Answer = string | readonly string[];
/** Ítem de la organización empleadora: solo en S1, después del último ítem de S0 (diseño §6.1). */
export const EMPLOYER = "Q16";
export type Step = "consent" | "f1" | "f2" | "guide" | ItemId | typeof EMPLOYER | "review" | "confirm";
export type Variant = "S0" | "S1";
export type Ending = "declined" | "filtered" | "exited";

export interface FlowState {
  readonly step: Step;
  /** Paso al que vuelve «Volver» desde la confirmación. */
  readonly returnTo: Step | null;
  readonly consent: boolean;
  readonly f1: string | null;
  readonly f2: string | null;
  readonly answers: Readonly<Partial<Record<ItemId, Answer>>>;
  readonly presented: readonly ItemId[];
  readonly ending: Ending | null;
  readonly variant: Variant;
  /** Solo los cuatro códigos que se enviarán y la ruta; nunca la organización elegida. */
  readonly employer: EmployerAnswer | null;
  readonly employerPresented: boolean;
  /** 030: S1 v0.3 (RC1): ocupación, V06a derivada de V05 y pantalla común de beneficios. */
  readonly rc1: boolean;
}

export type SubmissionRecord = Readonly<Record<string, Answer>>;

export const initialState: FlowState = {
  step: "consent",
  returnTo: null,
  consent: false,
  f1: null,
  f2: null,
  answers: {},
  presented: [],
  ending: null,
  variant: "S0",
  employer: null,
  employerPresented: false,
  rc1: false,
};

export class FlowError extends Error {}

/** La variante la fija la apertura de la campaña, antes de cualquier respuesta. */
export function withVariant(state: FlowState, variant: Variant, rc1 = false): FlowState {
  if (state.step !== "consent" || state.consent || state.ending) throw new FlowError("la variante se fija al abrir");
  return { ...state, variant, rc1: variant === "S1" && rc1 };
}

const isItem = (step: Step): step is ItemId => (RC1_ORDER as readonly string[]).includes(step);

/** Ítems de la versión servida, en orden. */
export function orderOf(state: FlowState): readonly ItemId[] {
  return state.rc1 ? RC1_ORDER : ITEM_ORDER;
}

/**
 * 030: pantallas que reúnen varios ítems, cada uno con su variable, sus códigos y su período. Es
 * solo presentación: cada ítem se responde por separado y ninguno condiciona a otro.
 */
export const RC1_SCREENS: Readonly<Partial<Record<ItemId, readonly ItemId[]>>> = {
  "Q15.01": ["Q15.01", "Q15.02", "Q15.03", "Q15.04"],
};

/** Ítems de la pantalla que encabeza `id` (él mismo si no reúne otros). */
export function screenItems(state: FlowState, id: ItemId): readonly ItemId[] {
  return (state.rc1 && RC1_SCREENS[id]) || [id];
}

/** Pantalla en la que se responde `id`. */
export function screenOf(state: FlowState, id: ItemId): ItemId {
  if (!state.rc1) return id;
  for (const [head, members] of Object.entries(RC1_SCREENS)) if (members?.includes(id)) return head as ItemId;
  return id;
}

/** 030: V06a se deriva de V05 = Sí en S1 v0.3 (no se pregunta). */
export function v06aDerived(state: FlowState): boolean {
  return state.rc1 && state.answers.Q10 === "yes";
}

function sameAnswer(a: Answer | undefined, b: Answer | undefined): boolean {
  if (Array.isArray(a) && Array.isArray(b)) return a.length === b.length && a.every((v, i) => v === b[i]);
  return a === b;
}

/** Condición de presentación (diccionario §4.1) sobre valores por variable. */
export function presentationCondition(variable: string, values: Readonly<Record<string, Answer>>): boolean {
  if (variable === "V02") return values.V17 !== PNR;
  if (variable === "V16") return values.V17 === "fixed_site" && isRegularProvince(values.V02);
  if (variable === "V06b" || variable === "V06c") return values.V06a === "yes";
  return true;
}

/** Habilitación con las respuestas actuales; un ítem anterior no presentado cuenta como AB. */
export function isEnabled(state: FlowState, id: ItemId): boolean {
  const values: Record<string, Answer> = {};
  for (const prev of orderOf(state)) {
    if (prev === id) break;
    const answer = state.answers[prev];
    values[ITEM_BY_ID[prev].variable] = answer ?? (state.presented.includes(prev) ? OM : AB);
  }
  // 030 (S1 v0.3): con V05 = Sí, V06a vale «Sí» (derivada) y no se presenta.
  if (state.rc1 && values.V05 === "yes") {
    if (id === "Q11a") return false;
    values.V06a = "yes";
  }
  return presentationCondition(ITEM_BY_ID[id].variable, values);
}

export function enabledItems(state: FlowState): ItemId[] {
  return orderOf(state).filter((id) => isEnabled(state, id));
}

/** Pantallas habilitadas, en orden: lo que cuenta la barra de progreso. */
export function enabledScreens(state: FlowState): ItemId[] {
  return enabledItems(state).filter((id) => screenOf(state, id) === id);
}

function ensureActive(state: FlowState): void {
  if (state.ending) throw new FlowError("la sesión terminó");
}

function goTo(state: FlowState, step: Step): FlowState {
  if (step === EMPLOYER) {
    if (state.f2 !== "yes" || state.variant !== "S1") throw new FlowError("el ítem de organización es de S1");
    return { ...state, step, employerPresented: true };
  }
  if (isItem(step)) {
    if (state.f2 !== "yes") throw new FlowError("el bloque sustantivo requiere F2 = Sí");
    if (!isEnabled(state, step)) throw new FlowError(`${step} no está habilitado`);
    const shown = screenItems(state, step).filter((id) => isEnabled(state, id));
    const presented = [...state.presented, ...shown.filter((id) => !state.presented.includes(id))];
    return { ...state, step, presented };
  }
  return { ...state, step };
}

// ---- entrada ----

export function answerConsent(state: FlowState, choice: "accept" | "decline" | null): FlowState {
  ensureActive(state);
  if (state.step !== "consent") throw new FlowError("C1 ya se respondió");
  if (choice === null) throw new FlowError("elija una opción o salga");
  if (choice === "decline") return { ...state, ending: "declined" };
  return { ...state, consent: true, step: "f1" };
}

export function answerF1(state: FlowState, value: string | null): FlowState {
  ensureActive(state);
  if (!state.consent || state.step !== "f1") throw new FlowError("F1 requiere C1 aceptado");
  if (value === null) throw new FlowError("elija una opción para continuar");
  if (value !== "yes") return { ...state, f1: value, ending: "filtered" };
  return { ...state, f1: value, step: "f2" };
}

export function answerF2(state: FlowState, value: string | null): FlowState {
  ensureActive(state);
  if (state.f1 !== "yes" || state.step !== "f2") throw new FlowError("F2 requiere F1 = Sí");
  if (value === null) throw new FlowError("elija una opción para continuar");
  if (value !== "yes") return { ...state, f2: value, ending: "filtered" };
  return { ...state, f2: value, step: "guide" };
}

// ---- bloque sustantivo ----

function forget(state: FlowState, id: ItemId): FlowState {
  const answers = { ...state.answers };
  delete answers[id];
  return { ...state, answers, presented: state.presented.filter((p) => p !== id) };
}

function dropAnswer(state: FlowState, id: ItemId): FlowState {
  const answers = { ...state.answers };
  delete answers[id];
  return { ...state, answers };
}

/** Invalidaciones del cuestionario §6 al cambiar una respuesta anterior. */
function invalidate(state: FlowState, changed: ItemId): FlowState {
  let next = state;
  if (changed === "Q2") next = forget(next, "Q3");
  if (changed === "Q1") {
    const q1 = next.answers.Q1;
    if (q1 === PNR) next = forget(next, "Q2");
    else if (next.answers.Q2 === MULTI_PROVINCE && q1 !== "itinerant" && q1 !== "no_fixed_site") {
      next = dropAnswer(next, "Q2");
    }
    if (!isEnabled(next, "Q3")) next = forget(next, "Q3");
  }
  if (changed === "Q11a" && next.answers.Q11a !== "yes") {
    next = forget(forget(next, "Q11b"), "Q11c");
  }
  // 030 (S1 v0.3): V05 = Sí deriva V06a; otro valor la vuelve a preguntar. Las respuestas que
  // dependían del valor anterior se descartan.
  if (changed === "Q10" && next.rc1) {
    if (next.answers.Q10 === "yes") next = forget(next, "Q11a");
    for (const id of ["Q11b", "Q11c"] as const) if (!isEnabled(next, id)) next = forget(next, id);
  }
  return next;
}

/** Responde el ítem actual. ``null`` lo deja en blanco (OM al enviar). */
export function answerItem(state: FlowState, id: ItemId, value: Answer | null): FlowState {
  ensureActive(state);
  if (!isItem(state.step) || !screenItems(state, state.step).includes(id)) {
    throw new FlowError(`${id} no es el ítem presentado`);
  }
  const old = state.answers[id];
  const answers = { ...state.answers };
  if (value === null || (Array.isArray(value) && value.length === 0)) delete answers[id];
  else answers[id] = Array.isArray(value) ? [...value] : value;
  const next = { ...state, answers };
  return sameAnswer(old, answers[id]) ? next : invalidate(next, id);
}

export function start(state: FlowState): FlowState {
  ensureActive(state);
  if (state.step !== "guide") throw new FlowError("solo desde la guía");
  return goTo(state, orderOf(state)[0]);
}

/** Siguiente ítem habilitado en orden; tras el último, la revisión. */
export function advance(state: FlowState): FlowState {
  ensureActive(state);
  if (state.step === "guide") return start(state);
  if (state.step === EMPLOYER) return goTo(state, "review");
  if (!isItem(state.step)) throw new FlowError("no hay un ítem activo");
  const order = orderOf(state);
  const current = order.indexOf(state.step);
  const next = enabledScreens(state).find((id) => order.indexOf(id) > current);
  return next ? goTo(state, next) : goTo(state, state.variant === "S1" ? EMPLOYER : "review");
}

/** Ítem habilitado anterior; desde el primero, la guía. No vuelve a los filtros. */
export function back(state: FlowState): FlowState {
  ensureActive(state);
  if (state.step === "confirm") return goTo({ ...state, returnTo: null }, state.returnTo ?? "review");
  if (state.step === "review" && state.variant === "S1") return goTo(state, EMPLOYER);
  if (state.step === "review" || state.step === EMPLOYER) {
    const screens = enabledScreens(state);
    return goTo(state, screens[screens.length - 1]);
  }
  if (!isItem(state.step)) throw new FlowError("no se puede volver desde aquí");
  const order = orderOf(state);
  const current = order.indexOf(state.step);
  const prev = [...enabledScreens(state)].reverse().find((id) => order.indexOf(id) < current);
  return prev ? goTo(state, prev) : goTo(state, "guide");
}

/** Revisar un ítem desde el resumen: lo presenta de nuevo. */
export function revisit(state: FlowState, id: ItemId | typeof EMPLOYER): FlowState {
  ensureActive(state);
  if (state.step !== "review") throw new FlowError("solo desde la revisión");
  return goTo(state, id === EMPLOYER ? id : screenOf(state, id));
}

/** «Terminar y enviar lo respondido» o «Enviar respuestas» desde la revisión. */
export function requestSubmit(state: FlowState): FlowState {
  ensureActive(state);
  if (state.step !== "guide" && state.step !== "review" && state.step !== EMPLOYER && !isItem(state.step)) {
    throw new FlowError("el envío solo se solicita tras los filtros");
  }
  return { ...state, returnTo: state.step, step: "confirm" };
}

/** Respuesta del ítem de organización; `null` lo deja en blanco (OM al enviar). */
export function answerEmployer(state: FlowState, answer: EmployerAnswer | null): FlowState {
  ensureActive(state);
  if (state.step !== EMPLOYER) throw new FlowError("el ítem de organización no está presentado");
  return { ...state, employer: answer };
}

export function exit(state: FlowState): FlowState {
  ensureActive(state);
  return { ...state, ending: "exited" };
}

// ---- opciones visibles ----

/** Opciones visibles de un ítem en el orden del cuestionario (territorio resuelto por catálogo). */
export function visibleOptions(item: Item, state: FlowState): Option[] {
  const options: Option[] = [];
  if (item.id === "Q2") {
    for (const p of provinces()) options.push({ code: p.code, label: p.name });
    const q1 = state.answers.Q1;
    if (q1 === "itinerant" || q1 === "no_fixed_site") {
      options.push({ code: MULTI_PROVINCE, label: item.labels[MULTI_PROVINCE] });
    }
    options.push({ code: SPECIAL_OR_UNDETERMINED, label: item.labels[SPECIAL_OR_UNDETERMINED] });
  } else if (item.id === "Q3") {
    const province = state.answers.Q2;
    if (typeof province === "string") {
      for (const c of cantonsOf(province)) options.push({ code: c.code, label: c.name });
    }
  } else {
    for (const code of item.codes) options.push({ code, label: item.labels[code] });
  }
  if (item.states.includes(NA) && item.naLabel) options.push({ code: NA, label: item.naLabel });
  for (const s of [NS, PNR]) if (item.states.includes(s)) options.push({ code: s, label: STATE_LABELS[s] });
  return options;
}

/**
 * Selección múltiple de Q14: «Ningún descuento», «No sé» y «Prefiero no responder» son
 * excluyentes; marcar una de ellas sustituye lo anterior y marcar un descuento las quita.
 * Es un comportamiento de entrada, no una validación de RL-04 (d).
 */
export function toggleMulti(item: Item, current: Answer | undefined, code: string, checked: boolean): Answer | null {
  const exclusive = code === V13_EXCLUSIVE || code === NS || code === PNR;
  if (exclusive) return checked ? (code === V13_EXCLUSIVE ? [code] : code) : null;
  const previous = Array.isArray(current) && !current.includes(V13_EXCLUSIVE) ? current : [];
  const chosen = new Set<string>(previous);
  if (checked) chosen.add(code);
  else chosen.delete(code);
  const ordered = item.codes.filter((c) => chosen.has(c));
  return ordered.length ? ordered : null;
}

/**
 * Fila sintética que se solicita guardar al confirmar (PP-11). Clasifica con la rama vigente:
 * SE si el filtro excluye, OM si se presentó en blanco y AB si no se alcanzó. K01 lo asigna el
 * servicio; K02 es la clave del envío y se conserva en cada reintento (RL-07).
 */
/** Clave reservada del sobre (no es una variable): `envelope` la saca de las respuestas. */
export const ORGANISATION_FIELD = "ORG";

export function buildRecord(
  state: FlowState,
  k02: string,
  options: { readonly version?: string; readonly organisation?: boolean } = {},
): SubmissionRecord {
  if (state.step !== "confirm" || state.ending) throw new FlowError("falta la confirmación explícita");
  const record: Record<string, Answer> = {
    K02: k02,
    // 029: la versión realmente servida (S1 v0.1 o v0.2); por omisión, la de la variante.
    M01a: options.version
      ?? (state.rc1 ? S1_V03_INSTRUMENT_VERSION : state.variant === "S1" ? S1_INSTRUMENT_VERSION : INSTRUMENT_VERSION),
    M01b: CONSENT_VERSION,
  };
  for (const id of orderOf(state)) {
    const { variable } = ITEM_BY_ID[id];
    const answer = state.answers[id];
    if (id === "Q11a" && state.rc1) {
      // 030 (S1 v0.3): «Sí» derivado de V05 = Sí, con su procedencia; si no, declarada.
      const derived = v06aDerived(state);
      record[V06A_PROVENANCE] = derived ? "derived" : "declared";
      if (derived) {
        record[variable] = "yes";
        continue;
      }
    }
    if (!presentationCondition(variable, record)) record[variable] = SE;
    else if (answer !== undefined) record[variable] = answer;
    else if (state.presented.includes(id)) record[variable] = OM;
    else record[variable] = AB;
  }
  if (state.variant === "S1") {
    // Solo V18, P18, V20 y PAR: ni la ruta, ni la consulta, ni la organización (AC28-14).
    const { V18, P18, V20, PAR } = state.employer ?? unanswered(state.employerPresented ? OM : AB);
    Object.assign(record, { V18, P18, V20, PAR });
    // ADR-0031: solo con S1 v0.2 y un listado H11, y solo la selección confirmada lleva el
    // identificador, que la API convierte en la referencia interna y nunca guarda.
    const organisation = state.employer?.route === "selected" ? state.employer.organisation : undefined;
    if (options.organisation && organisation) record[ORGANISATION_FIELD] = organisation;
  }
  return record;
}
