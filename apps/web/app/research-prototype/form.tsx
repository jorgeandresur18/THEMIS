"use client";

import { Fragment, useEffect, useMemo, useRef, useState, type FormEvent, type ReactNode } from "react";
import { activateUnits, unitName, type Unit } from "./catalog";
import { PixelIcon, PixelText } from "../pixel";
import { announcement } from "./announcement";
import { Choice } from "./choice";
import { Combobox } from "./combobox";
import { OMISSION_TEXT, describeAnswer, isH11, type Pin } from "./employer";
import { EmployerSelector, prefetchSnapshot } from "./employer-selector";
import {
  EMPLOYER, advance, answerConsent, answerEmployer, answerF1, answerF2, answerItem, back, buildRecord,
  enabledItems, exit, initialState, requestSubmit, revisit, toggleMulti,
  v06aDerived, withVariant,
  type Answer, type FlowState, type SubmissionRecord,
} from "./flow";
import { loadOccupations, loadPixelMap } from "./custody";
import { occupationGroupName } from "./occupation";
import { OccupationSearch } from "./occupation-search";
import type { PixelMap } from "./pixel-map";
import { PixelMapPicker } from "./pixel-map-picker";
import {
  BENEFIT_STEP, BENEFITS_NOTE, BENEFITS_TITLE, CANTON_MAP_HINT, CHANGE_PROVINCE, DERIVED_V06A_NOTES, DERIVED_V06A_REVIEW, MAP_HINT, REFERENCE_INSTRUMENTS,
  EMPLOYER_PROMPTS, TENSE_NOTE, TENSE_OPTIONS, TENSE_PROMPT, inTense, type Tense,
  S1_V02_INSTRUMENT_VERSION, S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION, RC1_INSTRUMENTS, EMPLOYER_NOTE,
  REAL_CHECK_INSTRUMENT_VERSION, R1_INSTRUMENT_VERSION, REAL_TWINS, baseVersion, consentFor,
  C1_OPTIONS, C1_PROMPT, CONSENT_SECTIONS, CONSENT_SUMMARY, CONSENT_TITLE, EMPLOYER_HELP, EMPLOYER_HELP_REFERENCE, EMPLOYER_MORE_HELP_REFERENCE,
  H11_ATTRIBUTION, LIST_SOURCE, LIST_SOURCE_MARKER,
  F1_OPTIONS, F1_PROMPT, F2_HELP,
  F2_OPTIONS, F2_PROMPT, GUIDE_HELP, GUIDE_STEPS, GUIDE_TITLE, INSTRUMENT_VERSION, INTRO, ITEM_BY_ID,
  MESSAGES, NA, PERIOD_REMINDERS, PLACEHOLDERS, REMOTE_NOTE, S1_INSTRUMENT_VERSION, STATE_LABELS, type ConsentPart,
  type Item, type ItemId, type Option,
} from "./instrument";
import { createMockService, newSubmissionKey, type Scenario } from "./mock-service";
import { PILOT_ESSENTIALS, PILOT_MESSAGES, PILOT_SECTIONS, PILOT_TITLE } from "./pilot-sheet";
import { LOPDP_NOTICE } from "./lopdp-notice";
import {
  claimKey, clearPending, loadPending, openingPhase, releaseOnEnding, revalidate, tabStore, untilExpiry,
} from "./pending-submission";
import { createSubmissionGate } from "./submission-gate";
import {
  createResearchService, type FormEvent as CountedEvent, type LiveOutcome, type ResearchService,
  type StatusOutcome,
} from "./research-service";
import { STAGES, blockOf, blocksFor, markPending, splitOptions, stageOf } from "./presentation";
import styles from "./prototype.module.css";
import type { OpeningOutcome } from "./campaign-notice";

type Phase =
  | "opening" | "unavailable" | "answering" | "sending" | "admitted" | "rejected" | "uncertain"
  // ADR-0027 D27-04 (propuesto): envío anterior sin confirmar en esta pestaña.
  | "pending" | "checking" | "not_stored" | "check_uncertain"
  // F29-A02 (024-F.30): la K02 caducó mientras se esperaba su resultado.
  | "expired";
// Fases en las que la página espera el resultado de una K02 ya enviada (F29-A02).
const AWAITING: ReadonlySet<Phase> = new Set(["pending", "check_uncertain", "not_stored", "uncertain"]);

const SCENARIOS: readonly { code: Scenario; label: string }[] = [
  { code: "admitted", label: "Envío admitido" },
  { code: "rejected", label: "Rechazo comprobado" },
  { code: "uncertain", label: "Resultado incierto (el envío sí quedó admitido en el simulador)" },
];

// SC-03 (024-F.28): versiones cuya clave pendiente se puede comprobar al abrir la página.
// 041 (ADR-0033): también el gemelo de verificación del perfil real (mismo recorrido que S1 v0.4).
// 053: y la versión congelada de R1.
const KNOWN_VERSIONS = [INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION, S1_V02_INSTRUMENT_VERSION, S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION, REAL_CHECK_INSTRUMENT_VERSION, R1_INSTRUMENT_VERSION] as const;

/** `rc1`: la campaña sirve S1 v0.3 (030). */
function start(selector: Pin | null, rc1 = false, v04 = false): FlowState {
  return selector ? withVariant(initialState, "S1", rc1, v04) : initialState;
}

function describe(item: Item, answer: Answer | undefined): string {
  if (answer === undefined) return "En blanco";
  const label = (code: string) =>
    item.labels[code] ?? STATE_LABELS[code] ?? (code === NA ? item.naLabel : undefined) ?? unitName(code)
    ?? occupationGroupName(code) ?? code;
  return typeof answer === "string" ? label(answer) : answer.map(label).join("; ");
}

function isChecked(current: Answer | undefined, code: string): boolean {
  return Array.isArray(current) ? current.includes(code) : current === code;
}

/** Texto con marcadores pendientes resaltados y, si se indican, frases iniciales destacadas. */
function Rich({ text, leadIns = [] }: { text: string; leadIns?: readonly string[] }) {
  const pattern = leadIns.length
    ? new RegExp(`(${leadIns.map((l) => l.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`)
    : null;
  const chunks = pattern ? text.split(pattern).filter(Boolean) : [text];
  return (
    <>
      {chunks.map((chunk, i) => leadIns.includes(chunk)
        ? <strong key={i} className={styles.leadIn}>{chunk}</strong>
        : markPending(chunk).map((part, j) => part.pending
          ? <mark key={`${i}-${j}`} className={styles.pending}>{part.text}</mark>
          : <span key={`${i}-${j}`}>{part.text}</span>))}
    </>
  );
}

/** Ayuda plegable («Más ayuda», P-v0.1 §1): un párrafo por línea; accesible con el teclado. */
function MoreHelp({ text, summary = "Más ayuda" }: { text: string; summary?: string }) {
  return (
    <details className={styles.more}>
      <summary>{summary}</summary>
      {text.split("\n").map((p, i) => <p key={i}>{p}</p>)}
    </details>
  );
}

/** Parte de la hoja de información, con su frase inicial destacada y los marcadores resaltados. */
function Part({ part, source, reference, rc1 }: { part: ConsentPart; source?: string; reference: boolean; rc1: boolean }) {
  // ADR-0030 (028): la fuente del listado sustituye su marcador cuando la campaña fija uno.
  // ADR-0031 (029): con la referencia interna, el texto que la explica sustituye al anterior.
  // 030: con S1 v0.3, el texto que nombra la ocupación y los beneficios.
  const base = rc1 && part.withRc1 ? part.withRc1 : reference && part.withReference ? part.withReference : part.text;
  const text = source ? base.replace(LIST_SOURCE_MARKER, source) : base;
  return <>{part.title && <strong className={styles.leadIn}>{part.title} </strong>}<Rich text={text} /></>;
}

/** Barra segmentada: un bloque por pregunta habilitada (o por etapa antes de las preguntas). */
function Progress({ stage, question }: {
  stage: number;
  question?: { position: number; total: number; topic: string };
}) {
  const total = question?.total ?? STAGES.length;
  const value = question?.position ?? stage + 1;
  const label = question
    ? `Pregunta ${question.position} de ${question.total}. El total depende de sus respuestas.`
    : `Etapa ${stage + 1} de ${STAGES.length}: ${STAGES[stage]}`;
  const pad = (n: number) => String(n).padStart(String(total).length, "0");
  return (
    <div className={styles.progress}>
      <div className={styles.progressMeta}>
        <span>{question?.topic ?? STAGES[stage]}</span>
        <span aria-hidden="true" className={styles.counter}><PixelText text={`${pad(value)}/${pad(total)}`} /></span>
      </div>
      <div role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={total} aria-valuenow={value}
        className={styles.segments} style={{ gridTemplateColumns: `repeat(${total}, minmax(0, 1fr))` }}>
        {Array.from({ length: total }, (_, i) => (
          <span key={i} data-state={i + 1 < value ? "done" : i + 1 === value ? "current" : undefined} />
        ))}
      </div>
    </div>
  );
}

/**
 * `live`: canal A real (HER-06) contra el proxy same-origin; sin controles de demostración.
 * Sin `live`: demostración aislada con el servicio simulado (024-D.8).
 */
/**
 * `territorial` (029, ADR-0031): unidades del catálogo DPA 2026 que la página leyó de la carpeta de
 * custodia y comprobó por su huella; sin ellas, una campaña de S1 v0.2 no se presenta.
 */
/**
 * `pilot` (050): public test pilot. A synthetic campaign is presented with the pilot texts
 * (pilot-sheet.ts) instead of the R1 draft sheet P-v0.8; a real-profile twin keeps P-v0.8.
 */
export function PrototypeForm({ live = false, demoSelector, territorial, pilot = false, h11Published = false, onOpening }: {
  live?: boolean;
  /** 053: resultado de la apertura (estado real de la campaña), para el aviso de la página. */
  onOpening?: (outcome: OpeningOutcome) => void;
  /** 050: acta de publicación del catálogo H11 presente en el servidor (ver loadSnapshot). */
  h11Published?: boolean;
  demoSelector?: Pin;
  territorial?: readonly Unit[];
  pilot?: boolean;
}) {
  const service = useMemo(() => createMockService(), []);
  const research = useMemo(() => (live ? createResearchService() : null), [live]);
  // Solo el canal real guarda la clave pendiente (ADR-0027 D27-04); la demostración no.
  const store = useMemo(() => (live ? tabStore() : null), [live]);
  const [pendingKey, setPendingKey] = useState<string | null>(null);
  // 024-F.24 RV-03: una clave pendiente se comprueba aunque la campaña no admita respuestas.
  const [canAnswer, setCanAnswer] = useState(!live);
  const checking = useRef(false);
  // S1 (HER-10b): la variante y la instantánea las fija la apertura de la campaña o, en la
  // demostración, la página.
  const [pin, setPin] = useState<Pin | null>(demoSelector ?? null);
  const [flow, setFlow] = useState<FlowState>(() => start(demoSelector ?? null));
  // SC-03 (024-F.28): la clave pendiente guarda la versión realmente servida (S0 o S1).
  const sentVersion = useRef(demoSelector ? S1_INSTRUMENT_VERSION : INSTRUMENT_VERSION);
  // ADR-0031: S1 v0.2 con un listado H11 guarda la referencia interna de la organización.
  const [reference, setReference] = useState(false);
  // 030: S1 v0.3 (RC1) y su mapa de píxeles, si la custodia lo entrega.
  const [rc1, setRc1] = useState(false);
  // 035: S1 v0.4 (Q5 con servicios prestados sin factura acordada).
  const [v04, setV04] = useState(false);
  // 050: la campaña sirve un gemelo del perfil real (THM-*): conserva la hoja P-v0.8.
  const [realTwin, setRealTwin] = useState(false);
  const [map, setMap] = useState<PixelMap | null>(null);
  // 031: tiempo verbal elegido en la guía. Solo cambia la redacción; no se envía ni se guarda.
  const [chosenTense, setTense] = useState<Tense | null>(null);
  const tense: Tense = chosenTense ?? "neutral";
  const told = (id: ItemId) => inTense(ITEM_BY_ID[id], tense);
  const [phase, setPhase] = useState<Phase>(live ? "opening" : "answering");
  const opened = useRef(false);
  const [scenario, setScenario] = useState<Scenario>("admitted");
  const [payload, setPayload] = useState<SubmissionRecord | null>(null);
  // 024-F.24 RV-02: la K02 de un nuevo intento es la pendiente vigente de esta pestaña, si la hay.
  const [gate] = useState(() => createSubmissionGate<SubmissionRecord>(
    () => claimKey(store, sentVersion.current, newSubmissionKey),
  ));
  const [admittedRecord, setAdmittedRecord] = useState<SubmissionRecord | null>(null);
  const [duplicate, setDuplicate] = useState(false);
  const [withdrawalCode, setWithdrawalCode] = useState<string | null>(null);
  const [askExit, setAskExit] = useState(false);
  const [choice, setChoice] = useState<string | null>(null);
  const [error, setError] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const consentRef = useRef<HTMLDivElement>(null);
  const s1 = flow.variant === "S1";
  const listSource = pin ? (isH11(pin) ? LIST_SOURCE.h11 : LIST_SOURCE.synthetic) : undefined;
  const shownPart = (p: ConsentPart) => (s1 || !p.s1) && (reference || !p.reference) && (flow.rc1 || !p.rc1);
  const pilotSheet = pilot && !realTwin;
  const M = pilotSheet ? PILOT_MESSAGES : MESSAGES;

  // 050: la descarga de la lista de organizaciones empieza en los beneficios, unas pantallas antes
  // de la pregunta de la organización (Q16), y no al superar los requisitos (026): quien deja el
  // cuestionario antes no gasta unos 29 MB. Sigue siendo igual para todas las personas que llegan a
  // ese punto, busquen o no (AC28-19), y queda en la misma caché que usa el ítem.
  const nearEmployer = flow.step === EMPLOYER || flow.step.startsWith("Q15.");
  useEffect(() => {
    if (pin && nearEmployer) prefetchSnapshot(pin, h11Published);
  }, [pin, nearEmployer, h11Published]);

  useEffect(() => {
    // 030: el mapa y la lista de ocupaciones también se piden en la guía, a todas por igual.
    if (flow.rc1 && flow.step === "guide") {
      void loadPixelMap().then(setMap);
      void loadOccupations();
    }
  }, [pin, flow.step, flow.rc1]);

  const view = `${flow.step}|${flow.ending ?? ""}|${phase}|${askExit}`;
  const previousView = useRef(view);
  useEffect(() => {
    if (previousView.current !== view) {
      previousView.current = view;
      heading.current?.focus();
    }
  }, [view]);

  // CNT-01: una apertura por carga de página. La base solo la cuenta si la campaña está abierta.
  useEffect(() => {
    if (!research || opened.current) return;
    opened.current = true;
    void research.open().then(({ status, selector, instrument }) => {
      let open = status === "open";
      // 041: un gemelo real sigue el recorrido de la versión sintética que reproduce; se envían
      // la versión y el consentimiento servidos.
      const base = instrument === undefined ? undefined : baseVersion(instrument);
      // 029: S1 v0.2 usa el catálogo DPA 2026; sin él, la campaña no se presenta (falla cerrada).
      // 030: S1 v0.3 también.
      const withReference = base !== undefined && REFERENCE_INSTRUMENTS.includes(base);
      if (open && withReference) {
        if (territorial?.length) activateUnits(territorial);
        else open = false;
      }
      if (open && selector) {
        const isRc1 = base !== undefined && RC1_INSTRUMENTS.includes(base);
        const isV04 = base === S1_V04_INSTRUMENT_VERSION;
        setPin(selector);
        setRc1(isRc1);
        setV04(isV04);
        setFlow(start(selector, isRc1, isV04));
        sentVersion.current = instrument ?? S1_INSTRUMENT_VERSION;
        setRealTwin(instrument !== undefined && instrument in REAL_TWINS);
        setReference(withReference && isH11(selector));
      }
      // Un envío anterior sin confirmar en esta pestaña se comprueba antes de responder de nuevo,
      // también con la campaña pausada o cerrada (RV-03); solo se responde si está abierta. Con
      // la campaña no abierta la apertura no dice la variante: se acepta la clave de cualquier
      // versión conocida, porque la consulta de estado no depende de ella (SC-03).
      const pending = loadPending(store, KNOWN_VERSIONS);
      // 053: el aviso de la página sigue el estado que devolvió la base, no la configuración.
      onOpening?.({ open, real: open && instrument !== undefined && instrument in REAL_TWINS });
      setCanAnswer(open);
      setPendingKey(pending?.k02 ?? null);
      setPhase(openingPhase(open, pending !== null));
    });
  }, [research, store, territorial, onOpening]);

  // F29-A02 (024-F.30): la K02 en memoria se revalida al volver a la pestaña y al caducar; los
  // temporizadores se suspenden en segundo plano, por eso se revalida también antes de cada uso.
  useEffect(() => {
    if (!store || !keyIsLive()) return;
    const delay = untilExpiry(store, KNOWN_VERSIONS);
    const timer = delay === null ? undefined : window.setTimeout(keyIsLive, delay + 50);
    const onReturn = () => { if (document.visibilityState === "visible") keyIsLive(); };
    document.addEventListener("visibilitychange", onReturn);
    window.addEventListener("focus", onReturn);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener("visibilitychange", onReturn);
      window.removeEventListener("focus", onReturn);
    };
  });

  /** F29-A02: si la K02 en uso sigue vigente; si caducó, se olvida (y su envío, si se esperaba). */
  function keyIsLive(): boolean {
    if (phase === "sending" || phase === "checking") return true;
    const fixed = gate.current();
    const key = pendingKey ?? (fixed ? String(fixed.K02) : null);
    const verdict = revalidate(store, key, KNOWN_VERSIONS, AWAITING.has(phase));
    if (verdict === "keep") return true;
    if (verdict === "expired") {
      reset();
      setPhase("expired");
    } else {
      setPendingKey(null);
    }
    return false;
  }

  function count(event: CountedEvent) {
    if (research) void research.record(event);
  }

  function apply(next: FlowState) {
    // F29-A02: una terminación voluntaria borra la K02 pendiente (T-F29-04).
    if (releaseOnEnding(store, next.ending)) setPendingKey(null);
    setFlow(next);
    setChoice(null);
    setError("");
  }

  function reset() {
    setFlow(start(pin, rc1, v04));
    setTense(null);
    setPhase("answering");
    clearPending(store);
    setPendingKey(null);
    gate.reset();
    setPayload(null);
    setAdmittedRecord(null);
    setDuplicate(false);
    setWithdrawalCode(null);
    setAskExit(false);
    setChoice(null);
    setError("");
  }

  async function deliver(live: ResearchService, record: SubmissionRecord) {
    // O-R3-1 (024-F.1 E0.4): la reserva se libera siempre, también si el servicio fallara de
    // forma inesperada; ese caso es un resultado incierto y se reintenta con la misma K02.
    let outcome: LiveOutcome = { status: "uncertain" };
    try {
      outcome = await live.submit(record);
    } catch {
      // Resultado incierto.
    } finally {
      gate.end();
    }
    // Resultado definitivo: la clave pendiente ya no hace falta. Incierto: se conserva.
    if (outcome.status !== "uncertain") clearPending(store);
    if (outcome.status === "admitted") {
      setDuplicate(outcome.duplicate);
      setWithdrawalCode(outcome.code);
    }
    setPhase(outcome.status);
  }

  async function checkPrevious(live: ResearchService, key: string) {
    // Una sola comprobación en vuelo; la reserva se libera siempre (O-R3-1).
    if (checking.current) return;
    // F29-A02: la K02 se revalida justo antes de consultarla (T-F29-03).
    if (!keyIsLive()) return;
    checking.current = true;
    setPhase("checking");
    let outcome: StatusOutcome = { status: "uncertain" };
    try {
      outcome = await live.status(key);
    } catch {
      // Resultado incierto.
    } finally {
      checking.current = false;
    }
    if (outcome.status === "uncertain") {
      setPhase("check_uncertain");
      return;
    }
    if (outcome.status === "stored") {
      clearPending(store);
      setPendingKey(null);
      setDuplicate(true);
      setWithdrawalCode(outcome.code);
      setPhase("admitted");
    } else {
      // RV-02: `not_stored` no prueba que un envío en curso no vaya a guardarse. La clave se
      // conserva y el nuevo intento la reutiliza (claimKey) mientras siga vigente.
      setPhase("not_stored");
    }
  }

  function startOver() {
    // RV-02: responder de nuevo conserva la K02 pendiente; no se crea una segunda respuesta.
    if (canAnswer) setPhase("answering");
  }

  function send(record: SubmissionRecord) {
    // Un único envío en vuelo (V-06): una segunda activación síncrona se ignora.
    if (!gate.begin()) return;
    setPhase("sending");
    if (research) {
      void deliver(research, record);
      return;
    }
    // Retardo breve solo para que el estado «Enviando» sea perceptible en la demostración.
    window.setTimeout(() => {
      const outcome = (() => {
        try {
          return service.submit(record, scenario);
        } finally {
          gate.end();
        }
      })();
      if (outcome.status === "admitted") {
        setAdmittedRecord(outcome.record);
        setDuplicate(outcome.duplicate);
      }
      setPhase(outcome.status);
    }, 400);
  }

  function confirmSubmit() {
    // La clave del envío se fija al confirmar, de forma síncrona, y se conserva en los reintentos
    // (RL-07); el estado de React no sirve para esto porque se actualiza después del evento.
    // ADR-0027 D27-04: claimKey guarda solo la K02, la versión y la caducidad, nunca respuestas.
    const record = gate.fix((key) => buildRecord(flow, key, { version: sentVersion.current, consent: consentFor(sentVersion.current), organisation: reference }));
    setPayload(record);
    send(record);
  }

  function filterSubmit(event: FormEvent<HTMLFormElement>, step: "consent" | "f1" | "f2") {
    event.preventDefault();
    if (choice === null) {
      setError("Elija una opción para continuar o use «Salir sin enviar».");
      return;
    }
    let next: FlowState;
    if (step === "consent") {
      next = answerConsent(flow, choice as "accept" | "decline");
      count(next.ending === "declined" ? "consent_declined" : "consent_accepted");
    } else if (step === "f1") {
      next = answerF1(flow, choice);
      if (next.ending === "filtered") count("ended_by_f1");
    } else {
      next = answerF2(flow, choice);
      if (next.ending === "filtered") count("ended_by_f2");
    }
    apply(next);
  }

  const demoPanel = live ? null : (
    <details className={styles.demo}>
      <summary>Controles de la demostración</summary>
      <p className={styles.demoNote}>No forman parte del instrumento ni se mostrarían a participantes.</p>
      <fieldset disabled={phase === "sending"} className={styles.demoGroup}>
        <legend>Resultado que devolverá el servicio simulado</legend>
        {SCENARIOS.map((s) => (
          <label key={s.code} className={styles.demoOption}>
            <input type="radio" name="scenario" value={s.code} checked={scenario === s.code}
              onChange={() => setScenario(s.code)} />
            {s.label}
          </label>
        ))}
      </fieldset>
      <p className={styles.demoNote}>
        Envíos admitidos en la memoria de esta página: <strong>{service.count()}</strong>. Se pierden al recargar.
      </p>
      <button type="button" onClick={reset} className={styles.btnSecondary}>Reiniciar la demostración</button>
      {payload && (
        <details className={styles.technical}>
          <summary>Vista técnica: fila sintética solicitada</summary>
          <pre className={styles.code}>{JSON.stringify(admittedRecord ?? payload, null, 2)}</pre>
          <p>K01 la asigna el servicio al admitir. La fila solo contiene códigos y estados; la
            validación real (RL-01, RL-03, RL-04) corresponde al backend.</p>
        </details>
      )}
    </details>
  );

  function frame(title: string, body: ReactNode, question?: { position: number; total: number; topic: string }, pixel = false) {
    return (
      <div className={styles.layout}>
        {/* Región viva persistente (R-H6-4): primer hijo de la misma raíz en todas las vistas,
            de modo que React conserva el nodo y solo cambia su texto. */}
        <p className={styles.sr} role="status" aria-live="polite" aria-atomic="true">
          {announcement(phase, { code: withdrawalCode !== null, duplicate })}
        </p>
        {!flow.ending && phase === "answering" && !askExit && (
          <Progress stage={stageOf(flow.step)} question={question} />
        )}
        <section aria-labelledby="step-title">
          <h2 id="step-title" ref={heading} tabIndex={-1}
            className={question ? styles.questionCount : pixel ? styles.pixelTitle : styles.stepTitle}>
            {pixel ? <PixelText text={title} /> : title}
          </h2>
          {body}
        </section>
        {demoPanel}
      </div>
    );
  }

  // ---- apertura del canal A ----
  if (phase === "opening") {
    return frame("Cargando…", <p className={styles.lead}>
      <span className={styles.loader} aria-hidden="true"><span /><span /><span /></span>Preparando el cuestionario.
    </p>, undefined, true);
  }
  if (phase === "unavailable") {
    return frame("No disponible", <p className={styles.lead}>
      El cuestionario no está disponible en este momento. No se guardó ninguna respuesta.
    </p>, undefined, true);
  }

  // ---- envío anterior sin confirmar (ADR-0027 D27-04, propuesto) ----
  if (phase === "pending" || phase === "check_uncertain") {
    const key = pendingKey;
    return frame("Envío anterior sin confirmar", <>
      <p className={styles.lead}>{phase === "pending" ? M.pendingCheck : M.pendingUncertain}</p>
      {!canAnswer && <p>{M.pendingClosed}</p>}
      <p><Rich text={M.pendingSharedDevice} /></p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} disabled={!research || !key}
          onClick={() => { if (research && key) void checkPrevious(research, key); }}>
          Comprobar mi envío anterior
        </button>
        {canAnswer && <button type="button" className={styles.btnSecondary} onClick={startOver}>Empezar de nuevo</button>}
      </div>
    </>, undefined, true);
  }
  if (phase === "checking") {
    return frame("Comprobando…", <p className={styles.lead}>
      <span className={styles.loader} aria-hidden="true"><span /><span /><span /></span>Comprobando su envío anterior.
    </p>, undefined, true);
  }
  if (phase === "not_stored") {
    const key = pendingKey;
    return frame("Envío anterior no encontrado", <>
      <p className={styles.lead}>{M.pendingNotStored}</p>
      {!canAnswer && <p>{M.pendingClosed}</p>}
      <div className={styles.actions}>
        <button type="button" className={canAnswer ? styles.btnSecondary : styles.btnPrimary} disabled={!research || !key}
          onClick={() => { if (research && key) void checkPrevious(research, key); }}>
          Comprobar de nuevo
        </button>
        {canAnswer && <button type="button" className={styles.btnPrimary} onClick={startOver}>
          Responder de nuevo
        </button>}
      </div>
    </>, undefined, true);
  }

  if (phase === "expired") {
    return frame("Comprobación caducada", <>
      <p className={styles.lead}>{M.pendingExpired}</p>
      {canAnswer && <div className={styles.actions}>
        <button type="button" className={styles.btnSecondary} onClick={reset}>Empezar de nuevo</button>
      </div>}
    </>, undefined, true);
  }

  // ---- terminaciones y resultados ----
  if (flow.ending === "declined") return frame("Gracias", <p className={styles.lead}>{M.declined}</p>, undefined, true);
  if (flow.ending === "filtered") return frame("Gracias", <p className={styles.lead}>{M.filtered}</p>, undefined, true);
  if (flow.ending === "exited") return frame("Salida sin envío", <p className={styles.lead}>{M.exited}</p>, undefined, true);
  if (phase === "sending") {
    return frame("Enviando…", <p className={styles.lead}>
      <span className={styles.loader} aria-hidden="true"><span /><span /><span /></span>Enviando sus respuestas.
    </p>, undefined, true);
  }
  if (phase === "admitted") {
    return frame("Envío recibido", <>
      <p className={styles.lead}><Rich text={M.admitted} /></p>
      {withdrawalCode && <div className={styles.callout}>
        <p>Su código de retiro es:</p>
        <p><code className={styles.withdrawalCode} translate="no">{withdrawalCode}</code></p>
        <p><Rich text={M.withdrawalCode} /></p>
        <p>Esta pantalla no se puede recuperar: anote el código antes de cerrarla. Puede usarlo en <a href="/research/retiro">la página de retiro</a>.</p>
      </div>}
      {duplicate && <p className={styles.callout}>{live
        ? `Su envío ya estaba guardado y no se duplicó.${withdrawalCode ? "" : ` ${M.withdrawalCodeShownBefore}`}`
        : "Demostración: el reintento usó la misma clave de envío y el servicio simulado lo reconoció como el mismo envío, sin duplicarlo."}</p>}
      {!live && !duplicate && <p className={styles.callout}>Demostración: el servicio simulado no emite códigos de retiro.</p>}
    </>, undefined, true);
  }
  if (phase === "rejected") {
    return frame("Envío no guardado", <p className={styles.lead}><Rich text={M.rejected} /></p>, undefined, true);
  }
  if (phase === "uncertain") {
    return frame("Resultado sin confirmar", <>
      <p className={styles.lead}>{M.uncertain}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => { const fixed = gate.current(); if (fixed && keyIsLive()) send(fixed); }}>
          Reintentar el mismo envío
        </button>
      </div>
    </>, undefined, true);
  }

  if (askExit) {
    return frame("Salir sin enviar", <>
      <p className={styles.lead}>{M.exitQuestion}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => { setAskExit(false); apply(exit(flow)); }}>
          Salir sin enviar
        </button>
        <button type="button" className={styles.btnSecondary} onClick={() => setAskExit(false)}>Volver</button>
      </div>
    </>, undefined, true);
  }

  const errorBox = error && <p id="step-error" role="alert" className={styles.error}>
    <PixelIcon name="alert" className={styles.errorIcon} />Error: {error}
  </p>;
  const exitButton = (
    <button type="button" className={styles.btnGhost} onClick={() => setAskExit(true)}>Salir sin enviar</button>
  );

  function radios(name: string, options: readonly Option[]) {
    return (
      <div className={styles.choices}>
        {options.map((o) => (
          <Choice key={o.code} type="radio" name={name} option={o} checked={choice === o.code}
            onChange={() => { setChoice(o.code); setError(""); }} describedBy={error ? "step-error" : undefined} />
        ))}
      </div>
    );
  }

  // ---- entrada y filtros ----
  if (flow.step === "consent" && pilotSheet) {
    // 050: presentación del piloto público (pilot-sheet.ts). Condiciones esenciales visibles antes
    // de aceptar y el detalle en secciones desplegables; sin marcadores ni identificadores internos.
    return frame(PILOT_TITLE, <form onSubmit={(e) => filterSubmit(e, "consent")} noValidate>
      <div className={styles.consent} ref={consentRef}>
        <dl className={styles.essentials}>
          {PILOT_ESSENTIALS.filter((p) => s1 || !p.title.startsWith("Organización")).map((p) => (
            <div key={p.title}><dt>{p.title}</dt><dd>{p.text}</dd></div>
          ))}
        </dl>
        <p className={styles.help}>
          Más información{" "}
          <button type="button" className={styles.btnLink} onClick={() => consentRef.current
            ?.querySelectorAll("details").forEach((d) => { d.open = true; })}>(abrir todo)</button>
        </p>
        {PILOT_SECTIONS.map((section) => (
          <details key={section.heading} className={styles.more}>
            <summary>{section.heading}</summary>
            {section.parts.map((p, i) => <p key={i}>{p}</p>)}
          </details>
        ))}
      </div>
      <fieldset className={styles.question}>
        <legend className={styles.prompt}>{C1_PROMPT}</legend>
        {radios("c1", C1_OPTIONS)}
      </fieldset>
      {errorBox}
      <div className={styles.actions}>
        <button type="submit" className={styles.btnPrimary}>Probar cuestionario</button>
        {exitButton}
      </div>
    </form>);
  }
  if (flow.step === "consent") {
    return frame(CONSENT_TITLE, <form onSubmit={(e) => filterSubmit(e, "consent")} noValidate>
      {/* Hoja por capas (026): resumen visible y detalle desplegable, que también forma parte de
          la hoja. «Abrir todos» los despliega a la vez. */}
      <div className={styles.consent} ref={consentRef}>
        <ul className={styles.consentSummary}>
          {CONSENT_SUMMARY.filter(shownPart).map((p) => <li key={p.title}><Part part={p} source={listSource} reference={reference} rc1={flow.rc1} /></li>)}
        </ul>
        <p className={styles.lead}>
          Lea los detalles antes de decidir:{" "}
          <button type="button" className={styles.btnLink} onClick={() => consentRef.current
            ?.querySelectorAll("details").forEach((d) => { d.open = true; })}>Abrir todos</button>
        </p>
        {CONSENT_SECTIONS.map((section) => (
          <details key={section.heading} className={styles.more}>
            <summary>{section.heading}</summary>
            {section.parts.filter(shownPart).map((p, i) => <p key={i}><Part part={p} source={listSource} reference={reference} rc1={flow.rc1} /></p>)}
          </details>
        ))}
        {/* 054: aviso complementario LOPDP-1 (LOPDP art. 12), parte de la información previa. */}
        <details className={styles.more}>
          <summary>{LOPDP_NOTICE.heading}</summary>
          {LOPDP_NOTICE.parts.map((p, i) => <p key={i}>{p}</p>)}
        </details>
      </div>
      <fieldset className={styles.question}>
        <legend className={styles.prompt}>{C1_PROMPT}</legend>
        {radios("c1", C1_OPTIONS)}
      </fieldset>
      {errorBox}
      <div className={styles.actions}>
        <button type="submit" className={styles.btnPrimary}>Continuar</button>
        {exitButton}
      </div>
    </form>);
  }
  if (flow.step === "f1" || flow.step === "f2") {
    const step = flow.step;
    return frame(step === "f1" ? "Requisito 1 de 2" : "Requisito 2 de 2", <form onSubmit={(e) => filterSubmit(e, step)} noValidate>
      <fieldset className={styles.question}>
        <legend className={styles.prompt}>{step === "f1" ? F1_PROMPT : F2_PROMPT}</legend>
        {step === "f2" && <MoreHelp text={F2_HELP} summary="Qué trabajos cuentan" />}
        {radios(step, step === "f1" ? F1_OPTIONS : F2_OPTIONS)}
      </fieldset>
      {errorBox}
      <div className={styles.actions}>
        <button type="submit" className={styles.btnPrimary}>Continuar</button>
        {exitButton}
      </div>
    </form>);
  }

  const submitEarly = (
    <button type="button" className={styles.btnGhost} onClick={() => apply(requestSubmit(flow))}>
      Terminar y enviar lo respondido
    </button>
  );

  if (flow.step === "guide") {
    return frame(GUIDE_TITLE, <>
      <div className={styles.guide}>
        <ol>{GUIDE_STEPS.map((p, i) => <li key={i}>{p}</li>)}</ol>
        <MoreHelp text={GUIDE_HELP} />
      </div>
      {/* 031: respuesta local, no enviada: solo elige el tiempo verbal de las preguntas. */}
      <fieldset className={styles.question}>
        <legend className={styles.prompt}>{TENSE_PROMPT}</legend>
        <p className={styles.help}>{TENSE_NOTE}</p>
        <div className={styles.choices}>
          {TENSE_OPTIONS.map((o) => (
            <Choice key={o.code} type="radio" name="tense" option={o} checked={chosenTense === o.code}
              onChange={() => setTense(o.code as Tense)} />
          ))}
        </div>
      </fieldset>
      <p className={styles.lead}>{INTRO}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => apply(advance(flow))}>Empezar las preguntas</button>
        <div className={styles.secondaryActions}>{submitEarly}{exitButton}</div>
      </div>
    </>);
  }

  if (flow.step === "confirm") {
    return frame("Confirmar el envío", <>
      <p className={styles.lead}>{M.confirmQuestion}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={confirmSubmit}>Enviar respuestas</button>
        <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
      </div>
    </>);
  }

  const enabled = enabledItems(flow);
  const screens = enabled;
  // S1: el ítem de organización cuenta como una pregunta más, la última.
  const total = screens.length + (flow.variant === "S1" ? 1 : 0);

  if (flow.step === EMPLOYER) {
    return frame(`Pregunta ${total} de ${total}`, <form
      onSubmit={(e) => { e.preventDefault(); apply(advance(flow)); }} noValidate>
      <fieldset className={styles.question}>
        <legend id="legend-Q16" className={styles.prompt}>
          <span className={styles.reminder}>{PERIOD_REMINDERS.H}</span>
          {EMPLOYER_PROMPTS[tense]}
        </legend>
        <p className={styles.help}>{EMPLOYER_NOTE}</p>
        <p className={styles.help}>{reference ? EMPLOYER_HELP_REFERENCE : EMPLOYER_HELP}</p>
        {reference && <MoreHelp text={EMPLOYER_MORE_HELP_REFERENCE} />}
        {pin && isH11(pin) && <p className={styles.help}>{H11_ATTRIBUTION}</p>}
        {/* S1 solo se activa con una instantánea fijada (withVariant). */}
        {pin && <EmployerSelector pin={pin} published={h11Published} labelledBy="legend-Q16" answer={flow.employer} reference={reference}
          onAnswer={(answer) => setFlow(answerEmployer(flow, answer))} />}
      </fieldset>
      <p className={styles.current} aria-live="polite">
        Respuesta actual: <strong>{flow.employer ? describeAnswer(flow.employer, reference) : OMISSION_TEXT}</strong>
      </p>
      <div className={styles.actions}>
        <button type="submit" className={styles.btnPrimary}>Continuar</button>
        <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
        <button type="button" className={styles.btnSecondary} disabled={!flow.employer}
          onClick={() => setFlow(answerEmployer(flow, null))}>
          Dejar en blanco
        </button>
        <div className={styles.secondaryActions}>{submitEarly}{exitButton}</div>
      </div>
    </form>, { position: total, total, topic: "Organización empleadora" });
  }

  if (flow.step === "review") {
    const shown = enabled.filter((id) => flow.presented.includes(id));
    return frame("Revisión de sus respuestas", <>
      <p>Puede revisar una respuesta antes de enviar. Las preguntas que no se le mostraron no aparecen aquí.</p>
      {blocksFor(flow.rc1).map((block) => {
        const ids = block.items.filter((id) => shown.includes(id));
        const derived = block.items.includes("Q11a") && v06aDerived(flow);
        if (!ids.length && !derived) return null;
        return (
          <section key={block.title} className={styles.reviewBlock}>
            <h3>{block.title}</h3>
            <dl className={styles.review}>
              {ids.map((id) => (
                <Fragment key={id}>
                  <div className={styles.reviewRow}>
                    <dt>{told(id).prompt}</dt>
                    <dd>
                      <span data-blank={flow.answers[id] === undefined || undefined} className={styles.reviewAnswer}>
                        {describe(told(id), flow.answers[id])}
                      </span>
                      <button type="button" className={styles.btnLink} onClick={() => apply(revisit(flow, id))}>
                        Revisar<span className={styles.sr}>: {told(id).prompt}</span>
                      </button>
                    </dd>
                  </div>
                  {/* 030: V06a derivada de V05 = Sí: se muestra, sin pregunta que revisar. */}
                  {id === "Q10" && derived && (
                    <div className={styles.reviewRow}>
                      <dt>{told("Q11a").prompt}</dt>
                      <dd><span className={styles.reviewAnswer}>{DERIVED_V06A_REVIEW}</span></dd>
                    </div>
                  )}
                </Fragment>
              ))}
            </dl>
          </section>
        );
      })}
      {flow.employerPresented && (
        <section className={styles.reviewBlock}>
          <h3>Organización empleadora</h3>
          <dl className={styles.review}>
            <div className={styles.reviewRow}>
              <dt>{EMPLOYER_PROMPTS[tense]}</dt>
              <dd>
                <span data-blank={!flow.employer || undefined} className={styles.reviewAnswer}>
                  {flow.employer ? describeAnswer(flow.employer, reference) : OMISSION_TEXT}
                </span>
                <button type="button" className={styles.btnLink} onClick={() => apply(revisit(flow, EMPLOYER))}>
                  Revisar<span className={styles.sr}>: {EMPLOYER_PROMPTS[tense]}</span>
                </button>
              </dd>
            </div>
          </dl>
        </section>
      )}
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => apply(requestSubmit(flow))}>Enviar respuestas</button>
        <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
        {exitButton}
      </div>
    </>);
  }

  // ---- ítem sustantivo ----
  const id: ItemId = flow.step;
  const position = screens.indexOf(id) + 1;
  const topic = blockOf(id, flow.rc1);
  const actions = (blank?: ReactNode) => (
    <div className={styles.actions}>
      <button type="submit" className={styles.btnPrimary}>Continuar</button>
      <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
      {blank}
      <div className={styles.secondaryActions}>{submitEarly}{exitButton}</div>
    </div>
  );

  const item = told(id);
  const current = flow.answers[id];
  // 031: las etiquetas siguen el tiempo verbal; códigos y orden no cambian.
  const split = splitOptions(id, flow);
  const relabel = <T extends Option>(o: T): T => ({ ...o, label: item.labels[o.code] ?? o.label });
  const list = split.list.map(relabel);
  const cards = split.cards.map(relabel);
  // 031: los cuatro beneficios laborales se preguntan de uno en uno, con su propio indicador.
  const benefits = flow.rc1 ? enabled.filter((m) => blockOf(m, true) === BENEFITS_TITLE) : [];
  const benefitIndex = benefits.indexOf(id);
  const set = (value: Answer | null) => apply(answerItem(flow, id, value));
  const legendId = `legend-${id.replace(".", "-")}`;
  const reminder = PERIOD_REMINDERS[item.period];
  const listCodes = new Set(list.map((o) => o.code));
  // 030: mapa de píxeles de S1 v0.3, como ayuda para el puntero junto a la búsqueda por nombre.
  const province = typeof flow.answers.Q2 === "string" ? flow.answers.Q2 : undefined;
  const cantonGrid = id === "Q3" && province ? map?.provinces[province] : undefined;
  const mapLayers = !flow.rc1 || !map ? null
    : id === "Q2" ? [
      { grid: map.inset, x: 0, y: 0, caption: "Galápagos" },
      { grid: map.national, x: map.inset.width + 2, y: 0 },
    ]
      : cantonGrid ? [{ grid: cantonGrid, x: 0, y: 0 }] : null;

  return frame(`Pregunta ${position} de ${total}`, <form
    onSubmit={(e) => { e.preventDefault(); apply(advance(flow)); }} noValidate>
    {benefitIndex >= 0 && (
      <p className={styles.benefitStep}>{BENEFIT_STEP(benefitIndex + 1, benefits.length)}</p>
    )}
    <fieldset className={styles.question}>
      <legend id={legendId} className={styles.prompt}>
        {reminder && <span className={styles.reminder}>{reminder}</span>}
        {item.prompt}
      </legend>
      {benefitIndex === 0 && <p className={styles.intro}>{BENEFITS_NOTE}</p>}
      {item.note && <p className={styles.help}>{item.note}</p>}
      {item.help && <MoreHelp text={item.help} />}
      {id === "Q2" && flow.answers.Q1 === "remote" && <p className={styles.help}>{REMOTE_NOTE}</p>}
      {/* 030: V06a se dedujo de V05 = Sí; se explica por qué no se pregunta. */}
      {id === "Q11b" && v06aDerived(flow) && <p className={styles.help}>{DERIVED_V06A_NOTES[tense]}</p>}
      {mapLayers && (
        <PixelMapPicker key={`map-${id}`} layers={mapLayers} selectable={listCodes}
          selected={typeof current === "string" ? current : undefined}
          nameOf={(code) => unitName(code)} onSelect={(code) => set(code)}
          hint={id === "Q2" ? MAP_HINT : CANTON_MAP_HINT} />
      )}
      {id === "Q3" && flow.rc1 && (
        <p className={styles.help}>
          Provincia elegida: <strong>{province ? unitName(province) : ""}</strong>{" "}
          <button type="button" className={styles.btnLink} onClick={() => apply(back(flow))}>{CHANGE_PROVINCE}</button>
        </p>
      )}
      {id === "Q4b" ? (
        <OccupationSearch key={id} labelledBy={legendId} value={typeof current === "string" ? current : undefined}
          onSelect={(code) => set(code)} placeholder={PLACEHOLDERS[id] ?? "Buscar"} />
      ) : list.length > 0 && (
        <Combobox key={id} labelledBy={legendId} options={list}
          value={typeof current === "string" ? current : undefined}
          onSelect={(code) => set(code)} placeholder={PLACEHOLDERS[id] ?? "Buscar"} />
      )}
      {list.length > 0 && cards.length > 0 && <p className={styles.otherLabel} aria-hidden="true">O bien:</p>}
      <div className={styles.choices}>
        {cards.map((o) => (
          <Choice key={o.code} type={item.multi ? "checkbox" : "radio"} name={id} option={o}
            checked={isChecked(current, o.code)}
            onChange={(checked) => set(item.multi ? toggleMulti(item, current, o.code, checked) : o.code)} />
        ))}
      </div>
      {flow.rc1 && map && (id === "Q2" || id === "Q3") && <p className={styles.attribution}>{map.attribution}</p>}
    </fieldset>
    <p className={styles.current} aria-live="polite">
      Respuesta actual: <strong>{describe(item, current)}</strong>
    </p>
    {actions(
      <button type="button" className={styles.btnSecondary} disabled={current === undefined} onClick={() => set(null)}>
        Dejar en blanco
      </button>,
    )}
  </form>, { position, total, topic });
}
