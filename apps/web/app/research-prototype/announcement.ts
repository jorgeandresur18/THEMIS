// Región viva persistente del formulario (024-F.1 E0.3; R-H6-4, CP-15). Un lector de pantalla
// anuncia de forma fiable los cambios de una región que ya existía antes del cambio; una región
// que aparece junto con su texto puede no anunciarse. El texto se deriva del estado y nunca
// incluye el código de retiro, para que no se lea en voz alta: solo indica que está en pantalla.
// Sin marcadores pendientes ni datos de la persona. Solo datos sintéticos.

export type AnnouncedPhase =
  | "opening" | "unavailable" | "answering" | "sending" | "admitted" | "rejected" | "uncertain"
  // ADR-0027 D27-04 (propuesto): comprobación de un envío anterior tras recargar.
  | "pending" | "checking" | "not_stored" | "check_uncertain"
  // F29-A02 (024-F.30): la clave pendiente caducó.
  | "expired";

export function announcement(
  phase: AnnouncedPhase,
  options: { readonly code?: boolean; readonly duplicate?: boolean } = {},
): string {
  switch (phase) {
    case "opening":
      return "Preparando el cuestionario.";
    case "unavailable":
      return "El cuestionario no está disponible en este momento. No se guardó ninguna respuesta.";
    case "sending":
      return "Enviando sus respuestas.";
    case "admitted":
      if (options.duplicate) {
        return options.code
          ? "Envío recibido. Su reintento correspondía al mismo envío, que ya estaba guardado. Su código de retiro se muestra en pantalla."
          : "Envío recibido. Su reintento correspondía al mismo envío, que ya estaba guardado.";
      }
      return options.code
        ? "Envío recibido. Su código de retiro se muestra en pantalla: anótelo antes de cerrar la página."
        : "Envío recibido.";
    case "rejected":
      return "Envío no guardado.";
    case "uncertain":
      return "Resultado sin confirmar. No pudimos confirmar si su envío quedó guardado. Puede reintentar el mismo envío.";
    case "pending":
      return "Hay un envío anterior sin confirmar. Puede comprobar si quedó guardado.";
    case "checking":
      return "Comprobando su envío anterior.";
    case "not_stored":
      return "No encontramos su envío anterior. Puede comprobarlo de nuevo en unos minutos.";
    case "check_uncertain":
      return "No pudimos comprobar su envío anterior. Puede intentarlo de nuevo.";
    case "expired":
      return "La clave de su envío anterior caducó y se borró de esta pestaña.";
    case "answering":
      return "";
  }
}
