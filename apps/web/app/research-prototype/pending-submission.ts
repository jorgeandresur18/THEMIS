// Clave pendiente del envío (ADR-0027 D27-04, propuesto; 024-F.1 E2, R0/S0). Es el ÚNICO
// módulo del formulario que usa almacenamiento del navegador, y solo `sessionStorage` (por
// pestaña; se borra al cerrarla). Guarda exactamente { k02, version, expires } desde la
// confirmación hasta el resultado definitivo, con una caducidad de 30 minutos, para poder
// comprobar el envío tras recargar la página. Nunca guarda respuestas, el código de retiro ni
// otro dato. Solo datos sintéticos.

export const PENDING_ENTRY = "themis-research-pending";
export const PENDING_TTL_MS = 30 * 60 * 1000;

export type Pending = { readonly k02: string; readonly version: string; readonly expires: number };
export type PendingStore = Pick<Storage, "getItem" | "setItem" | "removeItem">;

const K02 = /^SYN-K02-[0-9a-f]{32}$/;
const FIELDS = ["expires", "k02", "version"];

/** La `sessionStorage` de la pestaña, o nada si el navegador la bloquea. */
export function tabStore(): PendingStore | null {
  try {
    return globalThis.sessionStorage ?? null;
  } catch {
    return null;
  }
}

export function savePending(store: PendingStore | null, k02: string, version: string, now = Date.now()): void {
  if (!store || !K02.test(k02)) return;
  const entry: Pending = { k02, version, expires: now + PENDING_TTL_MS };
  try {
    store.setItem(PENDING_ENTRY, JSON.stringify(entry));
  } catch {
    // Sin espacio o bloqueado: el formulario sigue igual, sin recuperación tras recargar.
  }
}

export function clearPending(store: PendingStore | null): void {
  try {
    store?.removeItem(PENDING_ENTRY);
  } catch {
    // Nada que hacer.
  }
}

/**
 * La clave pendiente vigente de esta versión (o de una de estas versiones); cualquier otra cosa
 * se borra y se ignora. SC-03 (024-F.28): al abrir la página se aceptan las versiones conocidas
 * (S0 y S1), porque con la campaña no abierta la apertura no dice cuál se sirve.
 */
export function loadPending(
  store: PendingStore | null, version: string | readonly string[], now = Date.now(),
): Pending | null {
  const versions: readonly string[] = typeof version === "string" ? [version] : version;
  if (!store) return null;
  let raw: string | null = null;
  try {
    raw = store.getItem(PENDING_ENTRY);
  } catch {
    return null;
  }
  if (raw === null) return null;
  try {
    const value = JSON.parse(raw) as Record<string, unknown>;
    const valid =
      value !== null && typeof value === "object" &&
      Object.keys(value).sort().join(",") === FIELDS.join(",") &&
      typeof value.k02 === "string" && K02.test(value.k02) &&
      typeof value.version === "string" && versions.includes(value.version) &&
      typeof value.expires === "number" && Number.isFinite(value.expires) &&
      value.expires > now && value.expires <= now + PENDING_TTL_MS;
    if (valid) return { k02: value.k02 as string, version: value.version as string, expires: value.expires as number };
  } catch {
    // Entrada ilegible.
  }
  clearPending(store);
  return null;
}

/**
 * 024-F.24 RV-02. La K02 de un nuevo intento: la pendiente vigente si existe (sin prolongar su
 * caducidad), o una nueva, que queda pendiente. Así, si un envío anterior seguía en curso cuando
 * la consulta respondió `not_stored` y se guarda después, el nuevo intento recibe `duplicate`
 * con el mismo código en lugar de crear una segunda respuesta. Solo se descarta con un
 * resultado definitivo, al reiniciar o al caducar.
 */
export function claimKey(store: PendingStore | null, version: string, fresh: () => string, now = Date.now()): string {
  const pending = loadPending(store, version, now);
  if (pending) return pending.k02;
  const k02 = fresh();
  savePending(store, k02, version, now);
  return k02;
}

/**
 * F29-A02 (024-F.30). La K02 que la página tiene en memoria solo se usa mientras su entrada
 * pendiente siga vigente: se revalida justo antes de cada uso (comprobar, reintentar), con un
 * temporizador y al volver a la pestaña. `loadPending` borra la entrada caducada. Sin
 * almacenamiento disponible no hay entrada que caduque y la página conserva el reintento (RL-07).
 * - `keep`: vigente (o sin almacenamiento);
 * - `forget`: caducada mientras se responde: se olvida la K02 y se sigue respondiendo;
 * - `expired`: caducada mientras se esperaba su resultado: se descarta el envío fijado.
 */
export function revalidate(
  store: PendingStore | null, k02: string | null, versions: readonly string[], awaiting: boolean, now = Date.now(),
): "keep" | "forget" | "expired" {
  if (!store || k02 === null || loadPending(store, versions, now)?.k02 === k02) return "keep";
  return awaiting ? "expired" : "forget";
}

/** F29-A02: milisegundos hasta que caduque la entrada pendiente, o `null` si no hay ninguna. */
export function untilExpiry(store: PendingStore | null, versions: readonly string[], now = Date.now()): number | null {
  const pending = loadPending(store, versions, now);
  return pending ? pending.expires - now : null;
}

/**
 * F29-A02: una terminación voluntaria (no aceptar, un filtro o «Salir sin enviar»), también
 * después de recuperar un envío pendiente, borra la K02 pendiente. Devuelve si la borró.
 */
export function releaseOnEnding(store: PendingStore | null, ending: string | null): boolean {
  if (ending === null) return false;
  clearPending(store);
  return true;
}

/**
 * 024-F.24 RV-03. Vista inicial: una clave pendiente se puede comprobar aunque la campaña no
 * admita respuestas (pausada o cerrada); solo se responde si la apertura lo confirma.
 */
export function openingPhase(open: boolean, pending: boolean): "pending" | "answering" | "unavailable" {
  if (pending) return "pending";
  return open ? "answering" : "unavailable";
}
