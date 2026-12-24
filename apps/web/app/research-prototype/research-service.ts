// Servicio real del canal A (HER-06). Habla solo con el proxy same-origin de THEMIS: sin
// cookies, sin almacenamiento del navegador y sin datos del dispositivo. La K02 la genera el
// navegador al confirmar y se repite solo al reintentar el mismo envío (RL-07).

import type { Pin } from "./employer.ts";
import type { SubmissionRecord } from "./flow.ts";
import { S1_INSTRUMENT_VERSION } from "./instrument.ts";

const BASE = "/api/v1/research/s0";
const METADATA = new Set(["K02", "M01a", "M01b"]);

export type FormEvent = "consent_accepted" | "consent_declined" | "ended_by_f1" | "ended_by_f2";
/** En S1 (HER-10b), la apertura trae la instantánea que fija la campaña. */
export type Opening = { readonly status: "open" | "unavailable" | "uncertain"; readonly selector?: Pin };
export type LiveOutcome =
  | { readonly status: "admitted"; readonly duplicate: boolean; readonly code: string | null }
  | { readonly status: "rejected" }
  | { readonly status: "uncertain" };
export type WithdrawalOutcome = "received" | "malformed" | "throttled" | "uncertain";

type Fetch = typeof fetch;

/** Resultados de la base que confirman que el envío NO quedó guardado. */
const REJECTED = new Set([
  "closed_limit", "closed_deadline", "closed_early", "deadline", "not_open", "paused", "limit",
  "consent_missing", "invalid",
]);

async function post(fetcher: Fetch, path: string, body: unknown): Promise<Response> {
  return fetcher(`${BASE}/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    cache: "no-store",
    credentials: "omit",
    redirect: "error",
    signal: AbortSignal.timeout(15000),
  });
}

/** Separa la fila del formulario en sobre (K02 y versiones) y respuestas por variable. */
export function envelope(record: SubmissionRecord) {
  const answers: Record<string, unknown> = {};
  for (const [name, value] of Object.entries(record)) {
    if (!METADATA.has(name)) answers[name] = value;
  }
  return {
    submission_key: String(record.K02),
    consent_affirmed: true,
    consent_version: String(record.M01b),
    instrument_version: String(record.M01a),
    answers,
  };
}

export function createResearchService(fetcher: Fetch = globalThis.fetch.bind(globalThis)) {
  return {
    async open(): Promise<Opening> {
      try {
        const response = await post(fetcher, "opening", {});
        if (!response.ok) return { status: response.status === 429 || response.status >= 500 ? "uncertain" : "unavailable" };
        const data = (await response.json()) as {
          status?: string;
          instrument_version?: string;
          selector?: { code?: unknown; fingerprint?: unknown } | null;
        };
        if (data.status !== "open") return { status: "unavailable" };
        if (data.instrument_version !== S1_INSTRUMENT_VERSION) return { status: "open" };
        const { code, fingerprint } = data.selector ?? {};
        // S1 sin instantánea fijada no es una apertura válida: falla de forma cerrada.
        if (typeof code !== "string" || typeof fingerprint !== "string") return { status: "unavailable" };
        return { status: "open", selector: { code, fingerprint } };
      } catch {
        return { status: "uncertain" };
      }
    },

    /** Contador agregado; un fallo no interrumpe el recorrido de la persona. */
    async record(event: FormEvent): Promise<void> {
      try {
        await post(fetcher, "events", { event });
      } catch {
        // Sin reintento: los contadores no se reconstruyen desde el navegador.
      }
    },

    async submit(record: SubmissionRecord): Promise<LiveOutcome> {
      let response: Response;
      try {
        response = await post(fetcher, "submissions", envelope(record));
      } catch {
        return { status: "uncertain" };
      }
      // 429 y 5xx: la base pudo haber admitido o no; se ofrece reintentar con la misma K02.
      if (response.status === 429 || response.status >= 500) return { status: "uncertain" };
      // 4xx: el sobre no cruzó a la base; comprobado que no se guardó.
      if (!response.ok) return { status: "rejected" };
      try {
        const { result, withdrawal_code: code } = (await response.json()) as {
          result?: string;
          withdrawal_code?: string | null;
        };
        // MNE-11: el código llega una sola vez, solo si este envío guardó la respuesta.
        if (result === "admitted") {
          return { status: "admitted", duplicate: false, code: typeof code === "string" ? code : null };
        }
        if (result === "duplicate") return { status: "admitted", duplicate: true, code: null };
        if (result !== undefined && REJECTED.has(result)) return { status: "rejected" };
      } catch {
        // Respuesta ilegible: resultado incierto.
      }
      return { status: "uncertain" };
    },

    /** MNE-11: la respuesta es la misma exista o no el código; el código solo viaja en el cuerpo. */
    async withdraw(code: string): Promise<WithdrawalOutcome> {
      try {
        const response = await post(fetcher, "withdrawals", { code });
        if (response.status === 422) return "malformed";
        if (!response.ok) return "uncertain";
        const { result } = (await response.json()) as { result?: string };
        if (result === "received" || result === "malformed" || result === "throttled") return result;
      } catch {
        // Sin conexión o respuesta ilegible: resultado incierto.
      }
      return "uncertain";
    },
  };
}

export type ResearchService = ReturnType<typeof createResearchService>;
