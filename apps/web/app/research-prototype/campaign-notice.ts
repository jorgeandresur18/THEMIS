// 053: avisos públicos del cuestionario según el estado real de la campaña.
//
// El conjunto de datos del despliegue (THEMIS_STUDY_DATASET, solo «real» en el perfil real_r1)
// decide qué avisos son posibles; el estado lo da la apertura que devuelve la base científica
// (abierta o no disponible), nunca la configuración. Así un piloto sintético no se presenta como
// recopilación real y una campaña real cerrada no se presenta como abierta. Sin dependencias: lo
// comprueban las pruebas de node.
import { PILOT_NOTICE } from "./pilot-sheet.ts";

export type Dataset = "real" | "synthetic";

/** Resultado de la apertura de la campaña que informa el formulario. */
export interface OpeningOutcome {
  /** La base admitió la apertura: la campaña está abierta y la versión servida está anclada. */
  readonly open: boolean;
  /** La versión servida es una versión real (THM-), no sintética. */
  readonly real: boolean;
}

export interface Notice {
  readonly title: string;
  readonly text: string;
}

export const R1_OPEN_NOTICE: Notice = {
  title: "Recopilación abierta",
  text: "Sus respuestas forman parte del estudio. Lea la información antes de aceptar; puede saltar cualquier pregunta o salir sin enviar.",
};

export const R1_UNAVAILABLE_NOTICE: Notice = {
  title: "El cuestionario no recibe respuestas en este momento",
  text: "Si ya envió una respuesta, puede pedir su retiro con su código en la página de retiro.",
};

/** Mientras se comprueba el estado, el perfil real no afirma nada. */
export const R1_CHECKING_NOTICE: Notice = {
  title: "Estudio sobre condiciones de trabajo en Ecuador",
  text: "Comprobando si la recopilación está abierta.",
};

/**
 * Aviso de la página del cuestionario. `outcome` es `null` hasta que la apertura responde.
 * - Piloto sintético: siempre el aviso del piloto (las respuestas son ficticias).
 * - Perfil real: abierto solo si la base abrió la campaña con una versión real; si no, no disponible.
 */
export function campaignNotice(dataset: Dataset, outcome: OpeningOutcome | null): Notice {
  if (dataset !== "real") return PILOT_NOTICE;
  if (outcome === null) return R1_CHECKING_NOTICE;
  return outcome.open && outcome.real ? R1_OPEN_NOTICE : R1_UNAVAILABLE_NOTICE;
}

/** Conjunto de datos declarado por el despliegue; cualquier otro valor es sintético. */
export function researchDataset(env: Readonly<Record<string, string | undefined>>): Dataset {
  return env.THEMIS_STUDY_DATASET === "real" ? "real" : "synthetic";
}

const MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
  "septiembre", "octubre", "noviembre", "diciembre"] as const;

/**
 * Fecha límite del retiro (THEMIS_R1_WITHDRAWAL_UNTIL, AAAA-MM-DD), que fija `up.sh close-r1` al
 * cerrar la recopilación: el cierre de la campaña más 30 días. Sin ella, o si no es una fecha
 * válida, `null`: la página no inventa una fecha.
 */
export function withdrawalUntil(env: Readonly<Record<string, string | undefined>>): string | null {
  const value = env.THEMIS_R1_WITHDRAWAL_UNTIL ?? "";
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!match) return null;
  const [year, month, day] = [Number(match[1]), Number(match[2]), Number(match[3])];
  const date = new Date(Date.UTC(year, month - 1, day));
  if (date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) return null;
  return `${day} de ${MONTHS[month - 1]} de ${year}`;
}

/** Aviso de la página de retiro. */
export function withdrawalNotice(dataset: Dataset, until: string | null): Notice {
  if (dataset !== "real") {
    return { title: PILOT_NOTICE.title, text: "Las respuestas del piloto son ficticias y no se usan en la investigación." };
  }
  return until
    ? { title: "La recopilación terminó", text: `Puede pedir el retiro de su respuesta hasta el ${until}. Después, la respuesta forma parte del conjunto congelado para el análisis.` }
    : { title: "Retiro de respuestas del estudio", text: "Puede pedir el retiro de su respuesta hasta 30 días después del cierre de la recopilación. La fecha exacta se publicará en esta página al cerrar." };
}
