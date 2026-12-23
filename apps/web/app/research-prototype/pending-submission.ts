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

/** La clave pendiente vigente de esta versión; cualquier otra cosa se borra y se ignora. */
export function loadPending(store: PendingStore | null, version: string, now = Date.now()): Pending | null {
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
      value.version === version &&
      typeof value.expires === "number" && Number.isFinite(value.expires) &&
      value.expires > now && value.expires <= now + PENDING_TTL_MS;
    if (valid) return { k02: value.k02 as string, version, expires: value.expires as number };
  } catch {
    // Entrada ilegible.
  }
  clearPending(store);
  return null;
}
