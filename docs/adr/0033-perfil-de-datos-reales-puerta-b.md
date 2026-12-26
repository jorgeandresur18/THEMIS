# ADR-0033: Perfil de datos reales del clúster científico (Puerta B técnica)

- **Estado:** Aceptado (042, 26-12-2026), por decisión expresa del responsable (R-01), que acepta también la arquitectura de la Puerta B preparada en 041. La aceptación **no habilita la recopilación real**: R1 sigue cerrado hasta cumplir las condiciones de [`R1-LAUNCH-CONDITIONS.md`](../R1-LAUNCH-CONDITIONS.md) y recibir la autorización final del responsable.
- **Fecha:** 2026-12-26.
- **Sustituye:** en lo pertinente, la regla de ADR-0021, ADR-0022 y ADR-0027 de que el clúster científico solo admite `themis_research_test` y el modo `synthetic_test`. Esa regla se mantiene íntegra para el perfil sintético.
- **Se mantienen:** ADR-0021 (almacenamiento separado, roles y separación de funciones), ADR-0026 (retiro con código), ADR-0027 (envío robusto y minimización), ADR-0030 (H11 en la campaña S1), ADR-0031 (referencia empresarial y DPA 2026) y ADR-0032 (S1 v0.3 y v0.4).

## Contexto

Hasta 040, el código rechazaba a propósito cualquier dato real: la base científica se llamaba siempre `themis_research_test`, todos los códigos llevaban `SYN-` y `dataset_kind` solo admitía `'synthetic'`. Era la Puerta B cerrada. La condición E13 de R1 pide un perfil de datos reales separado, con su ADR.

El responsable pide en 041 dejarlo listo técnicamente, sin abrir la recopilación real, y con estas condiciones:
- separar las respuestas sintéticas de las reales;
- conservar S1 v0.4 y P-v0.8 sin cambiar las preguntas;
- mantener los mecanismos de privacidad, consentimiento, envío, recuperación y retiro.

## Decisión

| Id | Decisión |
|---|---|
| D33-01 | **Tres perfiles de datos**, uno por clúster y nunca mezclados:<br>- **sintético** (`themis_research_test`, modo `synthetic_test`, códigos `SYN-`): R0/S0, sin cambios;<br>- **verificación real** (`themis_research_realcheck`, modo `real_check`, códigos `THM-CHECK-`): las reglas del perfil real con respuestas **fabricadas**, en un clúster desechable que nunca se promueve ni se restaura en producción;<br>- **real** (`themis_research_real`, modo `real_r1`, códigos `THM-` y nunca `THM-CHECK-`): respuestas reales, solo tras la autorización de R1. |
| D33-02 | **La base fija el perfil una sola vez** (migración `r0010_dataset_profile`), a partir del nombre de la base, en la fila inmutable `ops.dataset_profile`. Todos los procesos comprueban esa fila con su rol (`instrument.dataset_profile()`) además del nombre de la base. Por eso un volcado de otro perfil restaurado con otro nombre se rechaza al arrancar. |
| D33-03 | **En un clúster real, `r0010` impone el perfil en la propia base:**<br>- exige un clúster vacío (nada sintético se reetiqueta);<br>- sustituye la restricción del dominio de códigos por la del perfil;<br>- todas las columnas `dataset_kind` solo admiten `'real'`;<br>- `approval_scope` pasa a `real_verification` o `real_production`;<br>- `response_id` lleva el prefijo del perfil;<br>- el selector solo admite `H11-UED-SEL-*`;<br>- falla si queda alguna restricción sintética.<br>En el clúster sintético solo registra el perfil y la función de lectura. |
| D33-04 | **Los nombres de los algoritmos de huella `SYN-FP-1` y `SYN-FP-2` se conservan en todos los perfiles.** Nombran un procedimiento, no datos, y renombrarlos cambiaría las huellas ancladas sin ningún beneficio. |
| D33-05 | **La K02 conserva su forma pública `SYN-K02-…` en todos los perfiles.** Es un valor aleatorio del navegador del que la base solo guarda el SHA-256; no es un dato ni un código del conjunto. Así el contrato de la API y OpenAPI no cambian. |
| D33-06 | **Códigos de retiro propios:** `THM-RET-…` con la etiqueta de derivación `THM-RET-v1|` en los perfiles reales, y `SYN-RET-…` sin cambios en el sintético. Un código de un perfil nunca es válido en el otro. El contrato no cambia: el código es una cadena libre. |
| D33-07 | **R1 se abre solo con un acta registrada.** En un clúster real:<br>- la función `admission.authorize_real_campaign(campaña, acta)`, reservada a `research_approver`, registra el código del acta del responsable en `admission.real_authorizations`, que es inmutable y queda auditada (`authorize_real_campaign`);<br>- el disparador `require_real_authorization` rechaza el paso de borrador a abierta sin esa fila, aunque el operador y el aprobador hayan pedido y aprobado la apertura. |
| D33-08 | **En un perfil real la base rechaza lo que la recopilación real aún no hace:**<br>- lotes del canal C (`admission.batches`);<br>- instantáneas (`snapshot.snapshots`);<br>- publicaciones (`snapshot.publications`).<br>Usar cualquiera de ellos con datos reales exige una decisión y un ADR propios. Tampoco sirven en un perfil real el análisis, la importación ni `pg_archive`. |
| D33-09 | **Inventario por perfil:**<br>- sintético: el actual;<br>- verificación: el **gemelo `THM-CHECK-INSTR-S1-v0.4`**, con los ítems, opciones y códigos de S1 v0.4 (incluidos los `SYN-V18-*` del libro de códigos), su diccionario, el consentimiento `THM-CHECK-CONSENT-S1-v0.4` (P-v0.8, huella `e04c9577…a406`) y el catálogo `THM-CHECK-CAT-DPA2026`, construido con el mismo archivo DPA de custodia. Tiene su archivo de anclajes;<br>- producción: **vacío hasta B-6**. Con el archivo de anclajes vacío, el manifiesto se rechaza y ningún proceso real arranca: la recopilación real queda cerrada por construcción. |
| D33-10 | **Web: cambio mínimo, sin cambio visual.** Una versión real que reproduce una sintética sigue el mismo recorrido (`baseVersion`). La apertura solo se acepta con el consentimiento que corresponde a esa versión, y el envío lleva la versión y el consentimiento servidos (M01a y M01b). |
| D33-11 | **Despliegue.** `up.sh` admite `THEMIS_PILOT_PROFILE=real_r1`, con proyectos, clúster, secretos y respaldos propios. Se niega a arrancar sin versiones reales congeladas, sin el acta de R1 (`THEMIS_R1_ACT`) o con el otro perfil en marcha, y **nunca abre una campaña**. `backup.sh` respalda la base del perfil y comprueba, antes de una restauración completa, que el perfil del volcado coincide con el de la base de destino. |

## Lo que este ADR no decide

- **No congela el instrumento real (B-6).** Dos decisiones quedan para el congelamiento:
  - los códigos del libro de códigos que contiene la instantánea H11 (`SYN-V18-*` y `SYN-V20-*`): conservarlos o renombrarlos, lo que exige una instantánea nueva;
  - los códigos `THM-` definitivos del instrumento, el consentimiento, el diccionario y el catálogo.

  Se recomienda renombrar los códigos del libro de códigos en la primera instantánea real.
- No autoriza R1, ni datos reales, ni el alojamiento, ni publicar nada.
- No cambia ni las preguntas, ni los textos, ni los umbrales, ni las reglas de validación.

## Consecuencias

- **Positivas:**
  - la separación entre datos sintéticos y reales la impone la base, no solo el código;
  - el perfil real se verifica de extremo a extremo sin datos reales (`scripts/research/check_real_profile.ps1`);
  - la activación de R1 se reduce a congelar las versiones (B-6), registrar sus anclajes y seguir el procedimiento con dos personas y un acta.
- **Negativas:**
  - el dominio SQL conserva su nombre histórico (`instrument.synthetic_code`) también en un clúster real, aunque allí exige `THM-`; renombrarlo obligaría a reescribir todas las migraciones;
  - un clúster existente no puede cambiar de perfil: hay que crear uno nuevo.
- **Riesgo residual:** las validaciones externas de R1 (ética, jurídica, licencias, fase cognitiva y privacidad) siguen pendientes y no las sustituye ningún control técnico.

## Verificación (041)

- `scripts/research/check_real_profile.ps1` sobre PostgreSQL 17, en proyectos desechables nuevos eliminados después:
  - migración, compuerta y arranque del perfil `real_check`;
  - reglas de la base y apertura rechazada sin acta y aceptada con ella;
  - canal A completo por HTTP a través del proxy web con el gemelo, incluidos el retiro con `THM-RET-` y los rechazos de lo sintético;
  - AC-17 y AC-18;
  - rechazo de un volcado de verificación restaurado en `themis_research_test` y en `themis_research_real`.
- Regresión sintética sobre `r0010` con las baterías existentes.
- `apps/api/tests/test_research_dataset_profile.py` y la prueba web `a real twin opens only with its own consent`.

El detalle está en [`R1-PUERTA-B-041.md`](../R1-PUERTA-B-041.md).
