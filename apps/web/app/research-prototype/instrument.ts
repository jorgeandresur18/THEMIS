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
  | "Q11a" | "Q11b" | "Q11c" | "Q12" | "Q13" | "Q14" | "Q15.01";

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
  readonly help?: string;
}

const yesNo = { yes: "Sí", no: "No" } as const;

function item(
  id: ItemId,
  variable: string,
  states: string,
  period: Period,
  prompt: string,
  labels: Record<string, string>,
  extra: Partial<Pick<Item, "naLabel" | "help" | "territorial" | "multi" | "codes">> = {},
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
    help: extra.help,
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

// Orden del instrumento (cuestionario §6).
export const ITEMS: readonly Item[] = [
  item("Q1", "V17", "PNR OM AB", "L",
    "En ese trabajo, ¿en qué tipo de lugar trabajó la mayor parte del tiempo?", {
      fixed_site: "De forma presencial, en un mismo lugar de trabajo",
      remote: "A distancia o en teletrabajo",
      itinerant: "De forma presencial, desplazándome entre lugares como parte del trabajo",
      no_fixed_site: "De forma presencial, sin un lugar habitual y sin recorrer lugares como parte del trabajo",
    }, {
      help: "Si combina formas, elija la de mayor tiempo; si empatan y se distinguen, la más reciente entre ellas; si no puede decidir, deje la pregunta en blanco.",
    }),
  item("Q2", "V02", "NS PNR OM AB SE", "L",
    "Si desea indicarlo, ¿en qué provincia hizo ese trabajo la mayor parte del tiempo?", {
      [MULTI_PROVINCE]: "Varias provincias",
      [SPECIAL_OR_UNDETERMINED]: "Zona especial o sin provincia definida",
    }, { territorial: true }),
  item("Q3", "V16", "NS PNR OM AB SE", "L",
    "Si desea indicarlo, ¿en qué cantón estaba ese lugar fijo de trabajo?", {}, {
      territorial: true,
      codes: [],
      help: "Si conoce el nombre de una ciudad que es cabecera cantonal, puede usarlo para encontrar su cantón.",
    }),
  item("Q4", "V03", "NS PNR OM AB", "H",
    "¿A qué se dedicaba principalmente el lugar donde hacía ese trabajo?", { ...ACTIVITY_LABELS }, {
      help: "Si hizo ese trabajo en varios lugares, piense en el lugar de Ecuador donde pasó más horas de ese trabajo en los últimos 12 meses. Si hay un empate, elija el último lugar donde trabajó entre los empatados. Si ese lugar tenía varias actividades, elija a qué se dedicaba principalmente el lugar, aunque usted hiciera otra tarea. Si no puede distinguir el lugar o su actividad principal, puede marcar “No sé”.",
    }),
  item("Q5", "V04", "NS PNR OM AB", "H",
    "¿Cómo describiría el acuerdo con el que hacía ese trabajo la mayor parte del tiempo?", {
      paid_internship: "Práctica o pasantía pagada",
      dependent_contract: "Me contrataron como empleado o empleada",
      invoiced_services: "Acordé prestar servicios con factura",
      verbal_agreement: "Solo un acuerdo de palabra, si ninguna de las anteriores describe mi acuerdo",
      other: "Otro tipo de acuerdo",
    }),
  item("Q6", "V10", "NS PNR OM AB", "H",
    "En ese trabajo, ¿usted le entregaba facturas por su trabajo a quien le contrató?", { ...yesNo }),
  item("Q7", "V11", "NS PNR OM AB", "H",
    "En ese trabajo, ¿quien le contrató decidía su horario, directamente o mediante alguien que se lo comunicaba por su cuenta?", {
      yes: "Sí, decidía el horario",
      partial: "En parte: esa parte fijaba algunos horarios y yo decidía los demás",
      no: "No, esa parte no fijaba el horario",
    }),
  item("Q8", "V07", "NS PNR OM AB", "T",
    "Desde que empezó ese trabajo hasta hoy, si sigue, o hasta que terminó, ¿cuánto duró en total?", {
      b1: "Menos de 6 meses",
      b2: "De 6 a 12 meses, incluidos",
      b3: "Más de 12 meses y hasta 3 años",
      b4: "Más de 3 y hasta 5 años",
      b5: "Más de 5 años",
    }),
  item("Q9", "V08", "NS PNR OM AB", "H",
    "En ese trabajo, ¿cuántas horas trabajaba normalmente en una semana?", {
      h_lt20: "Menos de 20",
      h20_39: "Desde 20 y menos de 40",
      h40: "Exactamente 40",
      h41_48: "Más de 40 y hasta 48",
      h_gt48: "Más de 48",
      variable: "Variaba tanto que no había una semana habitual",
    }),
  item("Q10", "V05", "NS PNR OM AB", "U",
    "Por ese trabajo, ¿está afiliado o afiliada al IESS si todavía sigue allí, o lo estaba justo al terminar si ese trabajo ya terminó?", { ...yesNo }, {
      help: "No cuente una afiliación por otro trabajo, por cuenta propia o como familiar si no era por este trabajo.",
    }),
  item("Q11a", "V06a", "NS PNR OM AB", "T",
    "Desde que empezó ese trabajo, ¿estuvo afiliado o afiliada al IESS por ese trabajo en algún momento?", { ...yesNo }),
  item("Q11b", "V06b", "NS PNR OM AB SE", "T",
    "¿La primera afiliación al IESS por ese trabajo empezó desde que comenzó a trabajar o después?", {
      from_start: "Desde que empecé ese trabajo",
      after_start: "Después de empezar ese trabajo",
    }),
  item("Q11c", "V06c", "NS PNR OM AB SE", "T",
    "Después de empezar a estar afiliado o afiliada por ese trabajo, ¿hubo algún tiempo en que siguió trabajando allí pero dejó de estar afiliado o afiliada?", { ...yesNo }, {
      help: "Marque Sí si dejó de estar afiliado mientras seguía en ese trabajo, aunque no volviera a estar afiliado por ese trabajo. No cuente un cambio que ocurrió solo después de terminarlo.",
    }),
  item("Q12", "V09", "NS PNR OM AB", "H",
    "En un mes habitual de ese trabajo, ¿en qué rango estaba su pago antes de descuentos?", {
      p1: "Menos de USD 482",
      p2: "Desde USD 482 y menos de USD 723",
      p3: "Desde USD 723 y menos de USD 964",
      p4: "Desde USD 964 y menos de USD 1 446",
      p5: "USD 1 446 o más",
    }, {
      help: "Cuente lo que normalmente ganaba en ese trabajo antes de que le resten aportes, impuestos u otros descuentos. Incluya la parte regular del pago por su trabajo, aunque cambie algo de un mes a otro. No sume lo de otros trabajos, devoluciones de gastos ni pagos extraordinarios como liquidaciones, décimos o utilidades. Si le pagaban por semana, por quincena o por tarea, piense en el total equivalente a un mes habitual: dos quincenas, unas cuatro semanas y un tercio, o las tareas que normalmente hacía en un mes. Si no puede estimar ese mes o solo recuerda lo que le quedaba después de descuentos, marque “No sé” si lo desea. Marque solo el rango.",
    }),
  item("Q13", "V12", "NS PNR OM AB NA", "W",
    "Piense en los pagos acordados de ese trabajo cuyo plazo venció en los últimos 12 meses. De esos pagos, ¿con qué frecuencia no le pagaron a tiempo?", {
      never: "Nunca",
      occasional: "Algunas veces, menos de la mitad",
      frequent: "La mitad de las veces o más, pero no todas",
      always: "Todas las veces",
    }, {
      naLabel: "No aplica: ningún pago de ese trabajo venció en esos 12 meses",
      help: "Cuente cada pago de ese trabajo cuyo plazo acordado ya pasó dentro de esos 12 meses, incluso si era un solo pago. Un pago no llegó a tiempo si llegó tarde o todavía se lo deben. Si el único pago que venció llegó tarde o se lo deben, marque “Todas las veces”. Si no venció ningún pago, marque “No aplica”. Aunque no haya recibido nada, si sabe que vencieron pagos y todos siguen pendientes, marque “Todas las veces”.",
    }),
  item("Q14", "V13", "NS PNR OM AB", "H",
    "¿Qué descuentos vio en los pagos de ese trabajo? Puede elegir más de uno si corresponde.", {
      ss_contribution: "Aporte al IESS o a la seguridad social",
      other_explained: "Otros descuentos que me explicaron",
      other_unexplained: "Otros descuentos que no me explicaron",
      [V13_EXCLUSIVE]: "Ningún descuento",
    }, {
      multi: true,
      help: "Marque “Ningún descuento” solo si sabe, por los pagos que recibió, que no le descontaron. Si no recibió pagos o no pudo saber si hubo descuentos, puede marcar “No sé” o dejar la pregunta en blanco.",
    }),
  item("Q15.01", "V14_01", "NS PNR OM AB NA", "H",
    "En ese trabajo, ¿las condiciones que le comunicaron o acordaron con usted incluían días de vacaciones en los que seguiría recibiendo su pago?", {
      included: "Sí, incluían vacaciones pagadas",
      not_included: "No, no incluían vacaciones pagadas",
    }, {
      naLabel: "No aplica a mi situación",
      help: "Use “No aplica” solo si sabe que su acuerdo era para entregar una tarea puntual por un precio único y no había períodos de trabajo y descanso a los que referir esta pregunta. El solo hecho de cobrar por tarea, llevar poco tiempo o haber terminado no significa que no aplique. En las demás situaciones, si sabía que el trabajo incluía vacaciones pagadas, marque “Sí” aunque no las haya tomado. Si sabía que no las incluía, marque “No”. Si no sabe si estaban incluidas, marque “No sé”. No cuente feriados, descansos semanales ni dinero recibido al terminar el trabajo como vacaciones pagadas.",
    }),
];

export const ITEM_ORDER: readonly ItemId[] = ITEMS.map((i) => i.id);
export const ITEM_BY_ID: Readonly<Record<ItemId, Item>> = Object.fromEntries(
  ITEMS.map((i) => [i.id, i]),
) as Record<ItemId, Item>;

export const STATE_LABELS: Readonly<Record<string, string>> = {
  [NS]: "No sé",
  [PNR]: "Prefiero no responder",
};

export const PERIOD_REMINDERS: Readonly<Record<Period, string>> = {
  H: "En ese trabajo…",
  L: "En ese trabajo…",
  W: "En esos 12 meses…",
  T: "Desde que empezó…",
  U: "Desde que empezó…",
};

export const PERSISTENT_HELP =
  "Responda solo por el trabajo que eligió. Puede pasar de largo cualquier pregunta. Use “No sé” si no conoce o no recuerda la respuesta, y “Prefiero no responder” si prefiere guardársela, cuando esas opciones aparezcan. No hace falta consultar documentos.";

export const REMOTE_NOTE =
  "Piense en dónde estaba físicamente al trabajar. Si eso le incomoda, puede dejar la pregunta en blanco.";

// Entrada y elegibilidad (cuestionario §1).
export const F1_PROMPT = "¿Tiene 18 años o más?";
export const F1_OPTIONS: readonly Option[] = [
  { code: "yes", label: "Sí" },
  { code: "no", label: "No" },
  { code: PNR, label: "Prefiero no responder" },
];
export const F2_PROMPT =
  "En los últimos 12 meses, ¿hizo en Ecuador algún trabajo para otra persona, empresa, institución u organización a cambio de un pago acordado?";
export const F2_OPTIONS: readonly Option[] = [
  { code: "yes", label: "Sí" },
  { code: "no", label: "No" },
  { code: NS, label: "No sé" },
  { code: PNR, label: "Prefiero no responder" },
];
export const F2_HELP =
  "Cuenta si el trabajo ya terminó, si fue en el sector público, si fue trabajo pagado en un hogar o una práctica o pasantía pagada. Si trabajó por su cuenta, cuente solo un trabajo para el que pueda reconocer a una parte principal que le contrató, sin decir quién es. Si hizo parte del mismo trabajo en Ecuador y parte fuera, cuéntelo solo por la parte hecha en Ecuador en los últimos 12 meses. No cuente trabajo hecho solo fuera de Ecuador, voluntariado, ayuda familiar sin pago ni prácticas sin pago. Un pago acordado que todavía le deben no convierte el trabajo en voluntariado.";

export const GUIDE_PARAGRAPHS: readonly string[] = [
  "Compare solo los trabajos que cuentan según la pregunta anterior y su ayuda, aunque todavía le deban un pago acordado. Elija un solo trabajo: el que sumó más horas trabajadas en Ecuador durante los últimos 12 meses. Puede estimar las horas de una semana habitual y multiplicarlas por las semanas trabajadas; si hubo épocas distintas, piense en ellas por separado. Deje fuera las horas trabajadas fuera de Ecuador o antes de esos 12 meses. Un trabajo que ya terminó puede ser el elegido, aunque ahora tenga otro o no tenga empleo.",
  "Si dos trabajos le dan el mismo total estimado (o no logra distinguir cuál sumó más), elija el que trabajó más recientemente. Si también coinciden, elija el que empezó primero. Si aún no puede distinguirlos, elija el primero que recordó al hacer la lista mental. Quédese con ese mismo trabajo hasta terminar. No anote ni diga nombres ni datos de sus otros trabajos.",
  "Quien le emplea es la parte con la que usted reconoce tener el vínculo de empleo. Quien le contrata es la parte con la que acordó hacer ese trabajo; puede ser quien le emplea, un cliente o una empresa intermediaria. El lugar efectivo de trabajo es donde usted hizo el trabajo, aunque sea de otra organización. Si una empresa le contrató y le envió a trabajar a otro lugar, piense en ese lugar para las preguntas de ubicación y actividad; para contratación, horario, pago y afiliación piense en el mismo trabajo y en el acuerdo con quien le contrató. Para el horario, interesa si lo fijó esa parte, incluso si se lo comunicó a través de otra.",
  "Si una empresa de limpieza le contrató para trabajar en un hospital, para actividad piense en salud; para facturas, horario, pago y afiliación piense en el acuerdo por ese trabajo, no en otro empleo ni en una afiliación ajena a él.",
];

// Hoja de información (consentimiento §1). Los marcadores entre corchetes siguen sin resolver
// (D-19, D-24, D-26, revisión jurídica) y se muestran tal cual: el texto no está aprobado.
export const CONSENT_TITLE = "Estudio sobre condiciones de trabajo en Ecuador";
export const CONSENT_PARAGRAPHS: readonly string[] = [
  "THEMIS es una iniciativa personal de investigación del Ing. Jorge Andrés Urgilés. El estudio busca describir lo que cuentan las personas que aceptan participar sobre su trabajo: contratación, horarios, tiempo en el trabajo, afiliación al IESS, pagos y vacaciones pagadas. Sus respuestas ayudarían a entender esas experiencias dentro del grupo que participe. El estudio no investiga su caso, no comprueba su afiliación, no ofrece asesoría ni emite conclusiones jurídicas individuales. No es un trámite, una inspección ni una denuncia.",
  "Participar es voluntario. Se tarda aproximadamente de 7 a 10 minutos. Antes de empezar, necesitamos confirmar que tiene 18 años o más y que trabajó en Ecuador en los últimos 12 meses para otra parte a cambio de un pago acordado. Si cumple estas condiciones, le pediremos que piense en un solo trabajo. Puede dejar preguntas sin responder, elegir «Prefiero no responder» donde aparezca o salir. Para enviar, tendrá que confirmarlo expresamente. Si confirma y se acepta el envío, se guardará aunque haya dejado algunas o todas las preguntas sobre el trabajo sin responder. Si sale antes de confirmar, no se guardará una respuesta. Los eventos de participación, como aceptar o rechazar o terminar en un filtro, podrán contarse en conjunto, sin unirlos a sus respuestas.",
  "Las respuestas son categorías, como un rango de pago, no el monto exacto. Puede indicar la provincia y, cuando corresponda, el cantón en que trabajaba; ambas preguntas son opcionales. El cuestionario no pide nombres de personas, empresas o lugares de trabajo, cédula, RUC, dirección, teléfono, correo ni documentos. Si trabaja a distancia, la provincia donde trabaja podría coincidir con la de su vivienda. Al combinar varios datos, alguien que conozca su situación podría reconocerla o deducir algo sobre usted. Eso podría causarle incomodidad o temor a consecuencias en el trabajo. No podemos garantizar anonimato.",
  "El uso previsto es investigación científica, con acceso a las respuestas individuales restringido a [persona o función autorizada, D-26]. Los resultados se analizarán en conjunto; una eventual difusión de datos agrupados necesitará autorización específica y controles para proteger a grupos pequeños. Dar su consentimiento no significa que vaya a recibir una evaluación de su caso.",
  "Quién trata los datos y cómo puede contactarle: [responsable del tratamiento, medio de contacto y canal de ejercicio de derechos — D-26]. Cómo se tratarán: [base de licitud, lugar y modalidad de almacenamiento, destinatarios o encargados, transferencias si aplican y derechos — revisión jurídica]. Cuánto tiempo se conservarán: [plazo o criterio para respuestas y respaldos, eliminación, y plazo de registros técnicos si corresponden — D-24/CP-08/CP-17].",
];
// D-19 sigue pendiente. El prototipo muestra la variante B porque la variante A exige el
// código de retiro (K04, MNE-11), que no está autorizado.
// MNE-11 (024-E.8): D-19 aceptada solo para el entorno sintético con código de retiro, variante A
// del consentimiento S0 v0.1 §1 con sus marcadores pendientes (sin aprobación jurídica ni ética).
export const WITHDRAWAL_VARIANT = "A";
export const WITHDRAWAL_PARAGRAPH =
  "Si envía su respuesta y el envío es aceptado, recibirá un código aleatorio para guardarlo usted. Ese código permite encontrar su respuesta; si otra persona lo consigue, podría interferir con su retiro. Guárdelo en privado. Para solicitar el retiro, use [canal aprobado] con ese código hasta [fecha o criterio preciso de congelamiento del conjunto y forma de consultarlo]. Antes de ese límite, si el código es válido, se eliminarán la respuesta y los datos no agrupados que se hayan obtenido de ella; [tratamiento aprobado para respaldos]. Si pierde el código, el cuestionario no ofrece una forma de recuperarlo por nombre. Después del congelamiento se aplica [límite y vía de atención aprobados]; los resultados agrupados ya publicados no se volverán a calcular por este mecanismo. Consulte [canal aprobado] si tiene preguntas sobre sus derechos.";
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
  rejected: "Su envío no se guardó. [Motivo general aprobado, sin copiar respuestas ni datos técnicos]",
  uncertain: "No pudimos confirmar si su envío quedó guardado.",
  // Variante A (consentimiento §2): el código se muestra una sola vez, solo si este envío
  // guardó la respuesta.
  admitted: "Gracias por participar. Recibimos sus respuestas.",
  withdrawalCode:
    "Guárdelo en privado. Puede usarlo en [canal aprobado] hasta [límite anunciado]. Si tiene dudas, consulte [contacto aprobado].",
  // ADR-0027 D27-03 (propuesto): el reintento recupera el código mientras siga registrado.
  // Textos propios del prototipo, sin revisión jurídica ni ética (consentimiento §2 pendiente).
  withdrawalCodeShownBefore: "Su respuesta ya estaba registrada. El código de retiro ya no está disponible.",
  // ADR-0027 D27-04 (propuesto): comprobación de un envío anterior tras recargar la página.
  pendingCheck:
    "En esta pestaña hay un envío anterior cuyo resultado no se pudo confirmar. Antes de responder de nuevo, compruebe si quedó guardado.",
  pendingSharedDevice:
    "Si usa un dispositivo compartido, [advertencia aprobada sobre dispositivos compartidos].",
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
