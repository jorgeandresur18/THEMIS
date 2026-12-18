"use client";

import { useEffect, useMemo, useRef, useState, type FormEvent, type ReactNode } from "react";
import { unitName } from "./catalog";
import { Combobox } from "./combobox";
import {
  advance, answerConsent, answerF1, answerF2, answerItem, back, buildRecord, enabledItems, exit,
  initialState, requestSubmit, revisit, toggleMulti,
  type Answer, type FlowState, type SubmissionRecord,
} from "./flow";
import {
  C1_OPTIONS, C1_PROMPT, CONSENT_PARAGRAPHS, CONSENT_TITLE, F1_OPTIONS, F1_PROMPT, F2_HELP, F2_OPTIONS,
  F2_PROMPT, GUIDE_PARAGRAPHS, ITEM_BY_ID, MESSAGES, NA, PERIOD_REMINDERS, PERSISTENT_HELP,
  REMOTE_NOTE, STATE_LABELS, WITHDRAWAL_PARAGRAPH, type Item, type ItemId, type Option,
} from "./instrument";
import { createMockService, newSubmissionKey, type Scenario } from "./mock-service";
import {
  BLOCKS, CONSENT_HEADINGS, CONSENT_LEAD_INS, STAGES, WITHDRAWAL_HEADING, blockOf, markPending,
  splitOptions, stageOf,
} from "./presentation";
import styles from "./prototype.module.css";

type Phase = "answering" | "sending" | "admitted" | "rejected" | "uncertain";

const SCENARIOS: readonly { code: Scenario; label: string }[] = [
  { code: "admitted", label: "Envío admitido" },
  { code: "rejected", label: "Rechazo comprobado" },
  { code: "uncertain", label: "Resultado incierto (el envío sí quedó admitido en el simulador)" },
];

const PLACEHOLDERS: Partial<Record<ItemId, string>> = {
  Q2: "Por ejemplo: provincia sintética",
  Q3: "Cantón o ciudad cabecera",
  Q4: "Por ejemplo: hospital, tienda, construcción",
};

function describe(item: Item, answer: Answer | undefined): string {
  if (answer === undefined) return "En blanco";
  const label = (code: string) =>
    item.labels[code] ?? STATE_LABELS[code] ?? (code === NA ? item.naLabel : undefined) ?? unitName(code) ?? code;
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

function Stepper({ stage }: { stage: number }) {
  return (
    <nav aria-label="Etapas del cuestionario" className={styles.stepper}>
      <p className={styles.stepperCompact}>Etapa {stage + 1} de {STAGES.length}: {STAGES[stage]}</p>
      <ol>
        {STAGES.map((name, i) => (
          <li key={name} data-state={i < stage ? "done" : i === stage ? "current" : "todo"}
            aria-current={i === stage ? "step" : undefined}>
            <span className={styles.stepDot} aria-hidden="true">{i < stage ? "✓" : i + 1}</span>
            <span className={styles.stepName}>
              {name}<span className={styles.sr}>{i < stage ? " (completada)" : i === stage ? " (actual)" : ""}</span>
            </span>
          </li>
        ))}
      </ol>
    </nav>
  );
}

function ChoiceCard({ type, name, option, checked, onChange, describedBy }: {
  type: "radio" | "checkbox";
  name: string;
  option: Option;
  checked: boolean;
  onChange: (checked: boolean) => void;
  describedBy?: string;
}) {
  return (
    <label className={styles.choice} data-kind={type}>
      <input type={type} name={name} value={option.code} checked={checked}
        onChange={(e) => onChange(e.target.checked)} aria-describedby={describedBy} />
      <span className={styles.choiceMark} aria-hidden="true" />
      <span className={styles.choiceText}>{option.label}</span>
    </label>
  );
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
  const heading = useRef<HTMLHeadingElement>(null);

  const view = `${flow.step}|${flow.ending ?? ""}|${phase}|${askExit}`;
  useEffect(() => {
    heading.current?.focus();
  }, [view]);

  function apply(next: FlowState) {
    setFlow(next);
    setChoice(null);
    setError("");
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
    <aside className={styles.demo} aria-labelledby="demo-title">
      <h2 id="demo-title" className={styles.demoTitle}>Controles de la demostración</h2>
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
    </aside>
  );

  function frame(title: string, body: ReactNode, options: { eyebrow?: string; tone?: "end" | "ok" | "warn" } = {}) {
    return (
      <div className={styles.layout}>
        <div className={styles.flowColumn}>
          {!flow.ending && phase === "answering" && !askExit && <Stepper stage={stageOf(flow.step)} />}
          <section className={styles.card} data-tone={options.tone} aria-labelledby="step-title">
            {options.eyebrow && <p className={styles.eyebrow}>{options.eyebrow}</p>}
            <h2 id="step-title" ref={heading} tabIndex={-1} className={styles.stepTitle}>{title}</h2>
            {body}
          </section>
        </div>
        {demoPanel}
      </div>
    );
  }

  // ---- terminaciones y resultados ----
  if (flow.ending === "declined") return frame("Gracias", <p className={styles.lead}>{MESSAGES.declined}</p>, { tone: "end" });
  if (flow.ending === "filtered") return frame("Gracias", <p className={styles.lead}>{MESSAGES.filtered}</p>, { tone: "end" });
  if (flow.ending === "exited") return frame("Salida sin envío", <p className={styles.lead}>{MESSAGES.exited}</p>, { tone: "end" });
  if (phase === "sending") {
    return frame("Enviando…", <p role="status" className={styles.lead}>
      <span className={styles.spinner} aria-hidden="true" /> Enviando sus respuestas.
    </p>);
  }
  if (phase === "admitted") {
    return frame("Envío recibido", <>
      <p role="status" className={styles.lead}><Rich text={MESSAGES.admitted} /></p>
      {duplicate && <p className={styles.callout}>Demostración: el reintento usó la misma clave de
        envío y el servicio simulado lo reconoció como el mismo envío, sin duplicarlo.</p>}
    </>, { tone: "ok" });
  }
  if (phase === "rejected") {
    return frame("Envío no guardado", <p role="status" className={styles.lead}><Rich text={MESSAGES.rejected} /></p>, { tone: "warn" });
  }
  if (phase === "uncertain") {
    return frame("Resultado sin confirmar", <>
      <p role="status" className={styles.lead}>{MESSAGES.uncertain}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => payload && send(payload)}>
          Reintentar el mismo envío
        </button>
      </div>
    </>, { tone: "warn" });
  }

  if (askExit) {
    return frame("Salir sin enviar", <>
      <p className={styles.lead}>{MESSAGES.exitQuestion}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnDanger} onClick={() => { setAskExit(false); apply(exit(flow)); }}>
          Salir sin enviar
        </button>
        <button type="button" className={styles.btnSecondary} onClick={() => setAskExit(false)}>Volver</button>
      </div>
    </>, { tone: "warn" });
  }

  const errorBox = error && <p id="step-error" role="alert" className={styles.error}>
    <span aria-hidden="true">⚠ </span>Error: {error}
  </p>;
  const exitButton = (
    <button type="button" className={styles.btnGhost} onClick={() => setAskExit(true)}>Salir sin enviar</button>
  );

  function radios(name: string, options: readonly Option[]) {
    return (
      <div className={styles.choices}>
        {options.map((o) => (
          <ChoiceCard key={o.code} type="radio" name={name} option={o} checked={choice === o.code}
            onChange={() => { setChoice(o.code); setError(""); }} describedBy={error ? "step-error" : undefined} />
        ))}
      </div>
    );
  }

  // ---- entrada y filtros ----
  if (flow.step === "consent") {
    return frame(CONSENT_TITLE, <form onSubmit={(e) => filterSubmit(e, "consent")} noValidate>
      <p className={styles.pendingLegend}>
        <mark className={styles.pending}>[Texto entre corchetes]</mark> marcadores pendientes de aprobación; el
        texto no tiene revisión jurídica ni ética.
      </p>
      <div className={styles.consent}>
        {CONSENT_PARAGRAPHS.map((p, i) => (
          <section key={CONSENT_HEADINGS[i]} className={styles.consentSection}>
            <h3>{CONSENT_HEADINGS[i]}</h3>
            <p><Rich text={p} leadIns={CONSENT_LEAD_INS} /></p>
          </section>
        ))}
        <section className={styles.consentSection}>
          <h3>{WITHDRAWAL_HEADING}</h3>
          <p><Rich text={WITHDRAWAL_PARAGRAPH} /></p>
        </section>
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
    </form>, { eyebrow: "Hoja de información" });
  }
  if (flow.step === "f1" || flow.step === "f2") {
    const step = flow.step;
    return frame(step === "f1" ? "Requisito 1 de 2" : "Requisito 2 de 2", <form onSubmit={(e) => filterSubmit(e, step)} noValidate>
      <fieldset className={styles.question}>
        <legend className={styles.prompt}>{step === "f1" ? F1_PROMPT : F2_PROMPT}</legend>
        {step === "f2" && <p className={styles.help}>{F2_HELP}</p>}
        {radios(step, step === "f1" ? F1_OPTIONS : F2_OPTIONS)}
      </fieldset>
      {errorBox}
      <div className={styles.actions}>
        <button type="submit" className={styles.btnPrimary}>Continuar</button>
        {exitButton}
      </div>
    </form>, { eyebrow: "Antes de empezar" });
  }

  const submitEarly = (
    <button type="button" className={styles.btnGhost} onClick={() => apply(requestSubmit(flow))}>
      Terminar y enviar lo respondido
    </button>
  );

  if (flow.step === "guide") {
    return frame("Un solo trabajo de referencia", <>
      <div className={styles.guide}>
        {GUIDE_PARAGRAPHS.map((p, i) => <p key={i} className={i === GUIDE_PARAGRAPHS.length - 1 ? styles.example : undefined}>{p}</p>)}
      </div>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => apply(advance(flow))}>Empezar las preguntas</button>
        <span className={styles.actionsSpacer} />
        {submitEarly}
        {exitButton}
      </div>
    </>, { eyebrow: "Guía" });
  }

  if (flow.step === "confirm") {
    return frame("Confirmar el envío", <>
      <p className={styles.lead}>{MESSAGES.confirmQuestion}</p>
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={confirmSubmit}>Enviar respuestas</button>
        <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
      </div>
    </>, { eyebrow: "Último paso" });
  }

  const enabled = enabledItems(flow);

  if (flow.step === "review") {
    const shown = enabled.filter((id) => flow.presented.includes(id));
    return frame("Revisión de sus respuestas", <>
      <p>Puede revisar una respuesta antes de enviar. Las preguntas que no se le mostraron no aparecen aquí.</p>
      {BLOCKS.map((block) => {
        const ids = block.items.filter((id) => shown.includes(id));
        if (!ids.length) return null;
        return (
          <section key={block.title} className={styles.reviewBlock}>
            <h3>{block.title}</h3>
            <dl className={styles.review}>
              {ids.map((id) => (
                <div key={id} className={styles.reviewRow}>
                  <dt>{ITEM_BY_ID[id].prompt}</dt>
                  <dd>
                    <span data-blank={flow.answers[id] === undefined || undefined} className={styles.reviewAnswer}>
                      {describe(ITEM_BY_ID[id], flow.answers[id])}
                    </span>
                    <button type="button" className={styles.btnLink} onClick={() => apply(revisit(flow, id))}>
                      Revisar<span className={styles.sr}>: {ITEM_BY_ID[id].prompt}</span>
                    </button>
                  </dd>
                </div>
              ))}
            </dl>
          </section>
        );
      })}
      <div className={styles.actions}>
        <button type="button" className={styles.btnPrimary} onClick={() => apply(requestSubmit(flow))}>Enviar respuestas</button>
        <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
        <span className={styles.actionsSpacer} />
        {exitButton}
      </div>
    </>, { eyebrow: "Antes de enviar" });
  }

  // ---- ítem sustantivo ----
  const id: ItemId = flow.step;
  const item = ITEM_BY_ID[id];
  const current = flow.answers[id];
  const { list, cards } = splitOptions(id, flow);
  const set = (value: Answer | null) => apply(answerItem(flow, id, value));
  const position = enabled.indexOf(id) + 1;
  const legendId = `legend-${id.replace(".", "-")}`;

  return frame(`Pregunta ${position} de ${enabled.length}`, <form
    onSubmit={(e) => { e.preventDefault(); apply(advance(flow)); }} noValidate>
    <div className={styles.progress}>
      <progress max={enabled.length} value={position} aria-labelledby="progress-label" />
      <p id="progress-label" className={styles.progressLabel}>
        Avance: pregunta {position} de {enabled.length}. El total depende de sus respuestas.
      </p>
    </div>
    <p className={styles.persistent}><span aria-hidden="true" className={styles.infoIcon}>i</span>{PERSISTENT_HELP}</p>
    <fieldset className={styles.question}>
      <legend id={legendId} className={styles.prompt}>
        <span className={styles.reminder}>{PERIOD_REMINDERS[item.period]}</span>
        {item.prompt}
      </legend>
      {item.help && <p className={styles.help}>{item.help}</p>}
      {id === "Q2" && flow.answers.Q1 === "remote" && <p className={styles.help}>{REMOTE_NOTE}</p>}
      {list.length > 0 && (
        <Combobox key={id} labelledBy={legendId} options={list}
          value={typeof current === "string" ? current : undefined}
          onSelect={(code) => set(code)} placeholder={PLACEHOLDERS[id] ?? "Buscar"} />
      )}
      {list.length > 0 && cards.length > 0 && <p className={styles.otherLabel} aria-hidden="true">O bien:</p>}
      <div className={styles.choices}>
        {cards.map((o) => (
          <ChoiceCard key={o.code} type={item.multi ? "checkbox" : "radio"} name={id} option={o}
            checked={isChecked(current, o.code)}
            onChange={(checked) => set(item.multi ? toggleMulti(item, current, o.code, checked) : o.code)} />
        ))}
      </div>
    </fieldset>
    <p className={styles.current} aria-live="polite">
      Respuesta actual: <strong>{describe(item, current)}</strong>
    </p>
    <div className={styles.actions}>
      <button type="submit" className={styles.btnPrimary}>Continuar</button>
      <button type="button" className={styles.btnSecondary} onClick={() => apply(back(flow))}>Volver</button>
      <button type="button" className={styles.btnSecondary} disabled={current === undefined} onClick={() => set(null)}>
        Dejar en blanco
      </button>
      <span className={styles.actionsSpacer} />
      {submitEarly}
      {exitButton}
    </div>
  </form>, { eyebrow: blockOf(id) });
}
