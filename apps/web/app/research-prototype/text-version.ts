// Registro de la versión del texto visible del cuestionario (027, decisión B-6).
//
// La huella es el SHA-256 en hexadecimal de `textPayload()`: un JSON con claves fijas y en orden
// que reúne los textos que ve la persona (consentimiento, requisitos, guía, preguntas, opciones,
// ayudas, mensajes y textos del ítem de organización). Cambiar cualquier texto cambia la huella;
// una prueba lo comprueba, así que un cambio exige una versión nueva y su registro. No cambia
// los códigos SYN de instrumento ni de consentimiento: al congelar R1, esta huella se registra
// con la versión no sintética (M01b). Sin dependencias: la huella se calcula fuera del navegador.
import {
  ROUTE_LABELS, OMISSION_TEXT, V18_LABELS,
} from "./employer.ts";
import {
  ACTIVITY_LABELS, C1_OPTIONS, C1_PROMPT, CONSENT_SECTIONS, CONSENT_SUMMARY, CONSENT_TITLE,
  EMPLOYER_HELP, EMPLOYER_PROMPT, EMPLOYER_TYPE_PROMPT, F1_OPTIONS, F1_PROMPT, F2_HELP, F2_OPTIONS,
  F2_PROMPT, GUIDE_HELP, GUIDE_STEPS, GUIDE_TITLE, INTRO, ITEMS, MESSAGES, PERIOD_REMINDERS,
  PLACEHOLDERS, REMOTE_NOTE, STATE_LABELS, TEXT_VERSION,
} from "./instrument.ts";

export { TEXT_VERSION };

/** Huella registrada de P-v0.1 (027). */
export const TEXT_FINGERPRINT = "02c3210b3e3ca92091066452050266066acddb027f3590a7b301b3b22ae109c5";

export function textPayload(): string {
  return JSON.stringify({
    version: TEXT_VERSION,
    consent: { title: CONSENT_TITLE, summary: CONSENT_SUMMARY, sections: CONSENT_SECTIONS, prompt: C1_PROMPT, options: C1_OPTIONS },
    eligibility: { f1: [F1_PROMPT, F1_OPTIONS], f2: [F2_PROMPT, F2_OPTIONS, F2_HELP] },
    guide: { title: GUIDE_TITLE, steps: GUIDE_STEPS, help: GUIDE_HELP },
    questions: { intro: INTRO, remote: REMOTE_NOTE, items: ITEMS, placeholders: PLACEHOLDERS, periods: PERIOD_REMINDERS, states: STATE_LABELS, activities: ACTIVITY_LABELS },
    employer: { prompt: EMPLOYER_PROMPT, help: EMPLOYER_HELP, type: EMPLOYER_TYPE_PROMPT, routes: ROUTE_LABELS, types: V18_LABELS, omission: OMISSION_TEXT },
    messages: MESSAGES,
  });
}
