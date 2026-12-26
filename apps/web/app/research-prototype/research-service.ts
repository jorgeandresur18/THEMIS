// Servicio real del canal A (HER-06). Habla solo con el proxy same-origin de THEMIS: sin
// cookies y sin datos del dispositivo. La K02 la genera el navegador al confirmar y se repite
// solo al reintentar el mismo envío (RL-07). Este módulo no usa almacenamiento del navegador; la
// única clave pendiente la gestiona pending-submission.ts (ADR-0027 D27-04, propuesto).

import type { Pin } from "./employer.ts";
import { ORGANISATION_FIELD, type SubmissionRecord } from "./flow.ts";
import { CONSENT_VERSION, INSTRUMENT_VERSION, S1_INSTRUMENTS, baseVersion, consentFor } from "./instrument.ts";

const BASE = "/api/v1/research/s0";
const METADATA = new Set(["K02", "M01a", "M01b", ORGANISATION_FIELD]);

export type FormEvent = "consent_accepted" | "consent_declined" | "ended_by_f1" | "ended_by_f2";
/** En S1 (HER-10b), la apertura trae la instantánea que fija la campaña y la versión servida. */
export type Opening = {
  readonly status: "open" | "unavailable" | "uncertain";
  readonly selector?: Pin;
  readonly instrument?: string;
};
export type LiveOutcome =
  | { readonly status: "admitted"; readonly duplicate: boolean; readonly code: string | null }
  | { readonly status: "rejected" }
  | { readonly status: "uncertain" };
/** ADR-0027 D27-04: resultado de comprobar un envío anterior tras recargar la página. */
export type StatusOutcome =
  | { readonly status: "stored"; readonly code: string | null }
  | { readonly status: "not_stored" }
  | { readonly status: "uncertain" };
// ADR-0027 D27-02: sin bloqueo global; un «throttled» heredado se trata como incierto.
export type WithdrawalOutcome = "received" | "malformed" | "uncertain";

type Fetch = typeof fetch;
type Sleep = (ms: number) => Promise<void>;

/**
 * R-H6-2 (024-F.1 E0.3). La API responde 429 con `Retry-After` antes de tocar la base, cuando
 * el limitador global está lleno: repetir la misma petición es seguro (el envío conserva su
 * K02). Se respeta la espera indicada, acotada, y se reintenta como máximo dos veces; los
 * parámetros definitivos dependen de PP-10 y CP-17. Otros errores no se reintentan aquí.
 */
export const RETRY = { attempts: 3, defaultSeconds: 2, maxSeconds: 10 } as const;

export function retryDelay(header: string | null): number {
  const seconds = header !== null && /^\d{1,4}$/.test(header.trim()) ? Number(header.trim()) : RETRY.defaultSeconds;
  return Math.min(Math.max(seconds, 1), RETRY.maxSeconds) * 1000;
}

const wait: Sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** Resultados de la base que confirman que el envío NO quedó guardado. */
const REJECTED = new Set(["not_open", "consent_missing", "invalid"]);
/**
 * F29-A01 (024-F.30). La base aplica el estado de la campaña antes de reconocer una K02 ya
 * admitida: un reintento tras perder la confirmación (por ejemplo, la admisión 500, que cierra
 * la campaña) recibe el cierre o la pausa aunque su respuesta esté guardada. Nunca es un rechazo
 * definitivo: se consulta el estado de esa K02, que no depende de la campaña, y solo `stored`
 * resuelve el resultado (024-F.32).
 */
const CAMPAIGN_STATE = new Set(["closed_limit", "closed_deadline", "closed_early", "deadline", "paused", "limit"]);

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
  // ADR-0031: el identificador de la organización viaja fuera de las respuestas, solo si existe.
  const organisation = record[ORGANISATION_FIELD];
  return {
    submission_key: String(record.K02),
    consent_affirmed: true,
    consent_version: String(record.M01b),
    instrument_version: String(record.M01a),
    answers,
    ...(typeof organisation === "string" ? { organisation } : {}),
  };
}

async function postWithRetry(fetcher: Fetch, sleep: Sleep, path: string, body: unknown): Promise<Response> {
  for (let attempt = 1; ; attempt++) {
    const response = await post(fetcher, path, body);
    if (response.status !== 429 || attempt >= RETRY.attempts) return response;
    await sleep(retryDelay(response.headers.get("retry-after")));
  }
}

export function createResearchService(fetcher: Fetch = globalThis.fetch.bind(globalThis), sleep: Sleep = wait) {
  const send = (path: string, body: unknown) => postWithRetry(fetcher, sleep, path, body);

  /** ADR-0027 D27-04: ¿quedó guardado el envío con esta K02? No cuenta ni guarda nada. */
  async function status(k02: string): Promise<StatusOutcome> {
    try {
      const response = await send("submissions/status", { submission_key: k02 });
      if (!response.ok) return { status: "uncertain" };
      const { result, withdrawal_code: code } = (await response.json()) as {
        result?: string;
        withdrawal_code?: string | null;
      };
      if (result === "stored") return { status: "stored", code: typeof code === "string" ? code : null };
      if (result === "not_stored") return { status: "not_stored" };
    } catch {
      // Sin conexión o respuesta ilegible: resultado incierto.
    }
    return { status: "uncertain" };
  }

  return {
    async open(): Promise<Opening> {
      try {
        const response = await send("opening", {});
        if (!response.ok) return { status: response.status === 429 || response.status >= 500 ? "uncertain" : "unavailable" };
        const data = (await response.json()) as {
          status?: string;
          instrument_version?: string;
          consent_version?: string;
          selector?: { code?: unknown; fingerprint?: unknown } | null;
        };
        if (data.status !== "open") return { status: "unavailable" };
        // F29-M03 (024-F.30): solo se presenta un instrumento y un consentimiento que esta web
        // conoce; cualquier otra apertura falla de forma cerrada.
        // 041 (ADR-0033): un gemelo real se acepta solo con su propio consentimiento.
        if (data.instrument_version === INSTRUMENT_VERSION) {
          return data.consent_version === CONSENT_VERSION ? { status: "open" } : { status: "unavailable" };
        }
        const instrument = data.instrument_version;
        if (typeof instrument !== "string" || !S1_INSTRUMENTS.includes(baseVersion(instrument))) return { status: "unavailable" };
        if (data.consent_version !== consentFor(instrument)) return { status: "unavailable" };
        const { code, fingerprint } = data.selector ?? {};
        // S1 sin instantánea fijada no es una apertura válida: falla de forma cerrada.
        if (typeof code !== "string" || typeof fingerprint !== "string") return { status: "unavailable" };
        return { status: "open", selector: { code, fingerprint }, instrument };
      } catch {
        return { status: "uncertain" };
      }
    },

    /** Contador agregado; un fallo no interrumpe el recorrido de la persona. */
    async record(event: FormEvent): Promise<void> {
      try {
        await send("events", { event });
      } catch {
        // Solo se reintenta el 429 (antes de la base); los contadores no se reconstruyen desde el navegador.
      }
    },

    async submit(record: SubmissionRecord): Promise<LiveOutcome> {
      let response: Response;
      try {
        response = await send("submissions", envelope(record));
      } catch {
        return { status: "uncertain" };
      }
      // 5xx: la base pudo haber admitido o no. 429 tras agotar los reintentos automáticos: no se
      // tocó la base, pero se trata igual y se ofrece reintentar con la misma K02.
      if (response.status === 429 || response.status >= 500) return { status: "uncertain" };
      // 4xx: el sobre no cruzó a la base; comprobado que no se guardó.
      if (!response.ok) return { status: "rejected" };
      try {
        const { result, withdrawal_code: code } = (await response.json()) as {
          result?: string;
          withdrawal_code?: string | null;
        };
        // MNE-11 y ADR-0027 D27-03: el código llega con la admisión y, mientras siga
        // registrado, también con el reintento que encuentra el envío ya guardado.
        const shown = typeof code === "string" ? code : null;
        if (result === "admitted") return { status: "admitted", duplicate: false, code: shown };
        if (result === "duplicate") return { status: "admitted", duplicate: true, code: shown };
        if (result !== undefined && REJECTED.has(result)) return { status: "rejected" };
        if (result === undefined || !CAMPAIGN_STATE.has(result)) return { status: "uncertain" };
      } catch {
        // Respuesta ilegible: resultado incierto.
        return { status: "uncertain" };
      }
      // F29-A01 (024-F.32): solo `stored` confirma la admisión anterior, con su código si sigue
      // registrado. `not_stored` no prueba que un intento anterior en curso no vaya a guardarse
      // si la campaña se reanuda (ADR-0027, RV-02): el resultado sigue incierto y la página
      // conserva la misma K02, sin prolongar su caducidad.
      const previous = await status(String(record.K02));
      if (previous.status === "stored") return { status: "admitted", duplicate: true, code: previous.code };
      return { status: "uncertain" };
    },

    status,

    /** MNE-11: la respuesta es la misma exista o no el código; el código solo viaja en el cuerpo. */
    async withdraw(code: string): Promise<WithdrawalOutcome> {
      try {
        const response = await send("withdrawals", { code });
        if (response.status === 422) return "malformed";
        if (!response.ok) return "uncertain";
        const { result } = (await response.json()) as { result?: string };
        if (result === "received" || result === "malformed") return result;
      } catch {
        // Sin conexión o respuesta ilegible: resultado incierto.
      }
      return "uncertain";
    },
  };
}

export type ResearchService = ReturnType<typeof createResearchService>;
