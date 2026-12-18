// Servicio de envío SIMULADO para la demostración. No hay red, persistencia ni validación: la
// admisión real corresponde al backend (HER-06, no autorizado) y a su validador. El resultado lo
// elige quien hace la demostración para ensayar los estados de envío de consentimiento §2.

import type { SubmissionRecord } from "./flow.ts";

export type Scenario = "admitted" | "rejected" | "uncertain";
export type Outcome =
  | { readonly status: "admitted"; readonly duplicate: boolean; readonly record: SubmissionRecord }
  | { readonly status: "rejected" }
  | { readonly status: "uncertain" };

function randomHex(bytes: number): string {
  const buffer = new Uint8Array(bytes);
  globalThis.crypto.getRandomValues(buffer);
  return Array.from(buffer, (b) => b.toString(16).padStart(2, "0")).join("");
}

/** Clave aleatoria del envío (K02), sin relación con la persona ni con el dispositivo. */
export function newSubmissionKey(): string {
  return `SYN-K02-${randomHex(16)}`;
}

/**
 * Servicio en memoria. Solo vive mientras la página está abierta; no usa almacenamiento del
 * navegador. Reconoce un reintento con la misma K02 como duplicado técnico (RL-07).
 */
export function createMockService() {
  const admitted = new Map<string, SubmissionRecord>();
  return {
    submit(payload: SubmissionRecord, scenario: Scenario): Outcome {
      const k02 = String(payload.K02);
      const previous = admitted.get(k02);
      if (previous) return { status: "admitted", duplicate: true, record: previous };
      if (scenario === "rejected") return { status: "rejected" };
      const record = { K01: `SYN-K01-${randomHex(16)}`, ...payload };
      // Un resultado incierto puede haberse admitido de verdad: se simula ese caso.
      admitted.set(k02, record);
      if (scenario === "uncertain") return { status: "uncertain" };
      return { status: "admitted", duplicate: false, record };
    },
    count(): number {
      return admitted.size;
    },
  };
}

export type MockService = ReturnType<typeof createMockService>;
