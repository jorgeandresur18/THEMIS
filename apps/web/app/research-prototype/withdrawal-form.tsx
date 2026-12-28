"use client";

// Retiro con código (MNE-11, R0/S0). Sin cookies ni almacenamiento del navegador: el código solo
// viaja en el cuerpo de una solicitud same-origin y no se conserva en la página tras enviarlo.

import { useMemo, useRef, useState, type FormEvent } from "react";
import { MESSAGES } from "./instrument";
import { PILOT_MESSAGES } from "./pilot-sheet";
import { createResearchService, type WithdrawalOutcome } from "./research-service";
import styles from "./prototype.module.css";

const texts = (m: Readonly<Record<"withdrawalReceived" | "withdrawalMalformed" | "withdrawalUncertain", string>>): Record<WithdrawalOutcome, string> => ({
  received: m.withdrawalReceived,
  malformed: m.withdrawalMalformed,
  uncertain: m.withdrawalUncertain,
});

/** `pilot` (050): textos del piloto público, sin términos internos. */
export function WithdrawalForm({ pilot = false }: { pilot?: boolean }) {
  const TEXT = texts(pilot ? PILOT_MESSAGES : MESSAGES);
  const service = useMemo(() => createResearchService(), []);
  const [code, setCode] = useState("");
  const [sending, setSending] = useState(false);
  const [outcome, setOutcome] = useState<WithdrawalOutcome | null>(null);
  const inFlight = useRef(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (inFlight.current || code.trim() === "") return;
    inFlight.current = true;
    setSending(true);
    // Se vacía la región viva para que un resultado repetido vuelva a anunciarse (R-H6-4).
    setOutcome(null);
    let result: WithdrawalOutcome = "uncertain";
    try {
      result = await service.withdraw(code);
    } catch {
      // Resultado incierto.
    } finally {
      // O-R3-1 (024-F.1 E0.4): la reserva se libera siempre.
      inFlight.current = false;
      setSending(false);
    }
    setOutcome(result);
    // Solo se conserva si conviene corregirlo o repetir la misma solicitud.
    if (result === "received") setCode("");
  }

  return (
    <section aria-labelledby="withdrawal-title">
      <h2 id="withdrawal-title" className={styles.stepTitle}>Retirar una respuesta</h2>
      <p className={styles.lead}>
        Escriba el código de retiro que recibió al enviar sus respuestas. Se ignoran mayúsculas,
        espacios y guiones.
      </p>
      <form onSubmit={submit} noValidate>
        <label htmlFor="withdrawal-code">Código de retiro</label>
        <input id="withdrawal-code" name="withdrawal-code" className={styles.withdrawalInput}
          value={code} onChange={(e) => setCode(e.target.value)} autoComplete="off"
          autoCapitalize="none" spellCheck={false} maxLength={128} inputMode="text"
          aria-describedby={outcome ? "withdrawal-result" : undefined} />
        <div className={styles.actions}>
          <button type="submit" className={styles.btnPrimary} disabled={sending}>
            {sending ? "Enviando…" : "Solicitar el retiro"}
          </button>
        </div>
      </form>
      {/* Región viva persistente (R-H6-4): existe antes del resultado y solo cambia su texto. */}
      <p id="withdrawal-result" role="status" aria-live="polite" aria-atomic="true"
        className={outcome === null ? styles.sr : outcome === "received" ? styles.callout : styles.error}>
        {outcome === null ? "" : TEXT[outcome]}
      </p>
    </section>
  );
}
