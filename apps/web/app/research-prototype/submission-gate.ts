// Protección del envío del formulario (V-06, 024-E.3). Fija la clave K02 una sola vez, de forma
// síncrona, y deja pasar un único envío en vuelo. Dos activaciones en el mismo ciclo de eventos
// producen un único envío con una única K02; el reintento tras un resultado incierto reutiliza la
// misma K02 (RL-07). Sin estado de React: el estado de React se actualiza después del evento y no
// sirve como cerrojo. Solo datos sintéticos.

export type SubmissionGate<T> = {
  /** Devuelve el registro fijado; lo construye con una clave nueva solo la primera vez. */
  fix(build: (key: string) => T): T;
  /** El registro fijado, si existe. */
  current(): T | null;
  /** Reserva el único envío en vuelo; `false` si ya hay uno. */
  begin(): boolean;
  /** Libera la reserva al conocerse el resultado. */
  end(): void;
  /** Olvida el registro y la reserva (nuevo formulario). */
  reset(): void;
};

export function createSubmissionGate<T>(newKey: () => string): SubmissionGate<T> {
  let record: T | null = null;
  let busy = false;
  return {
    fix(build) {
      if (record === null) record = build(newKey());
      return record;
    },
    current: () => record,
    begin() {
      if (busy) return false;
      busy = true;
      return true;
    },
    end() {
      busy = false;
    },
    reset() {
      record = null;
      busy = false;
    },
  };
}
