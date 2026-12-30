// 054: aviso complementario LOPDP-1 de la recopilación real (R1), registrado aparte de la hoja
// P-v1.0, que conserva su versión y su huella (TEXT_FINGERPRINT). Completa el derecho a la
// información de la LOPDP (art. 12), en los numerales que la hoja no cubre: 8 (domicilio,
// teléfono y correo del responsable), 11 y 12 (consecuencias de responder o no, y de una respuesta
// inexacta), 14 y 15 (derechos y cómo ejercerlos), 16 (reclamos ante el responsable y la
// Superintendencia de Protección de Datos Personales) y 17 (sin decisiones automatizadas).
// Se muestra con la hoja, antes de aceptar. Cambiar un texto exige una versión nueva y su huella.

export const LOPDP_NOTICE_VERSION = "LOPDP-1";

export const LOPDP_NOTICE: { readonly heading: string; readonly parts: readonly string[] } = {
  heading: "Datos de contacto, derechos y reclamos",
  parts: [
    "Responsable del tratamiento: Ing. Jorge Andrés Urgilés, investigador independiente. Domicilio: Ayacucho 444 y Coronel, Guayaquil, Ecuador. Teléfono: +593 98 231 9607. Correo: themis@jorgeandres.dev.",
    "Sus respuestas se guardan en la base de datos de esta investigación, separada de cualquier otra. No se transfieren ni se comunican a terceros. Microsoft solo presta el servidor, como proveedor de infraestructura.",
    "Participar es voluntario: si no participa o deja preguntas sin responder, no hay ninguna consecuencia para usted. Una respuesta inexacta solo afecta a los resultados estadísticos del estudio. No se toman decisiones automatizadas sobre usted ni se elaboran perfiles de personas.",
    "Puede pedir el acceso a sus datos, su rectificación o actualización, su eliminación, la oposición o la limitación de su tratamiento y su portabilidad, y revocar su consentimiento, escribiendo a themis@jorgeandres.dev. Como las respuestas no llevan su nombre, para encontrar la suya hace falta su código de retiro. Después de la fecha límite de retiro, la respuesta forma parte del conjunto congelado para la investigación científica (LOPDP, art. 18, numeral 10).",
    "Si considera que no se atendió su solicitud, puede presentar su reclamo al responsable, en ese correo, y una denuncia ante la Superintendencia de Protección de Datos Personales (www.spdp.gob.ec).",
  ],
};

export function lopdpPayload(): string {
  return JSON.stringify({ version: LOPDP_NOTICE_VERSION, notice: LOPDP_NOTICE });
}
