// 038: preparación para un análisis neutrosófico futuro (T, I, F). NO se implementa ninguna
// fórmula: la metodología debe desarrollarse y validarse antes (APOLLO; propuesta 037 §9).
//
// Lo que sí fija este archivo es la separación de las fuentes de evidencia, para no equiparar
// automáticamente:
//   - las respuestas que declaran la condición (k),
//   - las que declaran lo contrario (n − k),
//   - la ausencia de respuesta sustantiva (NS, PNR, OM, AB, NA, «todavía no me correspondía»),
//   - la falta de respuestas suficientes (n < n_min) y
//   - la incertidumbre estadística (amplitud del intervalo).
// Cada «lente» recibe esas fuentes por separado. Solo existe la lente clásica (grupos de 037).

import type { OrgCell, Reference, TierOrMissing } from "./model.ts";
import { tierOf } from "./model.ts";

export interface EvidenceSources {
  readonly declaresCondition: number;
  readonly declaresContrary: number;
  readonly withoutSubstantiveAnswer: number;
  /** Respuestas válidas por debajo del mínimo: no hay comparación posible. */
  readonly belowMinimum: boolean;
  /** Amplitud del intervalo al 95 %, o `null` sin estimación. */
  readonly intervalWidth: number | null;
}

export function sourcesOf(cell: OrgCell, reference: Reference, nMin: number): EvidenceSources {
  const e = cell[reference];
  return {
    declaresCondition: cell.k,
    declaresContrary: cell.n - cell.k,
    withoutSubstantiveAnswer: cell.excluded,
    belowMinimum: cell.n < nMin,
    intervalWidth: e ? e.high - e.low : null,
  };
}

/** Grado de verdad, indeterminación y falsedad, cada uno en [0, 1] e independientes. */
export interface NeutrosophicTriple {
  readonly t: number;
  readonly i: number;
  readonly f: number;
}

export interface Lens<R> {
  readonly id: string;
  readonly label: string;
  readonly status: "implemented" | "reserved";
  readonly evaluate: (cell: OrgCell, reference: Reference, nMin: number) => R | null;
}

/** Lente vigente: los cuatro grupos del motor de 037. */
export const CLASSICAL_LENS: Lens<TierOrMissing> = {
  id: "classical",
  label: "Grupos frente a la referencia (037)",
  status: "implemented",
  evaluate: (cell, reference) => tierOf(cell, reference),
};

/**
 * Lente reservada. Devuelve siempre `null`: no hay fórmula aprobada para T, I ni F, ni una
 * puntuación global, ni posiciones (RB-13; D-RK-06).
 */
export const NEUTROSOPHIC_LENS: Lens<NeutrosophicTriple> = {
  id: "neutrosophic",
  label: "Análisis neutrosófico (T, I, F)",
  status: "reserved",
  evaluate: () => null,
};

export const LENSES = [CLASSICAL_LENS, NEUTROSOPHIC_LENS] as const;
