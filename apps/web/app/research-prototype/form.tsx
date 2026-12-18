"use client";

import { useEffect, useMemo, useRef, useState, type FormEvent, type ReactNode } from "react";
import { searchCantons, unitName } from "./catalog";
import {
  advance, answerConsent, answerF1, answerF2, answerItem, back, buildRecord, enabledItems, exit,
  initialState, requestSubmit, revisit, toggleMulti, visibleOptions,
  type Answer, type FlowState, type SubmissionRecord,
} from "./flow";
import {
  C1_OPTIONS, C1_PROMPT, CONSENT_PARAGRAPHS, CONSENT_TITLE, F1_OPTIONS, F1_PROMPT, F2_HELP, F2_OPTIONS,
  F2_PROMPT, GUIDE_PARAGRAPHS, ITEM_BY_ID, MESSAGES, NA, PERIOD_REMINDERS, PERSISTENT_HELP,
  REMOTE_NOTE, STATE_LABELS, WITHDRAWAL_PARAGRAPH, type Item, type ItemId, type Option,
} from "./instrument";
import { createMockService, newSubmissionKey, type Scenario } from "./mock-service";
import styles from "./prototype.module.css";

type Phase = "answering" | "sending" | "admitted" | "rejected" | "uncertain";

const SCENARIOS: readonly { code: Scenario; label: string }[] = [
  { code: "admitted", label: "Envío admitido" },
  { code: "rejected", label: "Rechazo comprobado" },
  { code: "uncertain", label: "Resultado incierto (el envío sí quedó admitido en el simulador)" },
];

function describe(item: Item, answer: Answer | undefined): string {
  if (answer === undefined) return "En blanco";
  const label = (code: string) =>
    item.labels[code] ?? STATE_LABELS[code] ?? (code === NA ? item.naLabel : undefined) ?? unitName(code) ?? code;
  return typeof answer === "string" ? label(answer) : answer.map(label).join("; ");
}

function isChecked(current: Answer | undefined, code: string): boolean {
  return Array.isArray(current) ? current.includes(code) : current === code;
}

export function PrototypeForm() {
  const service = useMemo(() => createMockService(), []);
  const [flow, setFlow] = useState<FlowState>(initialState);
  const [phase, setPhase] = useState<Phase>("answering");
  const [scenario, setScenario] = useState<Scenario>("admitted");
  const [payload, setPayload] = useState<SubmissionRecord | null>(null);
  const [admittedRecord, setAdmittedRecord] = useState<SubmissionRecord | null>(null);
  const [duplicate, setDuplicate] = useState(false);
  const [askExit, setAskExit] = useState(false);
  const [choice, setChoice] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);

  const view = `${flow.step}|${flow.ending ?? ""}|${phase}|${askExit}`;
  useEffect(() => {
    heading.current?.focus();
  }, [view]);

  function apply(next: FlowState) {
    setFlow(next);
    setChoice(null);
    setError("");
    setQuery("");
  }

  function reset() {
    setFlow(initialState);
    setPhase("answering");
    setPayload(null);
    setAdmittedRecord(null);
    setDuplicate(false);
    setAskExit(false);
    setChoice(null);
    setError("");
    setQuery("");
  }

  function send(record: SubmissionRecord) {
    setPhase("sending");
    // Retardo breve solo para que el estado «Enviando» sea perceptible en la demostración.
    window.setTimeout(() => {
      const outcome = service.submit(record, scenario);
      if (outcome.status === "admitted") {
        setAdmittedRecord(outcome.record);
        setDuplicate(outcome.duplicate);
      }
      setPhase(outcome.status);
    }, 400);
  }

  function confirmSubmit() {
    // La clave del envío se fija al confirmar y se conserva en los reintentos (RL-07).
    const record = payload ?? buildRecord(flow, newSubmissionKey());
    setPayload(record);
    send(record);
  }

  function filterSubmit(event: FormEvent<HTMLFormElement>, step: "consent" | "f1" | "f2") {
    event.preventDefault();
    if (choice === null) {
      setError("Elija una opción para continuar o use «Salir sin enviar».");
      return;
    }
    if (step === "consent") apply(answerConsent(flow, choice as "accept" | "decline"));
    else if (step === "f1") apply(answerF1(flow, choice));
    else apply(answerF2(flow, choice));
  }

  const demoPanel = (
    <aside className={styles.demo} aria-label="Controles de la demostración">
      <p><strong>Controles de la demostración.</strong> No forman parte del instrumento.</p>
      <fieldset disabled={phase === "sending"}>
        <legend>Resultado que devolverá el servicio simulado</legend>
        {SCENARIOS.map((s) => (
          <label key={s.code} className={styles.option}>
            <input type="radio" name="scenario" value={s.code} checked={scenario === s.code}
              onChange={() => setScenario(s.code)} />
            {s.label}
          </label>
        ))}
      </fieldset>
      <p>Envíos admitidos en la memoria de esta página: {service.count()}. Se pierden al recargar.</p>
      <button type="button" onClick={reset} className={styles.secondary}>Reiniciar la demostración</button>
      {payload && (
        <details>
          <summary>Vista técnica: fila sintética solicitada</summary>
          <pre className={styles.code}>{JSON.stringify(admittedRecord ?? payload, null, 2)}</pre>
          <p>K01 la asigna el servicio al admitir. La fila solo contiene códigos y estados; la
            validación real (RL-01, RL-03, RL-04) corresponde al backend.</p>
        </details>
      )}
    </aside>
  );

  function frame(title: string, body: ReactNode) {
    return (
      <>
        <section className={styles.card} aria-labelledby="step-title">
          <h2 id="step-title" ref={heading} tabIndex={-1}>{title}</h2>
          {body}
        </section>
        {demoPanel}
      </>
    );
  }

  // ---- terminaciones y resultados ----
  if (flow.ending === "declined") return frame("Gracias", <p>{MESSAGES.declined}</p>);
  if (flow.ending === "filtered") return frame("Gracias", <p>{MESSAGES.filtered}</p>);
  if (flow.ending === "exited") return frame("Salida sin envío", <p>{MESSAGES.exited}</p>);
  if (phase === "sending") return frame("Enviando…", <p role="status">Enviando sus respuestas.</p>);
  if (phase === "admitted") {
    return frame("Envío recibido", <>
      <p role="status">{MESSAGES.admitted}</p>
      {duplicate && <p className={styles.note}>Demostración: el reintento usó la misma clave de
        envío y el servicio simulado lo reconoció como el mismo envío, sin duplicarlo.</p>}
    </>);
  }
  if (phase === "rejected") return frame("Envío no guardado", <p role="status">{MESSAGES.rejected}</p>);
  if (phase === "uncertain") {
    return frame("Resultado sin confirmar", <>
      <p role="status">{MESSAGES.uncertain}</p>
      <div className={styles.actions}>
        <button type="button" onClick={() => payload && send(payload)}>Reintentar el mismo envío</button>
      </div>
    </>);
  }

  if (askExit) {
    return frame("Salir sin enviar", <>
      <p>{MESSAGES.exitQuestion}</p>
      <div className={styles.actions}>
        <button type="button" onClick={() => { setAskExit(false); apply(exit(flow)); }}>Salir sin enviar</button>
        <button type="button" className={styles.secondary} onClick={() => setAskExit(false)}>Volver</button>
      </div>
    </>);
  }

  const errorBox = error && <p id="step-error" role="alert" className={styles.error}>Error: {error}</p>;
  const exitButton = (
    <button type="button" className={styles.secondary} onClick={() => setAskExit(true)}>Salir sin enviar</button>
  );

  function radios(name: string, options: readonly Option[]) {
    return options.map((o) => (
      <label key={o.code} className={styles.option}>
        <input type="radio" name={name} value={o.code} checked={choice === o.code}
          onChange={() => { setChoice(o.code); setError(""); }}
          aria-describedby={error ? "step-error" : undefined} />
        {o.label}
      </label>
    ));
  }

  // ---- entrada y filtros ----
  if (flow.step === "consent") {
    return frame(CONSENT_TITLE, <form onSubmit={(e) => filterSubmit(e, "consent")} noValidate>
      {CONSENT_PARAGRAPHS.map((p) => <p key={p.slice(0, 40)}>{p}</p>)}
      <p>{WITHDRAWAL_PARAGRAPH}</p>
      <fieldset>
        <legend>{C1_PROMPT}</legend>
        {radios("c1", C1_OPTIONS)}
      </fieldset>
      {errorBox}
      <div className={styles.actions}>
        <button type="submit">Continuar</button>
        {exitButton}
      </div>
    </form>);
  }
  if (flow.step === "f1" || flow.step === "f2") {
    const step = flow.step;
    return frame("Antes de empezar", <form onSubmit={(e) => filterSubmit(e, step)} noValidate>
      <fieldset>
        <legend>{step === "f1" ? F1_PROMPT : F2_PROMPT}</legend>
        {step === "f2" && <p className={styles.help}>{F2_HELP}</p>}
        {radios(step, step === "f1" ? F1_OPTIONS : F2_OPTIONS)}
      </fieldset>
      {errorBox}
      <div className={styles.actions}>
        <button type="submit">Continuar</button>
        {exitButton}
      </div>
    </form>);
  }

  const submitEarly = (
    <button type="button" className={styles.secondary} onClick={() => apply(requestSubmit(flow))}>
      Terminar y enviar lo respondido
    </button>
  );

  if (flow.step === "guide") {
    return frame("Un solo trabajo de referencia", <>
      {GUIDE_PARAGRAPHS.map((p) => <p key={p.slice(0, 40)}>{p}</p>)}
      <div className={styles.actions}>
        <button type="button" onClick={() => apply(advance(flow))}>Continuar</button>
        {submitEarly}
        {exitButton}
      </div>
    </>);
  }

  if (flow.step === "confirm") {
    return frame("Confirmar el envío", <>
      <p>{MESSAGES.confirmQuestion}</p>
      <div className={styles.actions}>
        <button type="button" onClick={confirmSubmit}>Enviar respuestas</button>
        <button type="button" className={styles.secondary} onClick={() => apply(back(flow))}>Volver</button>
      </div>
    </>);
  }

  const enabled = enabledItems(flow);

  if (flow.step === "review") {
    return frame("Revisión de sus respuestas", <>
      <p>Puede revisar una respuesta antes de enviar. Las preguntas que no se le mostraron no
        aparecen aquí.</p>
      <dl className={styles.review}>
        {enabled.filter((id) => flow.presented.includes(id)).map((id) => (
          <div key={id}>
            <dt>{ITEM_BY_ID[id].prompt}</dt>
            <dd>
              {describe(ITEM_BY_ID[id], flow.answers[id])}{" "}
              <button type="button" className={styles.link} onClick={() => apply(revisit(flow, id))}>
                Revisar<span className={styles.sr}> esta respuesta</span>
              </button>
            </dd>
          </div>
        ))}
      </dl>
      <div className={styles.actions}>
        <button type="button" onClick={() => apply(requestSubmit(flow))}>Enviar respuestas</button>
        <button type="button" className={styles.secondary} onClick={() => apply(back(flow))}>Volver</button>
        {exitButton}
      </div>
    </>);
  }

  // ---- ítem sustantivo ----
  const id: ItemId = flow.step;
  const item = ITEM_BY_ID[id];
  const current = flow.answers[id];
  const options = visibleOptions(item, flow);
  const set = (value: Answer | null) => apply(answerItem(flow, id, value));
  const matches = id === "Q3" && typeof flow.answers.Q2 === "string" ? searchCantons(flow.answers.Q2, query) : [];
  const position = enabled.indexOf(id) + 1;

  return frame(`Pregunta ${position} de ${enabled.length}`, <form
    onSubmit={(e) => { e.preventDefault(); apply(advance(flow)); }} noValidate>
    <p className={styles.help}>{PERSISTENT_HELP}</p>
    <fieldset>
      <legend>
        <span className={styles.reminder}>{PERIOD_REMINDERS[item.period]}</span> {item.prompt}
      </legend>
      {item.help && <p className={styles.help}>{item.help}</p>}
      {id === "Q2" && flow.answers.Q1 === "remote" && <p className={styles.help}>{REMOTE_NOTE}</p>}
      {id === "Q3" && (
        <div className={styles.search}>
          <label>Buscar por cantón o ciudad cabecera (opcional; no se envía)
            <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} autoComplete="off" />
          </label>
          {query && (
            <p role="status">
              {matches.length ? `${matches.length} resultado(s):` : "Sin resultados en esta provincia."}
            </p>
          )}
          {matches.length > 0 && <ul>
            {matches.map((code) => <li key={code}>
              <button type="button" className={styles.link} onClick={() => set(code)}>
                Elegir {unitName(code)}
              </button>
            </li>)}
          </ul>}
        </div>
      )}
      {options.map((o) => (
        <label key={o.code} className={styles.option}>
          <input
            type={item.multi ? "checkbox" : "radio"}
            name={id}
            value={o.code}
            checked={isChecked(current, o.code)}
            onChange={(e) => set(item.multi ? toggleMulti(item, current, o.code, e.target.checked) : o.code)}
          />
          {o.label}
        </label>
      ))}
    </fieldset>
    <p className={styles.state} aria-live="polite">
      Respuesta actual: {describe(item, current)}
    </p>
    <div className={styles.actions}>
      <button type="submit">Continuar</button>
      <button type="button" className={styles.secondary} onClick={() => apply(back(flow))}>Volver</button>
      <button type="button" className={styles.secondary} disabled={current === undefined} onClick={() => set(null)}>
        Dejar en blanco
      </button>
      {submitEarly}
      {exitButton}
    </div>
  </form>);
}
