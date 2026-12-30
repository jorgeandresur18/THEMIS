// Registro de la versión del texto visible del cuestionario (027, decisión B-6).
//
// La huella es el SHA-256 en hexadecimal de `textPayload()`: un JSON con claves fijas y en orden
// que reúne los textos que ve la persona (consentimiento, requisitos, guía, preguntas, opciones,
// ayudas, mensajes y textos del ítem de organización). Cambiar cualquier texto cambia la huella;
// una prueba lo comprueba, así que un cambio exige una versión nueva y su registro. No cambia
// los códigos SYN de instrumento ni de consentimiento: al congelar R1, esta huella se registra
// con la versión no sintética (M01b). Sin dependencias: la huella se calcula fuera del navegador.
import {
  REFERENCE_SUMMARY, ROUTE_LABELS, OMISSION_TEXT, V18_LABELS,
} from "./employer.ts";
import {
  ACTIVITY_LABELS, C1_OPTIONS, C1_PROMPT, CONSENT_SECTIONS, CONSENT_SUMMARY, CONSENT_TITLE,
  EMPLOYER_HELP, EMPLOYER_HELP_REFERENCE, EMPLOYER_MORE_HELP_REFERENCE, EMPLOYER_NOTE, EMPLOYER_PROMPT, EMPLOYER_TYPE_PROMPT, F1_OPTIONS, H11_ATTRIBUTION, LIST_SOURCE, F1_PROMPT, F2_HELP, F2_OPTIONS,
  F2_PROMPT, GUIDE_HELP, GUIDE_STEPS, GUIDE_TITLE, INTRO, ITEMS, MESSAGES, PERIOD_REMINDERS,
  PLACEHOLDERS, REMOTE_NOTE, STATE_LABELS, TEXT_VERSION,
  BENEFIT_STEP, BENEFITS_NOTE, BENEFITS_TITLE, CANTON_MAP_HINT, CHANGE_PROVINCE, DERIVED_V06A_NOTES, DERIVED_V06A_REVIEW,
  EMPLOYER_PROMPTS, TENSE_NOTE, TENSE_OPTIONS, TENSE_PROMPT, TENSE_TEXTS,
  MAP_HINT, OCCUPATION_SAVED, OCCUPATION_SEARCH, OCCUPATION_UNAVAILABLE, RC1_ITEMS,
} from "./instrument.ts";

export { TEXT_VERSION };

/**
 * Huella registrada de P-v1.0 (053: hoja de THM-CONSENT-S1-v1.0, sin marcadores; P-v0.8 en 036: e04c9577…a406; P-v0.7 en 035: 4c9b8ba1…39e9fb; P-v0.6 en 033: 46effe5d…1fad; P-v0.5 en 031: a42af4df…191a; P-v0.4 en 030: ccb9eace…68ac; P-v0.3 en 029: 1648881e…a2ac;
 * P-v0.2 en 028: 47c8f21c…ad1d; P-v0.1 en 027: 02c3210b…09c5).
 */
export const TEXT_FINGERPRINT = "c4b8a26cba3952fcc1c7e0aee00f62d0b10131234f71290bfdf878ce6efe0fe4";

export function textPayload(): string {
  return JSON.stringify({
    version: TEXT_VERSION,
    consent: { title: CONSENT_TITLE, summary: CONSENT_SUMMARY, sections: CONSENT_SECTIONS, prompt: C1_PROMPT, options: C1_OPTIONS },
    eligibility: { f1: [F1_PROMPT, F1_OPTIONS], f2: [F2_PROMPT, F2_OPTIONS, F2_HELP] },
    guide: { title: GUIDE_TITLE, steps: GUIDE_STEPS, help: GUIDE_HELP },
    questions: { intro: INTRO, remote: REMOTE_NOTE, items: ITEMS, placeholders: PLACEHOLDERS, periods: PERIOD_REMINDERS, states: STATE_LABELS, activities: ACTIVITY_LABELS },
    employer: { prompt: EMPLOYER_PROMPT, note: EMPLOYER_NOTE, help: EMPLOYER_HELP, helpReference: EMPLOYER_HELP_REFERENCE, moreHelpReference: EMPLOYER_MORE_HELP_REFERENCE, reference: REFERENCE_SUMMARY, type: EMPLOYER_TYPE_PROMPT, sources: LIST_SOURCE, attribution: H11_ATTRIBUTION, routes: ROUTE_LABELS, types: V18_LABELS, omission: OMISSION_TEXT },
    messages: MESSAGES,
    // 030 (P-v0.4): textos de S1 v0.3 (ocupación, beneficios laborales, V06a derivada y mapa).
    rc1: {
      items: RC1_ITEMS, benefits: [BENEFITS_TITLE, BENEFITS_NOTE, BENEFIT_STEP(1, 4)], derived: [DERIVED_V06A_NOTES, DERIVED_V06A_REVIEW],
      map: [MAP_HINT, CANTON_MAP_HINT, CHANGE_PROVINCE],
      occupation: { saved: OCCUPATION_SAVED, unavailable: OCCUPATION_UNAVAILABLE, search: OCCUPATION_SEARCH },
    },
    // 031 (P-v0.5): redacción según la respuesta local de la guía, que no se envía.
    tense: { prompt: TENSE_PROMPT, options: TENSE_OPTIONS, note: TENSE_NOTE, texts: TENSE_TEXTS, employer: EMPLOYER_PROMPTS },
  });
}

/**
 * 050: huella de la presentación del piloto público (`PILOTO-1`, pilot-sheet.ts), registrada aparte
 * de P-v0.8: la hoja de R1 conserva su versión y su huella. Cambiar un texto del piloto exige una
 * versión nueva y su huella.
 */
/**
 * 054: huella del aviso complementario LOPDP-1 (lopdp-notice.ts), que acompaña a P-v1.0 en R1 sin
 * cambiar su huella. Cambiar un texto del aviso exige una versión nueva y su huella.
 */
export const LOPDP_TEXT_FINGERPRINT = "3565179413c8d8c3f15a0f509e5f567aef3bd3bf826d66450fbb15b639541130";

export const PILOT_TEXT_FINGERPRINT = "a51a8f33784f1dabae0579ed211871442aec04195d7ea22a2e054ba879dc2c2d";
