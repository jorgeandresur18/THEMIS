// Búsqueda local de los combobox del prototipo. Solo ayuda a encontrar una opción ya existente:
// la consulta nunca se guarda ni se envía, y no crea códigos ni texto libre.

export interface SearchOption {
  readonly code: string;
  readonly label: string;
  /** Términos equivalentes de búsqueda; no se muestran como respuesta ni se envían. */
  readonly terms?: readonly string[];
  /** 030: línea secundaria que se muestra en la lista (por ejemplo, el grupo de una ocupación). */
  readonly detail?: string;
}

/** Minúsculas, sin tildes ni signos, con espacios simples. */
export function normalize(text: string): string {
  return text
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
}

/**
 * Filtra conservando solo las opciones que contienen todas las palabras de la consulta (en la
 * etiqueta o en sus términos equivalentes). Orden: coincidencia al inicio de la etiqueta, al
 * inicio de una palabra de la etiqueta, dentro de la etiqueta y, por último, por equivalencia.
 * A igual puntuación se conserva el orden del instrumento.
 */
export function filterOptions<T extends SearchOption>(options: readonly T[], query: string): T[] {
  const q = normalize(query);
  if (!q) return [...options];
  const tokens = q.split(" ");
  const scored: { option: T; score: number; index: number }[] = [];
  options.forEach((option, index) => {
    const label = normalize(option.label);
    const words = label.split(" ");
    const terms = (option.terms ?? []).map(normalize);
    let score = 0;
    for (const token of tokens) {
      let s: number;
      if (words.some((w) => w.startsWith(token))) s = 1;
      else if (label.includes(token)) s = 2;
      else if (terms.some((t) => t.split(" ").some((w) => w.startsWith(token)))) s = 3;
      else return;
      score = Math.max(score, s);
    }
    if (label.startsWith(q)) score = 0;
    scored.push({ option, score, index });
  });
  return scored.sort((a, b) => a.score - b.score || a.index - b.index).map((s) => s.option);
}

/**
 * Términos equivalentes para buscar los grupos de actividad de Q4 (V03). Se derivan de las
 * secciones CIIU 4.1 de cada grupo (diccionario §11.2) y excluyen palabras ambiguas entre grupos
 * (por ejemplo «almacén», «bodega», «limpieza» o «alimentos»). Son una ayuda de búsqueda del
 * prototipo, PENDIENTE DE REVISIÓN METODOLÓGICA: no clasifican a nadie, no alteran los códigos
 * y la persona elige siempre la opción visible. 030 (B-7): se añadieron solo términos que aparecen en
 * las descripciones oficiales del CIIU 4.1 V2 de un único grupo (scripts/research/ciiu_check.py) y
 * se retiraron los que nombraban oficios («abogados», «niñera»), que no son actividades del lugar.
 */
export const ACTIVITY_SEARCH_TERMS: Readonly<Record<string, readonly string[]>> = {
  act_g01: ["ganadería", "cultivo", "finca", "hacienda", "bananera", "florícola", "camaronera", "acuicultura", "silvicultura", "campo", "cría de animales", "vivero"],
  act_g02: ["minería", "petróleo", "cantera", "fábrica", "industria", "manufactura", "planta industrial", "textil", "electricidad", "agua potable", "basura", "reciclaje", "aserrado", "imprenta", "metalúrgica", "curtido", "molienda"],
  act_g03: ["obra", "edificación", "albañilería", "vivienda en construcción", "construcción de edificios", "instalaciones eléctricas", "obras de ingeniería civil", "preparación del terreno"],
  act_g04: ["tienda", "supermercado", "venta", "mercado", "taller mecánico", "mecánica", "distribuidora", "vehículos", "venta al por mayor", "puestos de venta"],
  act_g05: ["bus", "taxi", "camión", "logística", "mensajería", "courier", "telecomunicaciones", "software", "informática", "radio", "televisión", "periódico", "programación informática"],
  act_g06: ["hotel", "hostal", "restaurante", "comida", "cafetería", "catering", "hostería", "suministro de comidas"],
  act_g07: ["banco", "cooperativa de ahorro", "seguros", "inmobiliaria", "actividades jurídicas", "contabilidad", "consultora", "ingeniería", "publicidad", "call center", "financiera", "auditoría", "arquitectura", "agencias de viajes", "seguridad privada", "bienes raíces"],
  act_g08: ["municipio", "ministerio", "gobierno", "prefectura", "policía", "militar", "fuerzas armadas", "relaciones exteriores"],
  act_g09: ["escuela", "colegio", "universidad", "instituto", "academia", "docencia"],
  act_g10: ["hospital", "clínica", "centro de salud", "consultorio médico", "laboratorio clínico", "asilo", "cuidado de adultos mayores", "asistencia social", "guardería", "atención de la salud"],
  act_g11: ["trabajo doméstico", "servicio doméstico", "casa particular", "personal doméstico"],
  act_g12: ["deporte", "gimnasio", "museo", "peluquería", "salón de belleza", "lavandería", "embajada", "organismo internacional", "juegos de azar", "funeraria", "sindicatos", "asociaciones", "parques de atracciones", "tratamientos de belleza"],
};

/**
 * Qué hace Intro en un combobox: elegir la opción activa, o nada. En un buscador externo
 * (selector de organización, R10B-03) Intro nunca llega al formulario, porque enviaría la
 * pregunta sin que la persona lo pida y descartaría la búsqueda. En las listas cerradas de S0
 * se conserva el comportamiento anterior: sin opción activa, Intro equivale a «Continuar».
 */
export function enterAction(open: boolean, active: number, count: number, external: boolean): "choose" | "block" | "pass" {
  if (open && active >= 0 && active < count) return "choose";
  return external ? "block" : "pass";
}