// Prototipo aislado del formulario científico S0 (PROMPT 024-D.8). Solo demostración local
// con respuestas sintéticas; no inicia HER-06 ni sustituye al validador del backend.
//
// Fuentes: MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md (§§1-7), MNEMOSYNE-CONSENT-S0-v0.1.md y
// MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md (HARM-02: códigos de V14_01). Los códigos y
// estados deben coincidir con themis.research.domain.instrument; la prueba
// tests/research-prototype.test.mjs recalcula la huella SYN-FP-2 y la compara con la anclada.

export const INSTRUMENT_VERSION = "SYN-INSTR-S0-v0.2";
export const DICTIONARY_VERSION = "SYN-DICT-v0.2";
export const CONSENT_VERSION = "SYN-CONSENT-S0-v0.1";
export const CATALOG_VERSION = "SYN-CAT-v1";
export const PINNED_FINGERPRINT = "c8c487dda7aca20478d190583dae2b0e1d1902ce46366870ebd90ff487eda6f8";
// Variante S1 sintética (HER-10b): S0 v0.2 más el ítem de organización (employer.ts).
export const S1_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.1";
export const S1_DICTIONARY_VERSION = "SYN-DICT-S1-v0.1";
export const S1_PINNED_FINGERPRINT = "3897c9138c7af60ad6a1ba4deb6f0677b30d3a7ed0b97923cd215806bdc05a2b";
// 029 (ADR-0031): S1 v0.2 = S1 v0.1 con el catálogo oficial DPA 2026 (archivo externo de custodia,
// comprobado por su huella) y, con un listado H11, la referencia interna de la organización.
export const S1_V02_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.2";
export const S1_V02_PINNED_FINGERPRINT = "c3fc5cfc7fcc3496a68bbe7c11637efee1749acca8385a34eb092b25dd5abf73";
export const DPA_CATALOG_VERSION = "SYN-CAT-DPA2026";
export const DPA_CATALOG_SHA256 = "64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c";
// 030 (ADR-0032): S1 v0.3, el instrumento de THEMIS RC1. S1 v0.2 más la ocupación (Q4b, V21), la
// procedencia de V06a (V06a_P) y tres beneficios (Q15.02 a Q15.04). El catálogo CIUO 08 y el mapa
// de píxeles son archivos externos de custodia, comprobados por su huella.
export const S1_V03_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.3";
export const S1_V03_DICTIONARY_VERSION = "SYN-DICT-S1-v0.3";
export const S1_V03_PINNED_FINGERPRINT = "1e9f0c8c7f8b26c4329f67f19513f036c53e4fb55a8221c579c1aefc8fc93c29";
export const CIUO_CATALOG_VERSION = "SYN-CAT-CIUO08";
export const CIUO_CATALOG_SHA256 = "240b3709aae36fca08689058f3ac2a241a26f6b61be23db7e501fc7073731eb1";
export const MAP_VERSION = "SYN-MAP-DPA2026";
export const MAP_SHA256 = "c8aa50b6406c54f6f2e618e3136a00ff842bf950e45d08d01aa29e1675d753c0";
// 035 (ADR-0032 D32-14): S1 v0.4 = S1 v0.3 con un código más en V04 (Q5), «servicios prestados sin
// factura acordada o sin que se definiera». Los demás códigos de V04 conservan su significado.
export const S1_V04_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.4";
export const S1_V04_DICTIONARY_VERSION = "SYN-DICT-S1-v0.4";
export const S1_V04_PINNED_FINGERPRINT = "3a7c93b4889336f4294b4567bc1c845bde08a73182a20f60407e52f055138647";
export const V04_UNINVOICED = "uninvoiced_services";
export const V04_BASE_CODES: readonly string[] = ["paid_internship", "dependent_contract", "invoiced_services", "verbal_agreement", "other"];
/** Códigos de V04 en S1 v0.4, en el orden en que se muestran (primera opción que describa el acuerdo). */
export const V04_SERVICES_CODES: readonly string[] = ["paid_internship", "dependent_contract", "invoiced_services", V04_UNINVOICED, "verbal_agreement", "other"];
export const S1_INSTRUMENTS: readonly string[] = [S1_INSTRUMENT_VERSION, S1_V02_INSTRUMENT_VERSION, S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION];
/** Versiones con la referencia interna de la organización y el catálogo DPA 2026 (029, 030, 035). */
export const REFERENCE_INSTRUMENTS: readonly string[] = [S1_V02_INSTRUMENT_VERSION, S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION];
/** Versiones de RC1 (ocupación, V06a derivada y beneficios): S1 v0.3 y S1 v0.4. */
export const RC1_INSTRUMENTS: readonly string[] = [S1_V03_INSTRUMENT_VERSION, S1_V04_INSTRUMENT_VERSION];
/**
 * 041 (ADR-0033, propuesto): versiones de un perfil real que reproducen exactamente las preguntas,
 * opciones y códigos de una versión sintética. La web presenta el mismo recorrido y envía la versión
 * y el consentimiento que sirvió la apertura. Hoy solo existe el gemelo de verificación (nadie
 * responde); las versiones reales de R1 se añaden al congelarlas (B-6), sin cambiar textos.
 */
export const REAL_CHECK_INSTRUMENT_VERSION = "THM-CHECK-INSTR-S1-v1.0";
export const REAL_CHECK_CONSENT_VERSION = "THM-CHECK-CONSENT-S1-v1.0";
/**
 * 053 (B-6): versiones congeladas de R1. Reproducen las preguntas, opciones y códigos de S1 v0.4;
 * el consentimiento nombra la hoja P-v1.0 por su huella (text-version.ts). El gemelo de
 * verificación (THM-CHECK-) es su copia exacta para comprobar el perfil real con respuestas
 * fabricadas; el clúster de producción rechaza los códigos THM-CHECK-.
 */
export const R1_INSTRUMENT_VERSION = "THM-INSTR-S1-v1.0";
export const R1_CONSENT_VERSION = "THM-CONSENT-S1-v1.0";
export const REAL_TWINS: Readonly<Record<string, string>> = {
  [REAL_CHECK_INSTRUMENT_VERSION]: S1_V04_INSTRUMENT_VERSION,
  [R1_INSTRUMENT_VERSION]: S1_V04_INSTRUMENT_VERSION,
};
const SERVED_CONSENTS: Readonly<Record<string, string>> = {
  [REAL_CHECK_INSTRUMENT_VERSION]: REAL_CHECK_CONSENT_VERSION,
  [R1_INSTRUMENT_VERSION]: R1_CONSENT_VERSION,
};
/** La versión sintética cuyas preguntas reproduce una versión servida (ella misma si no es un gemelo). */
export function baseVersion(version: string): string {
  return REAL_TWINS[version] ?? version;
}
/** El consentimiento que corresponde a una versión servida. */
export function consentFor(version: string): string {
  return SERVED_CONSENTS[version] ?? CONSENT_VERSION;
}

export const NS = "NS";
export const PNR = "PNR";
export const OM = "OM";
export const AB = "AB";
export const NA = "NA";
export const SE = "SE";
export const STATE_CODES: readonly string[] = [NS, PNR, OM, AB, NA, SE];

export const MULTI_PROVINCE = "multi_province";
export const SPECIAL_OR_UNDETERMINED = "special_or_undetermined";
export const V13_EXCLUSIVE = "none";

export type ItemId =
  | "Q1" | "Q2" | "Q3" | "Q4" | "Q5" | "Q6" | "Q7" | "Q8" | "Q9" | "Q10"
  | "Q11a" | "Q11b" | "Q11c" | "Q12" | "Q13" | "Q14" | "Q15.01"
  // 030: solo en S1 v0.3.
  | "Q4b" | "Q15.02" | "Q15.03" | "Q15.04";

export type Period = "H" | "L" | "T" | "U" | "W";

export interface Option {
  readonly code: string;
  readonly label: string;
}

export interface Item {
  readonly id: ItemId;
  readonly variable: string;
  /** Códigos sustantivos de la versión, en orden (los territoriales se resuelven aparte). */
  readonly codes: readonly string[];
  /** Estados admitidos (matriz variable × estado). Solo NS, PNR y NA se ofrecen como opción. */
  readonly states: readonly string[];
  readonly territorial: boolean;
  readonly multi: boolean;
  readonly period: Period;
  readonly prompt: string;
  readonly labels: Readonly<Record<string, string>>;
  readonly naLabel?: string;
  /** Ayuda que define límites metodológicos: siempre visible (P-v0.1 §1). */
  readonly note?: string;
  /** Ayuda plegada en «Más ayuda»; un párrafo por línea. */
  readonly help?: string;
  /** 030: título breve cuando el ítem comparte pantalla con otros (beneficios laborales). */
  readonly short?: string;
}

const yesNo = { yes: "Sí", no: "No" } as const;

function item(
  id: ItemId,
  variable: string,
  states: string,
  period: Period,
  prompt: string,
  labels: Record<string, string>,
  extra: Partial<Pick<Item, "naLabel" | "note" | "help" | "territorial" | "multi" | "codes" | "short">> = {},
): Item {
  return {
    id,
    variable,
    codes: extra.codes ?? Object.keys(labels),
    states: states.split(" "),
    territorial: extra.territorial ?? false,
    multi: extra.multi ?? false,
    period,
    prompt,
    labels,
    naLabel: extra.naLabel,
    note: extra.note,
    help: extra.help,
    short: extra.short,
  };
}

export const ACTIVITY_LABELS: Readonly<Record<string, string>> = {
  act_g01: "Agricultura, cría de animales, actividades forestales o pesca",
  act_g02: "Minas y canteras; fábricas; electricidad, gas, agua, saneamiento o manejo de residuos",
  act_g03: "Construcción",
  act_g04: "Comercio o reparación de vehículos",
  act_g05: "Transporte, almacenamiento, información o comunicaciones",
  act_g06: "Alojamiento o servicio de comidas",
  act_g07: "Finanzas, seguros, bienes raíces, servicios profesionales o técnicos, investigación o servicios de oficina y apoyo",
  act_g08: "Administración pública, defensa o administración de la seguridad social",
  act_g09: "Enseñanza",
  act_g10: "Salud o asistencia social",
  act_g11: "Un hogar que contrata a alguien para trabajar allí o un hogar que produce para su propio uso sin una actividad principal diferenciada",
  act_g12: "Arte, entretenimiento, recreación, otros servicios u organismos internacionales",
};

// Orden del instrumento (cuestionario §6). Texto visible: redacción P-v0.1 (026), aplicada sin
// cambiar códigos, estados, saltos ni períodos de referencia (MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1).
export const ITEMS: readonly Item[] = [
  // 031 (P-v0.5): el texto de base es la redacción neutral, válida si la persona sigue o no en ese
  // trabajo; TENSE_TEXTS da la redacción en presente o en pasado (sin cambiar códigos ni períodos).
  item("Q1", "V17", "PNR OM AB", "L",
    "¿Dónde ha hecho ese trabajo la mayor parte del tiempo?", {
      fixed_site: "En persona, en un mismo lugar",
      remote: "A distancia o en teletrabajo",
      itinerant: "En persona, moviéndome entre lugares como parte del trabajo",
      no_fixed_site: "En persona, sin un lugar habitual (moverme no es parte del trabajo)",
    }, {
      help: "Si ha combinado varias formas, elija la de más tiempo. Si empatan, la más reciente. Si no puede decidir, deje la pregunta en blanco.",
    }),
  item("Q2", "V02", "NS PNR OM AB SE", "L",
    "¿En qué provincia ha hecho ese trabajo la mayor parte del tiempo? (Opcional)", {
      [MULTI_PROVINCE]: "Varias provincias",
      [SPECIAL_OR_UNDETERMINED]: "Zona especial o sin provincia definida",
    }, { territorial: true }),
  item("Q3", "V16", "NS PNR OM AB SE", "L",
    "¿En qué cantón queda ese lugar de trabajo? (Opcional)", {}, {
      territorial: true,
      codes: [],
      help: "Puede buscarlo por el nombre de la ciudad principal del cantón.",
    }),
  item("Q4", "V03", "NS PNR OM AB", "H",
    "¿A qué se dedica o se dedicaba principalmente su lugar de trabajo?", { ...ACTIVITY_LABELS }, {
      note: "Piense en el lugar, no en su oficio.",
      help: [
        "Por ejemplo, para un contador que trabaja en un hospital, la respuesta es «Salud».",
        "Si una empresa le envió a trabajar a otro lugar, elija la actividad de ese lugar.",
        "Si ha trabajado en varios lugares: el de Ecuador donde pasó más horas en los últimos 12 meses; si empatan, el último.",
        "Si el lugar hace varias cosas, elija la principal, aunque su tarea sea otra. Si no puede saberlo, marque «No sé».",
      ].join("\n"),
    }),
  item("Q5", "V04", "NS PNR OM AB", "H",
    "¿Qué acuerdo ha tenido en ese trabajo la mayor parte del tiempo? Elija la primera opción que lo describa.", {
      paid_internship: "Práctica o pasantía pagada",
      dependent_contract: "Me contrataron como empleado o empleada",
      invoiced_services: "Servicios prestados, acordando entregar factura",
      // 035 (S1 v0.4): solo se ofrece cuando la campaña sirve S1 v0.4 (`V04_SERVICES_CODES`).
      [V04_UNINVOICED]: "Servicios prestados, sin acordar factura o sin que eso se definiera",
      verbal_agreement: "Solo un acuerdo de palabra, sin ninguna de las formas anteriores",
      other: "Otro tipo de acuerdo",
    }, {
      codes: V04_BASE_CODES,
      note: "Un acuerdo de palabra también puede ser de servicios prestados: elija lo que se acordó, aunque no esté por escrito.",
      help: [
        "Esta respuesta describe cómo se acordó el trabajo; no decide qué tipo de relación laboral es.",
        "Si entregó facturas en la práctica se pregunta después, por separado.",
        "Si no sabe cuál corresponde, marque «No sé».",
      ].join("\n"),
    }),
  item("Q6", "V10", "NS PNR OM AB", "H",
    "¿Ha entregado facturas a quien le contrató por ese trabajo?", { ...yesNo }, {
      note: "Responda según lo que ha hecho en la práctica, aunque se haya acordado otra cosa.",
    }),
  item("Q7", "V11", "NS PNR OM AB", "H",
    "¿Quien le contrató decide o decidía su horario?", {
      yes: "Sí, quien me contrató lo decide",
      partial: "En parte: me fija algunos horarios y los demás los decido yo",
      no: "No, lo decido yo",
    }, {
      note: "Cuente también si otra persona le comunica el horario en nombre de quien le contrató.",
      help: "Responda igual si presta servicios o entrega facturas: la pregunta es solo sobre quién decide el horario.",
    }),
  item("Q8", "V07", "NS PNR OM AB", "T",
    "En total, ¿cuánto ha durado ese trabajo? Si ya terminó, cuente hasta que terminó.", {
      b1: "Menos de 6 meses",
      b2: "De 6 meses a 1 año (incluido 1 año)",
      b3: "Más de 1 año y hasta 3 años",
      b4: "Más de 3 años y hasta 5 años",
      b5: "Más de 5 años",
    }),
  item("Q9", "V08", "NS PNR OM AB", "H",
    "¿Cuántas horas trabaja o trabajaba en una semana normal?", {
      h_lt20: "Menos de 20",
      h20_39: "De 20 a menos de 40",
      h40: "Exactamente 40",
      h41_48: "Más de 40 y hasta 48",
      h_gt48: "Más de 48",
      variable: "Varía tanto que no hay una semana normal",
    }),
  // 030 (P-v0.4): redacción simplificada sin cambiar códigos, estados ni períodos. V05 es la
  // situación actual o al terminar; V06a, el historial durante ese trabajo.
  item("Q10", "V05", "NS PNR OM AB", "U",
    "¿Está afiliado al IESS por ese trabajo?", { ...yesNo }, {
      note: "Si ya no trabaja allí, responda según su situación al terminar.",
      help: "No cuente una afiliación por otro trabajo, por cuenta propia o como familiar.",
    }),
  item("Q11a", "V06a", "NS PNR OM AB", "T",
    "¿Ha estado afiliado al IESS alguna vez durante ese trabajo?", { ...yesNo }, {
      help: "Cuente cualquier momento desde que empezó ese trabajo. No cuente una afiliación por otro trabajo, por cuenta propia o como familiar.",
    }),
  item("Q11b", "V06b", "NS PNR OM AB SE", "T",
    "¿Su primera afiliación al IESS por ese trabajo empezó desde el inicio o después?", {
      from_start: "Desde que empecé ese trabajo",
      after_start: "Después de empezar ese trabajo",
    }),
  item("Q11c", "V06c", "NS PNR OM AB SE", "T",
    "Después de su primera afiliación por ese trabajo, ¿ha habido algún tiempo en que ha seguido trabajando allí sin estar afiliado o afiliada?", { ...yesNo }, {
      help: "Marque «Sí» aunque después no haya vuelto a estar afiliado o afiliada por ese trabajo. Si el trabajo ya terminó, no cuente lo que pasó después.",
    }),
  item("Q12", "V09", "NS PNR OM AB", "H",
    "En un mes normal, ¿cuánto gana o ganaba en ese trabajo antes de descuentos?", {
      p1: "Menos de USD 482",
      p2: "De USD 482 a menos de 723",
      p3: "De USD 723 a menos de 964",
      p4: "De USD 964 a menos de 1 446",
      p5: "USD 1 446 o más",
    }, {
      // 035: ayuda visible para pagos que no son mensuales; los rangos y la variable no cambian.
      note: "Si el pago es por semana, quincena, comisión o tarea, sume lo de un mes normal.",
      help: [
        "Cuente el pago antes de aportes, impuestos u otros descuentos, aunque cambie un poco de un mes a otro.",
        "Un mes tiene dos quincenas o unas cuatro semanas y un tercio.",
        "No incluya lo de otros trabajos, devoluciones de gastos ni pagos extraordinarios, como liquidación, décimos o utilidades.",
        "Si no puede calcularlo o solo conoce lo que recibe después de descuentos, marque «No sé».",
      ].join("\n"),
    }),
  item("Q13", "V12", "NS PNR OM AB NA", "W",
    "En los últimos 12 meses, ¿con qué frecuencia no le pagaron a tiempo en ese trabajo? Cuente solo los pagos cuya fecha acordada ya había llegado.", {
      never: "Nunca",
      occasional: "Algunas veces (menos de la mitad)",
      frequent: "La mitad de las veces o más, pero no todas",
      always: "Todas las veces",
    }, {
      naLabel: "No aplica: en esos 12 meses no venció ningún pago de ese trabajo",
      // HARM-01: define «Todas las veces» y «No aplica»; no se pliega.
      note: "«No le pagaron a tiempo» quiere decir que el pago llegó tarde o que todavía se lo deben.",
      help: [
        "Cuente cada pago cuyo plazo acordado pasó dentro de esos 12 meses, aunque sea uno solo.",
        "Marque «Todas las veces» si el único pago que venció llegó tarde o se lo deben, o si todos los pagos vencidos siguen pendientes, aunque no haya recibido nada.",
        "Si en esos 12 meses no venció ningún pago de ese trabajo, marque «No aplica».",
      ].join("\n"),
    }),
  item("Q14", "V13", "NS PNR OM AB", "H",
    "¿Qué descuentos ha visto en sus pagos de ese trabajo? Puede marcar varios.", {
      ss_contribution: "Aporte al IESS o a la seguridad social",
      other_explained: "Otros descuentos que me explicaron",
      other_unexplained: "Otros descuentos que no me explicaron",
      [V13_EXCLUSIVE]: "Ningún descuento",
    }, {
      multi: true,
      help: "Marque «Ningún descuento» solo si sabe, por sus pagos, que no le descontaron nada. Si no recibió pagos o no pudo saberlo, marque «No sé» o déjela en blanco.",
    }),
  item("Q15.01", "V14_01", "NS PNR OM AB NA", "H",
    "Según lo que le dijeron o acordaron, ¿ese trabajo incluye o incluía vacaciones pagadas?", {
      included: "Sí, con vacaciones pagadas",
      not_included: "No, sin vacaciones pagadas",
    }, {
      naLabel: "No aplica a mi situación",
      // HARM-02: define «Sí» y «No aplica»; no se pliega.
      note: "Son días de descanso en los que se sigue recibiendo el pago. Marque «Sí» aunque todavía no las haya tomado. «No aplica» es solo para un encargo puntual por un precio único, sin períodos de trabajo y descanso.",
      help: "Cobrar por tarea, llevar poco tiempo o haber terminado no significa que no aplique. No cuente feriados, descansos semanales ni el dinero recibido al terminar como vacaciones pagadas. Si no sabe si estaban incluidas, marque «No sé».",
      short: "Vacaciones pagadas",
    }),
];

// 030 (ADR-0032): ítems nuevos de S1 v0.3. Los códigos de V21 son los 43 grupos CIUO 08 de dos
// dígitos; sus nombres llegan con el catálogo externo y no forman parte de la huella.
export const CIUO_GROUPS: readonly string[] = [
  "01", "02", "03", "11", "12", "13", "14", "21", "22", "23", "24", "25", "26", "31", "32", "33", "34", "35",
  "41", "42", "43", "44", "51", "52", "53", "54", "61", "62", "63", "71", "72", "73", "74", "75", "81", "82", "83",
  "91", "92", "93", "94", "95", "96",
];
export const V21_CODES: readonly string[] = CIUO_GROUPS.map((g) => `ciuo_${g}`);
const benefit = (received: string, notReceived: string) =>
  ({ received, not_received: notReceived, not_due_yet: "Todavía no me correspondía" });
// 035: diferencia entre las respuestas de los beneficios, igual en las tres pantallas. «No aplica»
// no traslada el criterio de HARM-02 (vacaciones): no define cuándo corresponde cada pago, solo
// separa «No aplica» de «No sé». Pendiente de ratificación en CP-10 (PIL-20). P-v0.8 (036).
const BENEFIT_ANSWERS_HELP = [
  "«No lo recibí»: ya le correspondía en esos 12 meses y no se lo pagaron.",
  "«Todavía no me correspondía»: en esos 12 meses aún no llegaba la fecha de pago.",
  "«No aplica a mi situación»: si considera que este pago no forma parte de su forma de trabajo. Si no sabe si le correspondía, marque «No sé».",
  "«No sé»: no puede saber si lo recibió o si le correspondía.",
].join("\n");
const DECIMO_HELP = [
  "Cuente también el pago de cada mes junto con el sueldo (mensualizado) o el de una sola vez al año (acumulado).",
  BENEFIT_ANSWERS_HELP,
].join("\n");
export const RC1_ITEMS: readonly Item[] = [
  item("Q4b", "V21", "NS PNR OM AB", "H",
    "¿Qué trabajo realiza o realizaba principalmente? (Opcional)", {}, {
      codes: V21_CODES,
      note: "Piense en su tarea, no en el lugar. Por ejemplo, quien programa en una clínica busca «programador».",
      help: [
        "Escriba su oficio o profesión con sus palabras y elija el título más parecido de la lista oficial CIUO 08 del INEC.",
        "Solo se guarda el grupo al que pertenece ese título, por ejemplo «Profesionales de la salud»; el título que elige no se envía.",
        "Si son varias tareas, elija la que lleva más tiempo. Si no encuentra su trabajo, marque «No sé» o deje la pregunta en blanco.",
      ].join("\n"),
    }),
  item("Q15.02", "V14_02", "NS PNR OM AB NA", "W",
    "En los últimos 12 meses, ¿ha recibido el décimo tercer sueldo de ese trabajo?",
    benefit("Sí, lo recibí", "No lo recibí"),
    { naLabel: "No aplica a mi situación", help: DECIMO_HELP, short: "Décimo tercer sueldo" }),
  item("Q15.03", "V14_03", "NS PNR OM AB NA", "W",
    "En los últimos 12 meses, ¿ha recibido el décimo cuarto sueldo de ese trabajo?",
    benefit("Sí, lo recibí", "No lo recibí"),
    { naLabel: "No aplica a mi situación", help: DECIMO_HELP, short: "Décimo cuarto sueldo" }),
  item("Q15.04", "V14_04", "NS PNR OM AB NA", "W",
    "En los últimos 12 meses, ¿ha recibido utilidades de ese trabajo?",
    benefit("Sí, las recibí", "No las recibí"), {
      naLabel: "No aplica a mi situación",
      short: "Utilidades",
      note: "No todas las organizaciones reparten utilidades: responder «No» no significa que haya una irregularidad.",
      help: [
        "Las utilidades son una parte de las ganancias del año que algunas organizaciones reparten entre quienes trabajan, por ejemplo si tuvieron ganancias.",
        "«No las recibí»: ya le correspondían en esos 12 meses y no se las pagaron.",
        "«Todavía no me correspondía»: en esos 12 meses aún no llegaba la fecha del reparto.",
        "«No aplica a mi situación»: si considera que el reparto de utilidades no forma parte de su forma de trabajo. Si no sabe si le correspondía, marque «No sé».",
        "«No sé»: no puede saber si las recibió o si le correspondían.",
      ].join("\n"),
    }),
];

// 031 (P-v0.5): redacción según la respuesta local «¿Sigue en ese trabajo?» de la guía. Esa
// respuesta no se envía ni se guarda: solo elige el tiempo verbal. Sin respuesta, el texto de base
// (neutral). Solo cambia el texto: los códigos, los estados y los períodos son los mismos.
export type Tense = "current" | "past" | "neutral";
type TenseText = Partial<Pick<Item, "prompt" | "note" | "help">> & { readonly labels?: Readonly<Record<string, string>> };
export const TENSE_TEXTS: Readonly<Record<"current" | "past", Partial<Record<ItemId, TenseText>>>> = {
  current: {
    Q1: { prompt: "¿Dónde hace ese trabajo la mayor parte del tiempo?" },
    Q2: { prompt: "¿En qué provincia hace ese trabajo la mayor parte del tiempo? (Opcional)" },
    Q4: { prompt: "¿A qué se dedica principalmente su lugar de trabajo?" },
    Q4b: { prompt: "¿Qué trabajo realiza principalmente? (Opcional)" },
    Q5: { prompt: "¿Qué acuerdo tiene en ese trabajo la mayor parte del tiempo? Elija la primera opción que lo describa." },
    Q6: { prompt: "¿Entrega facturas a quien le contrató por ese trabajo?",
      note: "Responda según lo que hace en la práctica, aunque se haya acordado otra cosa." },
    Q7: { prompt: "¿Quien le contrató decide su horario?" },
    Q8: { prompt: "Hasta hoy, ¿cuánto tiempo lleva en ese trabajo?" },
    Q9: { prompt: "¿Cuántas horas trabaja en una semana normal?" },
    Q10: { note: "" },
    Q11c: { help: "Marque «Sí» aunque después haya vuelto a estar afiliado o afiliada por ese trabajo." },
    Q12: { prompt: "En un mes normal, ¿cuánto gana en ese trabajo antes de descuentos?" },
    "Q15.01": { prompt: "Según lo que le dijeron o acordaron, ¿ese trabajo incluye vacaciones pagadas?" },
    "Q15.02": { labels: { not_due_yet: "Todavía no me corresponde" } },
    "Q15.03": { labels: { not_due_yet: "Todavía no me corresponde" } },
    "Q15.04": { labels: { not_due_yet: "Todavía no me corresponde" } },
  },
  past: {
    Q1: { prompt: "¿Dónde hacía ese trabajo la mayor parte del tiempo?",
      labels: { no_fixed_site: "En persona, sin un lugar habitual (moverme no era parte del trabajo)" } },
    Q2: { prompt: "¿En qué provincia hacía ese trabajo la mayor parte del tiempo? (Opcional)" },
    Q3: { prompt: "¿En qué cantón quedaba ese lugar de trabajo? (Opcional)" },
    Q4: { prompt: "¿A qué se dedicaba principalmente su lugar de trabajo?" },
    Q4b: { prompt: "¿Qué trabajo realizaba principalmente? (Opcional)" },
    Q5: { prompt: "¿Qué acuerdo tenía en ese trabajo la mayor parte del tiempo? Elija la primera opción que lo describa." },
    Q6: { prompt: "¿Entregaba facturas a quien le contrató por ese trabajo?",
      note: "Responda según lo que hacía en la práctica, aunque se hubiera acordado otra cosa." },
    Q7: { prompt: "¿Quien le contrató decidía su horario?",
      labels: { yes: "Sí, quien me contrató lo decidía", partial: "En parte: me fijaba algunos horarios y los demás los decidía yo", no: "No, lo decidía yo" },
      note: "Cuente también si otra persona le comunicaba el horario en nombre de quien le contrató.",
      help: "Responda igual si prestaba servicios o entregaba facturas: la pregunta es solo sobre quién decidía el horario." },
    Q8: { prompt: "En total, ¿cuánto duró ese trabajo?" },
    Q9: { prompt: "¿Cuántas horas trabajaba en una semana normal?",
      labels: { variable: "Variaba tanto que no había una semana normal" } },
    Q10: { prompt: "Cuando terminó ese trabajo, ¿estaba afiliado al IESS por él?", note: "" },
    Q11a: { prompt: "¿Estuvo afiliado al IESS alguna vez durante ese trabajo?" },
    Q11c: { prompt: "Después de su primera afiliación por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí sin estar afiliado o afiliada?" },
    Q12: { prompt: "En un mes normal, ¿cuánto ganaba en ese trabajo antes de descuentos?" },
    Q14: { prompt: "¿Qué descuentos vio en sus pagos de ese trabajo? Puede marcar varios." },
    "Q15.01": { prompt: "Según lo que le dijeron o acordaron, ¿ese trabajo incluía vacaciones pagadas?" },
    "Q15.02": { prompt: "En los últimos 12 meses, ¿recibió el décimo tercer sueldo de ese trabajo?" },
    "Q15.03": { prompt: "En los últimos 12 meses, ¿recibió el décimo cuarto sueldo de ese trabajo?" },
    "Q15.04": { prompt: "En los últimos 12 meses, ¿recibió utilidades de ese trabajo?" },
  },
};

/** El ítem con la redacción del tiempo verbal elegido; sin cambios en códigos ni estados. */
export function inTense(item: Item, tense: Tense): Item {
  const t = tense === "neutral" ? undefined : TENSE_TEXTS[tense][item.id];
  if (!t) return item;
  return {
    ...item,
    prompt: t.prompt ?? item.prompt,
    note: t.note === undefined ? item.note : t.note || undefined,
    help: t.help ?? item.help,
    labels: t.labels ? { ...item.labels, ...t.labels } : item.labels,
  };
}

export const TENSE_PROMPT = "¿Sigue en ese trabajo? (Opcional)";
export const TENSE_OPTIONS: readonly Option[] = [
  { code: "current", label: "Sí, sigo en ese trabajo" },
  { code: "past", label: "No, ese trabajo ya terminó" },
  { code: "neutral", label: "Prefiero no decirlo" },
];
export const TENSE_NOTE = "Solo sirve para hacerle las preguntas en presente o en pasado. Esta respuesta no se envía ni se guarda.";

export const ITEM_ORDER: readonly ItemId[] = ITEMS.map((i) => i.id);
/** 030: orden de S1 v0.3 (la ocupación tras la actividad; los beneficios tras las vacaciones). */
export const RC1_ORDER: readonly ItemId[] = ITEM_ORDER.flatMap((id): ItemId[] =>
  id === "Q4" ? ["Q4", "Q4b"] : id === "Q15.01" ? ["Q15.01", "Q15.02", "Q15.03", "Q15.04"] : [id]);
export const ITEM_BY_ID: Readonly<Record<ItemId, Item>> = Object.fromEntries(
  [...ITEMS, ...RC1_ITEMS].map((i) => [i.id, i]),
) as Record<ItemId, Item>;
/** 030: procedencia de V06a en S1 v0.3; no es una pregunta. */
export const V06A_PROVENANCE = "V06a_P";

export const STATE_LABELS: Readonly<Record<string, string>> = {
  [NS]: "No sé",
  [PNR]: "Prefiero no responder",
};

// 030 (P-v0.4): sin encabezados que confundían el período (Q10 pregunta por la situación actual o
// al terminar, no «desde que empezó»). Cada pregunta ya nombra su período; queda solo el de los
// últimos 12 meses. 031: ese también se retira, porque las preguntas W ya lo nombran.
export const PERIOD_REMINDERS: Readonly<Record<Period, string>> = {
  H: "",
  L: "",
  W: "",
  T: "",
  U: "",
};

/**
 * Versión del texto visible. P-v0.2 (028): hoja S1 con la fuente y el consumo de datos. P-v0.3
 * (029): referencia interna de la organización y catálogo territorial oficial. P-v0.4 (030): RC1.
 * P-v0.5 (031): redacción en presente, pasado o neutral y beneficios de uno en uno. P-v0.6 (033):
 * código interno (HMAC) explicado sin llamarlo cifrado, uso futuro en indicadores y sin códigos
 * internos a la vista. P-v0.7 (035): servicios prestados sin factura acordada (S1 v0.4), facturación
 * en la práctica, horario, pagos no mensuales, pagos atrasados, beneficios y organización contratante.
 * P-v0.8 (036): ayuda de «No aplica» en décimos y utilidades sin el criterio de vacaciones.
 * Huella en
 * `text-version.ts`.
 */
export const TEXT_VERSION = "P-v1.0";

/** Introducción a las preguntas, una sola vez (P-v0.1 §3; sustituye a la ayuda repetida). */
export const INTRO =
  "Ahora, unas preguntas sobre el trabajo que eligió. Todas son opcionales: puede saltar cualquiera. Si no sabe, marque «No sé»; si prefiere no decirlo, «Prefiero no responder». No necesita documentos.";

export const REMOTE_NOTE =
  "Piense en dónde estaba al trabajar. Si le incomoda, puede dejarla en blanco.";

export const PLACEHOLDERS: Partial<Record<ItemId, string>> = {
  Q2: "Escriba el nombre de la provincia",
  Q3: "Cantón o ciudad cabecera",
  Q4: "Por ejemplo: hospital, tienda, construcción",
  Q4b: "Por ejemplo: programador, enfermera, vendedor",
};

// 030: textos de las pantallas de RC1.
export const BENEFITS_TITLE = "Beneficios laborales";
// 031: los cuatro beneficios se preguntan de uno en uno; la nota se muestra en el primero.
export const BENEFITS_NOTE = "Son cuatro preguntas breves. Responda cada una por separado: recibir o no un beneficio no dice nada sobre los demás.";
export const BENEFIT_STEP = (n: number, of: number) => `Beneficio ${n} de ${of}`;
export const DERIVED_V06A_NOTES: Readonly<Record<Tense, string>> = {
  current: "Como respondió que está afiliado al IESS por ese trabajo, ya sabemos que lo ha estado en algún momento y no se lo volvemos a preguntar.",
  past: "Como respondió que estaba afiliado al IESS al terminar ese trabajo, ya sabemos que lo estuvo en algún momento y no se lo volvemos a preguntar.",
  neutral: "Como respondió que está afiliado al IESS por ese trabajo (o que lo estaba al terminar), ya sabemos que lo ha estado en algún momento y no se lo volvemos a preguntar.",
};
export const MAP_HINT = "Toque su provincia en el mapa o búsquela por su nombre.";
export const CANTON_MAP_HINT = "Toque su cantón en el mapa o búsquelo por su nombre.";
export const OCCUPATION_UNAVAILABLE =
  "La lista de ocupaciones no está disponible en este momento. Puede marcar «No sé» o dejar la pregunta en blanco.";
export const OCCUPATION_SAVED = "Solo se guardará el grupo:";
export const OCCUPATION_SEARCH = {
  loading: "Cargando la lista oficial de ocupaciones…",
  instructions: "Escriba al menos dos letras de su oficio o profesión",
  empty: "Sin resultados. Pruebe otra palabra, por ejemplo una más general, o marque «No sé».",
  more: "Hay más títulos: escriba otra palabra para acotar la lista.",
} as const;
export const DERIVED_V06A_REVIEW = "Sí, por su respuesta anterior";
export const CHANGE_PROVINCE = "Cambiar de provincia";

// Q16 en P-v0.1 (nivel T-b, diseño HER-07 §6.1), pendiente de CP-10 y de revisión jurídica.
// 035: la organización que contrató, aunque el trabajo se haga en las instalaciones de otra.
export const EMPLOYER_PROMPT = "¿Qué empresa, institución u organización le contrató para ese trabajo? (Opcional)";
export const EMPLOYER_NOTE = "Elija a quien le contrató, aunque haga el trabajo en las instalaciones de otra organización.";
// 031 (P-v0.5): según la respuesta local de la guía; sin ella, EMPLOYER_PROMPT.
export const EMPLOYER_PROMPTS: Readonly<Record<Tense, string>> = {
  current: "¿Qué empresa, institución u organización le contrató para ese trabajo? (Opcional)",
  past: "¿Qué empresa, institución u organización le contrató para ese trabajo? (Opcional)",
  neutral: EMPLOYER_PROMPT,
};
export const EMPLOYER_HELP =
  "Búsquela por su nombre o su RUC. La búsqueda se hace en su dispositivo: solo se envían el tipo de organización y su actividad registrada.";
// 029 (ADR-0031): con la referencia interna, la ayuda dice qué se envía y qué se guarda.
export const EMPLOYER_HELP_REFERENCE =
  "Busque su empresa por nombre o RUC. Si la selecciona, su respuesta quedará asociada a la organización mediante un código interno protegido.";
// 033: detalle en «Más ayuda». El código es un HMAC: un cálculo de un solo sentido, no un cifrado.
export const EMPLOYER_MORE_HELP_REFERENCE = [
  "La búsqueda se hace en su dispositivo: lo que escribe y los resultados no se envían.",
  "Si confirma una organización, su RUC se transmite a THEMIS junto con su tipo y su actividad registrada.",
  "Con ese RUC y una clave secreta, THEMIS calcula un código interno (HMAC). Es un cálculo de un solo sentido, no un cifrado que se pueda descifrar: con el código no se obtiene el RUC.",
  "Con sus respuestas se guardan ese código, el tipo y la actividad de la organización. THEMIS no guarda el RUC ni el nombre, ni junto a sus respuestas ni en otro lugar de la base científica.",
  "Solo quien custodia la clave podría comprobar a qué organización corresponde un código.",
].join("\n");
export const EMPLOYER_TYPE_PROMPT = "¿Qué tipo de organización es? (Opcional)";

// ADR-0030 (028): fuente del listado en la hoja S1, según la instantánea que fija la campaña. Se
// sustituye en la casilla «{fuente del listado}» (053: sin marcadores pendientes; la frase
// completa evita «de el»).
export const LIST_SOURCE = {
  h11: "del Catastro RUC del Servicio de Rentas Internas (SRI), publicado como datos abiertos",
  synthetic: "de un listado sintético de prueba",
} as const;
export const LIST_SOURCE_MARKER = "{fuente del listado}";
export const H11_ATTRIBUTION =
  "Fuente del listado: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0.";

// Entrada y elegibilidad (cuestionario §1).
export const F1_PROMPT = "¿Tiene 18 años o más?";
export const F1_OPTIONS: readonly Option[] = [
  { code: "yes", label: "Sí" },
  { code: "no", label: "No" },
  { code: PNR, label: "Prefiero no responder" },
];
export const F2_PROMPT =
  "En los últimos 12 meses, ¿trabajó en Ecuador para otra persona, empresa, institución u organización a cambio de un pago acordado?";
export const F2_OPTIONS: readonly Option[] = [
  { code: "yes", label: "Sí" },
  { code: "no", label: "No" },
  { code: NS, label: "No sé" },
  { code: PNR, label: "Prefiero no responder" },
];
// Define la elegibilidad: se pliega en «Qué cuenta», pero si CP-10 muestra errores, se deja visible.
export const F2_HELP = [
  "Cuenta: un trabajo que ya terminó; un trabajo en el sector público; trabajo pagado en un hogar; una práctica o pasantía pagada; un trabajo por su cuenta si hay una parte principal que le contrató (no hace falta decir quién). También cuenta aunque todavía le deban un pago acordado.",
  "No cuenta: trabajo hecho solo fuera de Ecuador, voluntariado, ayuda familiar sin pago ni prácticas sin pago.",
  "Si hizo parte del trabajo fuera de Ecuador, cuente solo la parte hecha en Ecuador en los últimos 12 meses.",
].join("\n");

// Guía para elegir un trabajo (PP-01: horas, el más reciente, el que empezó primero, el primero
// recordado; no cambia).
export const GUIDE_TITLE = "Elija un solo trabajo";
export const GUIDE_STEPS: readonly string[] = [
  "Piense en los trabajos que cuentan, hechos en Ecuador en los últimos 12 meses.",
  "Elija el que sumó más horas en esos 12 meses. Puede ser uno que ya terminó.",
  "Si empatan o no sabe cuál sumó más: el que trabajó más recientemente. Si siguen empatados: el que empezó primero. Si aún no puede decidir: el primero que recordó.",
  "Responda todo pensando en ese trabajo. No escriba nombres ni datos de sus otros trabajos.",
];
export const GUIDE_HELP = [
  "Cómo estimar las horas: horas de una semana normal por semanas trabajadas. Si hubo épocas distintas, calcúlelas por separado y súmelas. No cuente horas fuera de Ecuador ni de antes de esos 12 meses.",
  "Quién es quién. Quien le emplea: la parte con la que usted tiene el vínculo de empleo. Quien le contrata: la parte con la que acordó hacer el trabajo; puede ser quien le emplea, un cliente o una empresa intermediaria. El lugar de trabajo: donde usted hizo el trabajo, aunque sea de otra organización.",
  "Si una empresa le envió a trabajar a otro lugar: para el lugar y la actividad, piense en ese lugar. Para el contrato, el horario, el pago y la afiliación, piense en el acuerdo con quien le contrató. En el horario importa si lo fijó esa parte, aunque se lo comunicara otra. Por ejemplo, si una empresa de limpieza le contrató para trabajar en un hospital, la actividad es salud; las facturas, el horario, el pago y la afiliación son los del acuerdo con la empresa de limpieza.",
].join("\n");

// Hoja de información por capas (026). 053: versión P-v1.0, la de THM-CONSENT-S1-v1.0, sin
// marcadores pendientes (docs/R1-OPENING.md §3). Los plazos de retiro y conservación son los que
// mantiene el responsable (D-4), sujetos a la consulta jurídica: si cambian, versión nueva.
// Las entradas con `s1` solo se muestran con el ítem de organización.
export const CONSENT_TITLE = "Estudio sobre condiciones de trabajo en Ecuador";

export interface ConsentPart {
  readonly title: string;
  readonly text: string;
  readonly s1?: true;
  /** 029 (ADR-0031): solo se muestra cuando se guarda la referencia interna de la organización. */
  readonly reference?: true;
  /** 029: texto que sustituye a `text` cuando se guarda la referencia interna. */
  readonly withReference?: string;
  /** 030: solo se muestra con S1 v0.3 (RC1). */
  readonly rc1?: true;
  /** 030: texto que sustituye a `text` con S1 v0.3. */
  readonly withRc1?: string;
}

export const CONSENT_SUMMARY: readonly ConsentPart[] = [
  { title: "Qué es.", text: "Un estudio de investigación independiente del Ing. Jorge Andrés Urgilés sobre condiciones de trabajo en Ecuador. No es un sistema oficial del Gobierno, del IESS ni de ninguna universidad. No es un trámite, una inspección ni una denuncia, y no revisa su caso." },
  { title: "Qué le preguntamos.", text: "Sobre un solo trabajo de los últimos 12 meses: contrato, horario, tiempo, afiliación al IESS, pagos y vacaciones pagadas. Las respuestas son categorías, como un rango de pago, no montos exactos.",
    withRc1: "Sobre un solo trabajo de los últimos 12 meses: lugar, ocupación, contrato, horario, tiempo, afiliación al IESS, pagos, vacaciones, décimos y utilidades. Las respuestas son categorías, como un rango de pago, no montos exactos." },
  { title: "Cuánto tarda.", text: "Entre 5 y 10 minutos, según sus respuestas." },
  { title: "Es voluntario.", text: "Puede saltar cualquier pregunta o salir. Solo se guarda si usted confirma el envío." },
  { title: "La organización.", s1: true, text: "Si quiere, puede buscarla en una lista. La búsqueda se hace en su teléfono o computadora: lo que escribe y el nombre que elige no se envían. Solo se envían dos datos de la lista: el tipo de organización (por ejemplo, empresa privada o entidad pública) y su actividad registrada (por ejemplo, comercio o salud).",
    withReference: "Si quiere, puede buscarla en una lista. La búsqueda se hace en su teléfono o computadora: lo que escribe no se envía. Si confirma una organización, THEMIS guarda su tipo, su actividad registrada y un código interno protegido de esa organización, calculado a partir del RUC con una clave secreta; nunca guarda su nombre ni su RUC. El código permite estudiar juntas las respuestas sobre una misma organización." },
  // 033 (P-v0.6): uso futuro en indicadores y clasificaciones de organizaciones (decisión del responsable).
  { title: "Uso futuro.", s1: true, reference: true, text: "Más adelante, las respuestas podrán usarse para elaborar indicadores y clasificaciones de organizaciones basados en lo que cuenten muchas personas. Nada de eso se publicará sin una validación metodológica, ética, jurídica y de privacidad, ni de forma que permita reconocer a quienes participan." },
  { title: "Datos móviles.", s1: true, text: "La lista de organizaciones ocupa unos 29 MB y se descarga completa en su dispositivo cuando el cuestionario se acerca a esa pregunta, aunque no la use. Si su plan de datos es limitado, conviene usar wifi." },
  { title: "Riesgo.", text: "Al combinar sus respuestas, alguien que conozca su situación podría reconocerla. No podemos garantizar el anonimato." },
  { title: "Retiro.", text: "Al enviar recibirá un código para pedir que se borre su respuesta, hasta 30 días después del cierre de la recopilación." },
];

export const CONSENT_SECTIONS: readonly { readonly heading: string; readonly parts: readonly ConsentPart[] }[] = [
  { heading: "Para qué es el estudio", parts: [
    { title: "", text: "El estudio busca describir lo que cuentan las personas que participan sobre su trabajo. Sus respuestas ayudarían a entender esas experiencias dentro del grupo que participe. No investiga su caso, no comprueba su afiliación, no ofrece asesoría y no saca conclusiones jurídicas sobre personas. Dar su consentimiento no significa que vaya a recibir una evaluación de su caso." },
  ] },
  { heading: "Cómo es la participación", parts: [
    { title: "", text: "Antes de empezar, confirmaremos que tiene 18 años o más y que en los últimos 12 meses trabajó en Ecuador para otra parte a cambio de un pago acordado. Si es así, le pediremos que piense en un solo trabajo." },
    { title: "", text: "Puede dejar preguntas sin responder, elegir «Prefiero no responder» donde aparezca o salir. Para enviar tendrá que confirmarlo. Si confirma y el envío se acepta, se guardará aunque haya dejado algunas o todas las preguntas sin responder. Si sale antes de confirmar, no se guarda ninguna respuesta." },
    { title: "", text: "Algunos pasos, como aceptar, no aceptar o no cumplir un requisito, pueden contarse en conjunto, sin unirlos a sus respuestas." },
  ] },
  { heading: "Qué datos se envían y cuáles no", parts: [
    { title: "Se envían:", text: "sus respuestas, en categorías. La provincia y el cantón son opcionales." },
    { title: "Sobre su ocupación (opcional):", rc1: true, text: "la busca en la clasificación oficial CIUO 08 del INEC, que se descarga en su dispositivo. Solo se envía el grupo amplio del título que elige (por ejemplo, «Profesionales de la salud»); no se envían el título ni lo que escribe al buscar. El mapa de provincias y cantones también funciona en su dispositivo y no usa su ubicación." },
    { title: "Sobre la organización para la que trabaja (opcional):", s1: true, text: "puede buscarla por su nombre o su identificador en una lista que se descarga completa y es igual para todas las personas. La búsqueda se hace en su dispositivo. Lo que escribe, los resultados y el nombre o el identificador que elige no se envían a THEMIS. Si confirma una organización de la lista, se envían solo su tipo y su actividad registrada, tal como figuran en la lista. Son datos {fuente del listado}, no una comprobación sobre usted. En lugar de buscarla, puede decir que trabaja para una persona particular, que no la encuentra, que no sabe quién es, que prefiere no decir cuál es o que prefiere no responder. Si no la identifica, puede indicar el tipo de organización si quiere.",
      withReference: "puede buscarla por su nombre o su RUC en una lista que se descarga completa y es igual para todas las personas. La búsqueda se hace en su dispositivo: lo que escribe y los resultados no se envían a THEMIS. Si confirma una organización de la lista, se envían su tipo, su actividad registrada y su RUC. THEMIS comprueba que el RUC pertenece a la lista y calcula de inmediato con él y con una clave secreta un código interno (HMAC). Es un cálculo de un solo sentido, no un cifrado que se pueda descifrar: con el código no se obtiene el RUC. THEMIS no guarda ni el RUC ni el nombre. La misma organización tiene siempre el mismo código, de modo que se puedan estudiar juntas las respuestas sobre ella. Son datos {fuente del listado}, no una comprobación sobre usted. En lugar de buscarla, puede decir que trabaja para una persona particular, que no la encuentra, que no sabe quién es, que prefiere no decir cuál es o que prefiere no responder: en esos casos no se guarda ningún código. Si no la identifica, puede indicar el tipo de organización si quiere." },
    { title: "No le pedimos", text: "su nombre ni el de otras personas, ni cédula, dirección, teléfono, correo o documentos. Tampoco le pedimos que escriba el nombre de un lugar de trabajo para enviarlo." },
  ] },
  { heading: "Riesgos", parts: [
    { title: "", text: "Al combinar varios datos, alguien que conozca su situación podría reconocerla o deducir algo sobre usted. Eso podría causarle incomodidad o temor a consecuencias en el trabajo." },
    { title: "", s1: true, text: "El tipo y la actividad de la organización, junto con la provincia o el cantón, pueden hacer más reconocible una respuesta, sobre todo si hay pocas organizaciones así en su zona." },
    { title: "", rc1: true, text: "La ocupación, junto con la organización y el lugar, también puede hacer más reconocible una respuesta. Por eso solo se guarda su grupo amplio y la pregunta es opcional." },
    { title: "", s1: true, reference: true, text: "Con el código interno, las respuestas de varias personas sobre una misma organización pueden estudiarse juntas. Si participan muy pocas personas de una organización, sería más fácil reconocerlas: por eso no se publicarán resultados por organización sin controles de privacidad aprobados." },
    { title: "", text: "Si trabaja a distancia, la provincia donde trabaja podría coincidir con la de su vivienda. Para reducir el riesgo, puede dejar en blanco cualquiera de esas preguntas. No podemos garantizar el anonimato." },
  ] },
  { heading: "Uso y acceso", parts: [
    { title: "", text: "El uso previsto es la investigación científica. Solo el investigador responsable (Ing. Jorge Andrés Urgilés) puede ver las respuestas individuales. Los resultados se analizan en conjunto. Publicar datos agrupados necesitará una autorización específica y controles para proteger a los grupos pequeños." },
    { title: "", s1: true, reference: true, text: "El código interno de la organización se guarda aparte de sus respuestas y ninguna cuenta de análisis puede leerlo. Saber a qué organización corresponde exige la clave secreta, que custodia solo el investigador responsable. Los indicadores y las clasificaciones de organizaciones son un objetivo futuro del estudio: no se publicará ninguno sin una validación metodológica, ética, jurídica y de privacidad aprobada, ni con grupos tan pequeños que permitan reconocer a alguien." },
  ] },
  { heading: "Quién trata los datos, cómo y por cuánto tiempo", parts: [
    { title: "Quién es responsable y cómo contactarle:", text: "El responsable del tratamiento de los datos es el Ing. Jorge Andrés Urgilés, investigador independiente, a título personal. Para preguntas o para ejercer sus derechos sobre sus datos, escriba a themis@jorgeandres.dev." },
    { title: "Cómo se tratan:", text: "Sus respuestas se tratan con su consentimiento y solo para esta investigación. Viajan por una conexión protegida (HTTPS) y se guardan en un servidor de Microsoft Azure en Estados Unidos que administra solo el responsable; Microsoft presta la infraestructura y no usa las respuestas. Las copias de seguridad se guardan con cifrado. Las respuestas no se venden ni se ceden a terceros. Como no llevan su nombre, para borrarlas se usa el código de retiro." },
    { title: "Cuánto tiempo se conservan:", text: "Las respuestas, hasta 5 años después de la primera publicación de resultados, para que puedan verificarse; después se eliminan. Las copias de seguridad, hasta 30 días más. Los registros técnicos del servidor no contienen su dirección IP ni sus respuestas y se borran a los 30 días." },
  ] },
  { heading: "Cómo retirar su respuesta", parts: [
    { title: "", text: "Si envía su respuesta y el envío se acepta, recibirá un código aleatorio para que lo guarde usted. Ese código permite encontrar su respuesta: si otra persona lo consigue, podría interferir con su retiro, así que guárdelo en privado." },
    { title: "", text: "Para pedir el retiro, escriba ese código en la página «Retirar mis respuestas» (themis.jorgeandres.dev/research/retiro) hasta 30 días después del cierre de la recopilación; la fecha exacta se publicará en esa página al cerrar. Antes de ese límite, si el código es válido, se eliminarán su respuesta y los datos no agrupados que salieron de ella. Si alguna vez hubiera que restaurar una copia de seguridad anterior, su respuesta se vuelve a borrar antes de reabrir el servicio." },
    { title: "", text: "Si pierde el código, no hay forma de recuperarlo por su nombre. Después de ese límite, la respuesta forma parte del conjunto congelado para el análisis y ya no es posible retirarla, y los resultados agrupados ya publicados no se vuelven a calcular. Si tiene preguntas sobre sus derechos, escriba a themis@jorgeandres.dev." },
  ] },
];
// MNE-11 (024-E.8): D-19 aceptada solo para el entorno sintético con código de retiro, variante A.
export const WITHDRAWAL_VARIANT = "A";
export const C1_PROMPT = "Leí o escuché la información. ¿Acepta participar en este estudio?";
export const C1_OPTIONS: readonly Option[] = [
  { code: "accept", label: "Acepto participar" },
  { code: "decline", label: "No acepto participar" },
];

// Textos de salida, confirmación y cierre (consentimiento §2).
export const MESSAGES = {
  declined: "Gracias por leer la información. No tiene que explicar su decisión.",
  filtered: "Para continuar necesitamos confirmar esos requisitos. Gracias por su interés.",
  exitQuestion: "¿Desea salir sin enviar? No se guardará una respuesta.",
  // Texto propio del prototipo (el consentimiento §2 no fija el mensaje posterior a la salida).
  exited: "Salió sin enviar. No se guardó ninguna respuesta.",
  confirmQuestion:
    "Si se acepta el envío, quedará guardado aunque haya dejado algunas o todas las preguntas sobre el trabajo sin responder. ¿Quiere enviar ahora?",
  rejected: "Su envío no se guardó. Puede deberse a un problema temporal o a que el estudio ya no recibe respuestas. Puede intentarlo más tarde.",
  uncertain: "No pudimos confirmar si su envío quedó guardado.",
  // Variante A (consentimiento §2): el código se muestra una sola vez, solo si este envío
  // guardó la respuesta.
  admitted: "Gracias por participar. Recibimos sus respuestas.",
  withdrawalCode:
    "Guárdelo en privado. Puede usarlo en la página «Retirar mis respuestas» hasta 30 días después del cierre de la recopilación. Si tiene dudas, escriba a themis@jorgeandres.dev.",
  // ADR-0027 D27-03 (propuesto): el reintento recupera el código mientras siga registrado.
  // Textos propios del prototipo, sin revisión jurídica ni ética (consentimiento §2 pendiente).
  withdrawalCodeShownBefore: "Su respuesta ya estaba registrada. El código de retiro ya no está disponible.",
  // ADR-0027 D27-04 (propuesto): comprobación de un envío anterior tras recargar la página.
  pendingCheck:
    "En esta pestaña hay un envío anterior cuyo resultado no se pudo confirmar. Antes de responder de nuevo, compruebe si quedó guardado.",
  pendingSharedDevice:
    "Si usa un dispositivo compartido, cierre esta pestaña al terminar: mientras siga abierta, otra persona que use el dispositivo podría comprobar si su envío quedó guardado.",
  pendingStored: "Su envío anterior quedó guardado. No hace falta responder de nuevo.",
  // 024-F.24 RV-02: «no encontrado» no prueba que un envío en curso no vaya a guardarse.
  pendingNotStored:
    "No encontramos su envío anterior. Si todavía estaba en curso, podría guardarse en unos minutos: puede comprobarlo de nuevo. Si responde de nuevo, se usará la misma clave de envío, así que sus respuestas no se guardarán dos veces. Sus respuestas anteriores no se conservaron en este dispositivo.",
  // 024-F.24 RV-03: la comprobación sigue disponible aunque la campaña no admita respuestas.
  pendingClosed: "El cuestionario no admite respuestas nuevas en este momento, pero puede comprobar su envío anterior.",
  pendingUncertain: "No pudimos comprobar su envío anterior. Puede intentarlo de nuevo en unos minutos.",
  // F29-A02 (024-F.30): texto propio del prototipo, sin revisión jurídica ni ética.
  pendingExpired:
    "Pasaron más de 30 minutos y la clave de su envío anterior se borró de esta pestaña, como estaba previsto. Ya no se puede comprobar desde aquí si quedó guardado.",
  withdrawalReceived:
    "Solicitud recibida. Si el código es válido y la respuesta aún existe, se eliminará antes del próximo congelamiento. Por privacidad, esta página no indica si el código existe.",
  withdrawalMalformed: "El código no tiene el formato esperado. Revise que lo copió completo.",
  withdrawalBusy: "El servicio está ocupado. Intente de nuevo más tarde.",
  withdrawalUncertain: "No pudimos confirmar la solicitud. Puede repetirla con el mismo código.",
} as const;
