// 050: presentation of the public test pilot (synthetic campaign). It replaces, only in the public
// pilot profile, the draft information sheet of R1 (P-v0.8, `CONSENT_*` in instrument.ts), which
// keeps its markers, version and fingerprint until it is frozen for real collection. These texts
// carry no pending markers and no internal identifiers, and state only confirmed facts: no dates,
// measured times, approvals or retention periods that are still pending. Their own fingerprint is
// pinned in text-version.ts (`PILOT_TEXT_FINGERPRINT`): changing a text needs a new version.
import { MESSAGES } from "./instrument.ts";

export const PILOT_TEXT_VERSION = "PILOTO-1";

export const PILOT_TITLE = "Antes de empezar";

/** The single notice of the test pilot, shown once above the questionnaire. */
export const PILOT_NOTICE = {
  title: "Piloto de prueba",
  text: "Responda con datos inventados. Mientras dure el piloto, las respuestas solo sirven para probar el cuestionario: no se usan en la investigación ni se publican.",
} as const;

export interface PilotPart {
  readonly title: string;
  readonly text: string;
}

/** Essential conditions, visible before accepting (participation, data, organisation, risk, withdrawal). */
export const PILOT_ESSENTIALS: readonly PilotPart[] = [
  { title: "Participación", text: "Es voluntaria y toma unos minutos. Puede saltar cualquier pregunta o salir; solo se guarda si confirma el envío." },
  { title: "Sus datos", text: "No le pedimos nombre, cédula, teléfono ni correo. Las respuestas son categorías, no montos exactos. No usamos cookies ni rastreadores." },
  { title: "Organización (opcional)", text: "Puede buscar en el listado público del SRI la organización que le contrató. La búsqueda se hace en su dispositivo. Si la confirma, se guarda un código protegido de esa organización, nunca su nombre ni su RUC." },
  { title: "Riesgo", text: "Alguien que conozca su situación podría reconocerle al combinar varias respuestas. No podemos garantizar el anonimato." },
  { title: "Retiro", text: "Al enviar recibirá un código. Con él puede pedir en la página de retiro que se borre su respuesta, sin dar su nombre." },
];

/** Further information, in collapsible sections. */
export const PILOT_SECTIONS: readonly { readonly heading: string; readonly parts: readonly string[] }[] = [
  { heading: "Qué es THEMIS y para qué es este estudio", parts: [
    "THEMIS es una iniciativa independiente de investigación, inteligencia y transparencia laboral en Ecuador, del Ing. Jorge Andrés Urgilés. No es un sistema oficial del Gobierno, del IESS ni de ninguna universidad, y no es un trámite, una inspección ni una denuncia.",
    "El estudio busca describir en conjunto lo que cuentan las personas sobre un trabajo de los últimos 12 meses: contrato, horario, afiliación al IESS, pagos y beneficios. No revisa casos individuales ni saca conclusiones jurídicas sobre personas.",
    "Más adelante, las respuestas podrán servir para elaborar indicadores y clasificaciones de organizaciones a partir de lo que cuenten muchas personas. Nada de eso se publicará sin una validación metodológica, ética, jurídica y de privacidad, ni con grupos tan pequeños que permitan reconocer a alguien.",
  ] },
  { heading: "Qué se envía y qué no", parts: [
    "Se envían sus respuestas, en categorías. La provincia, el cantón y la ocupación son opcionales.",
    "La ocupación se busca en la clasificación CIUO 08 del INEC y el lugar en un mapa; ambos funcionan en su dispositivo. De la ocupación solo se guarda el grupo amplio, por ejemplo «Profesionales de la salud». El mapa no usa su ubicación.",
    "Si confirma una organización del listado, se envían su tipo, su actividad registrada y su RUC. THEMIS comprueba que el RUC está en el listado y lo convierte de inmediato en un código interno con una clave secreta. Es un cálculo de un solo sentido: con el código no se obtiene el RUC. THEMIS no guarda el RUC ni el nombre. En lugar de buscarla, puede decir que trabaja para una persona particular, que no la encuentra, que no sabe quién es o que prefiere no decirlo.",
    "No le pedimos su nombre ni el de otras personas, ni cédula, dirección, teléfono, correo o documentos.",
  ] },
  { heading: "Quién es responsable y dónde se guardan los datos", parts: [
    "El responsable es el Ing. Jorge Andrés Urgilés, investigador independiente, y es el único que administra el servidor y puede ver las respuestas individuales.",
    "Los datos viajan cifrados y se guardan en un servidor de Microsoft Azure en Estados Unidos. Las copias de seguridad se guardan cifradas. Los registros técnicos del servidor no contienen su dirección IP ni sus respuestas y se borran a los 30 días.",
    "El código de la organización se guarda aparte de sus respuestas, y saber a qué organización corresponde exige la clave secreta, que solo custodia el responsable.",
  ] },
  { heading: "Uso de datos móviles", parts: [
    "El listado de organizaciones ocupa unos 29 MB y se descarga una sola vez, cuando el cuestionario se acerca a la pregunta sobre la organización, para que la búsqueda funcione en su dispositivo. Si su plan de datos es limitado, conviene usar wifi.",
  ] },
  { heading: "Cómo retirar su respuesta", parts: [
    "El código de retiro aparece una sola vez, al enviar. Guárdelo en privado: quien lo tenga podría pedir el retiro.",
    "Para pedirlo, escriba el código en la página «Retirar mis respuestas». Si lo pierde, no hay forma de recuperarlo por su nombre, porque las respuestas no lo llevan.",
  ] },
  { heading: "Sobre este piloto", parts: [
    "El piloto sirve para probar el funcionamiento, la claridad y la seguridad del cuestionario antes de la recopilación real.",
    "La recopilación real empezará cuando terminen las revisiones pendientes, con su propia hoja de información, y se anunciará en este sitio.",
  ] },
];

/** Messages of the questionnaire that in P-v0.8 still carry pending markers. */
export const PILOT_MESSAGES = {
  ...MESSAGES,
  withdrawalCode: "Guárdelo en privado. Con él puede pedir en la página de retiro que se borre esta respuesta.",
  rejected: "Su envío no se guardó. Puede deberse a un problema temporal o a que el piloto ya no recibe respuestas. Inténtelo más tarde.",
  pendingSharedDevice: "Si usa un dispositivo compartido, cierre esta pestaña al terminar.",
  withdrawalReceived: "Solicitud recibida. Si el código es válido y la respuesta aún existe, se eliminará. Por privacidad, esta página no indica si el código existe.",
} as const;

export function pilotPayload(): string {
  return JSON.stringify({
    version: PILOT_TEXT_VERSION, title: PILOT_TITLE, notice: PILOT_NOTICE, essentials: PILOT_ESSENTIALS,
    sections: PILOT_SECTIONS, messages: PILOT_MESSAGES,
  });
}
