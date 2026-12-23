# THEMIS — CP-12: separación entre operador y aprobador (preparación de R1, 024-F.1 E2)

**Estado:** **documento preparado, sin designaciones ni firmas**. CP-12 de la Puerta B-R sigue **sin acreditar**. Lo autorizó el responsable en 024-F.1 E2.

**Ambigüedad de nombre:** «CP-12» también designa la verificación formal del manifiesto territorial de MNE-06, que sigue pendiente. Este documento trata solo el criterio de la Puerta B-R.

## 1. Designación (pendiente)

| Función | Persona | Fecha | Firma | Estado |
|---|---|---|---|---|
| Operador (`research_operator`) | | | | Pendiente |
| Aprobador independiente (`research_approver`) | | | | Pendiente |
| Analista (`research_analyst`) | | | | Pendiente |
| Respaldo (`research_backup`) | | | | Pendiente |

**Condiciones:**

- El aprobador no opera, no analiza y no administra la infraestructura del dominio B.
- Ninguna persona tiene más de una función salvo autorización escrita y justificada del responsable. Operador y aprobador nunca coinciden.
- Cada función usa una **cuenta nominal y auditada**, sin cuentas compartidas (B-07, CP-07). Implementarlo es tarea de E6 y está pendiente.
- Cada persona firma una declaración de conflictos de interés.

## 2. Matriz de aprobaciones

| Acto | Lo propone | Lo aprueba | Soporte técnico actual |
|---|---|---|---|
| Apertura de una campaña | Operador | Aprobador | `admission.request_transition` y `approve_transition`, roles separados en la base |
| Pausa por PP-10 (`pause_proposed`) | Operador, con la señal U1 a U8 | Aprobador, que confirma | `admission.pause_campaign`; señales de `themis.research.admission.review` |
| Reanudación tras una pausa | Operador | **Solo el aprobador** | Transición con aprobación |
| Parámetros de PP-10 | Responsable | Aprobador, antes de los datos | [E1 §3](R1-PREPARATION-E1.md#3-propuesta-de-parámetros-de-pp-10); autorizados solo provisionalmente para pruebas sintéticas |
| Exclusión de un bloque (RL-09) | Operador o analista, con el criterio fijado antes de los datos | Aprobador | Sin automatismo: ninguna señal excluye respuestas |
| Congelamiento del instrumento para R1 | Responsable | Aprobador | Pendiente (instrumento no congelado) |
| Instantánea para análisis | Operador | Aprobador | `snapshot.freeze` (operador); la aprobación es procedimental |
| Cada publicación | Analista | Aprobador | `snapshot.record_publication`; dos como máximo por campaña (ADR-0026 D11-10). Cubre también RR-M11-7 |
| Aplicación de retiros | Operador | No requiere aprobación caso a caso; el aprobador revisa el diario | Servicio `research-withdraw` con el diario |

## 3. Desacuerdo o ausencia

- Sin la aprobación expresa **no se abre, no se reanuda, no se excluye y no se publica**. Una pausa sí puede aplicarse sin esperar al aprobador si hay un incidente de seguridad (RNF-23), y se le comunica de inmediato.
- Si el aprobador está ausente más de dos días hábiles, la campaña sigue en su estado actual. Nunca se reanuda por ausencia.
- Un desacuerdo se registra por escrito y lo decide el responsable, con constancia para la revisión ética (D-25).

## 4. Estado

| Elemento | Estado |
|---|---|
| Designaciones y declaraciones | Pendiente |
| Cuentas nominales y auditadas | Pendiente (E6) |
| Matriz de aprobaciones | Propuesta en este documento; pendiente de aprobación |
| CP-12 de la Puerta B-R | **Sin acreditar** |
