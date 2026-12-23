# THEMIS — D-26: designaciones y solicitud de revisión jurídica (preparación de R1, 024-F.1 E2)

**Estado:** **documento preparado, sin firmar ni enviar**. No designa a nadie, no da por hecha ninguna revisión y no presume admisible ninguna opción. Lo autorizó el responsable en 024-F.1 E2 como insumo de D-26, que sigue **pendiente** en el [acta de la ERS v0.8](ATHENA-ERS-v0.8-APPROVAL.md). Desbloquea D-24 (conservación) y la decisión de D-19 para uso real.

**Referencias normativas:** la Ley Orgánica de Protección de Datos Personales del Ecuador y su reglamento, y cualquier otra norma aplicable, se citan **pendientes de verificación** por el revisor jurídico. Este documento no interpreta ni cita artículos.

## 1. Designaciones (pendientes)

| N.º | Designación | Persona | Fecha | Firma | Estado |
|---|---|---|---|---|---|
| 26-1 | Responsable del tratamiento del dominio B (investigación) | | | | Pendiente |
| 26-2 | Revisor jurídico independiente, con el alcance de §2 | | | | Pendiente |

**Condiciones de la designación 26-2:**

- sin funciones de operación, análisis ni aprobación en THEMIS;
- declaración de conflictos de interés;
- independencia respecto del responsable documentada por escrito.

## 2. Preguntas al revisor jurídico

Cada respuesta debe ser **escrita, fechada y firmada**. Las preguntas no anticipan la respuesta.

| N.º | Pregunta | Insumo técnico (en el repositorio) |
|---|---|---|
| 26-3 | ¿El corpus del dominio B es un conjunto de datos seudonimizados porque existe el código de retiro, o un conjunto que no permite identificar? ¿Qué consecuencias tiene cada calificación? | [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) §7.8 y §8.1; [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md); [ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) D27-03 (código derivado de la K02 con un secreto del perfil) |
| 26-4 | Base de licitud del tratamiento y contenido mínimo de la información al participante | [Consentimiento S0 v0.1](MNEMOSYNE-CONSENT-S0-v0.1.md), con sus marcadores pendientes |
| 26-5 | ¿Es el proveedor de alojamiento de D-29 un encargado del tratamiento? ¿Qué contrato o condiciones exige? ¿Hay transferencia internacional? | D-29, preferencia preliminar: formulario propio con HTTPS ([E1](R1-PREPARATION-E1.md)); proveedor por definir |
| 26-6 | Procedimiento de atención de derechos compatible con la ausencia de identificación directa: qué puede ofrecerse con el código de retiro y qué no | Variante A del consentimiento; ADR-0026 D11-04; ADR-0027 D27-02 |
| 26-7 | ¿Se exige una evaluación de impacto (CP-18)? Si se exige, ¿con qué contenido? | ADR-0021, ADR-0027 y el [registro de E2](R1-PREPARATION-E2-RECORD.md) |
| 26-8 | Advertencia sobre dispositivos compartidos: durante 30 minutos, la pestaña conserva la K02 de un envío sin confirmar, y quien la use puede consultar el envío y ver el código | ADR-0027 D27-04 |
| 26-9 | Líneas agregadas de seguridad por día (admisiones) combinadas con el orden físico de las filas: ¿hace falta declararlo o reducir la granularidad? | ADR-0027 D27-05; ADR-0021 §6.1 |
| 26-10 | Plazos y criterios de conservación y eliminación (lista de D-24 en [E1 §4.2](R1-PREPARATION-E1.md#42-d-24-conservación-y-eliminación-cp-08-rnf-19-dh4-08)) | Tablas de PP-10 §3.3 |

## 3. Expediente que se entrega al revisor

- Este documento.
- La ERS v0.8 y su acta.
- ADR-0021, ADR-0026 y ADR-0027.
- El consentimiento S0 v0.1 y el protocolo de investigación v0.1.
- Los registros de E0, E1 y E2.
- La propuesta de instrumento sin cantón ([propuesta](MNEMOSYNE-R1-INSTRUMENT-NO-CANTON-PROPOSAL.md)).

Todo procede del repositorio público y es sintético. **No se entregan datos personales ni credenciales.**

## 4. Registro de la respuesta (pendiente)

| N.º | Dictamen | Fecha | Referencia del documento firmado | Consecuencia para THEMIS |
|---|---|---|---|---|
| 26-3 a 26-10 | | | | |

Hasta que esta tabla esté completa y el responsable decida D-26, **D-24, D-19 para uso real y R1 siguen bloqueados**.
