# Acta de aceptación del complemento S0 v0.3 y ADR-0022

**024-C.10 · 2026-12-17 · R0/S0 exclusivamente.** El Ing. Jorge Andrés Urgilés acepta el dictamen independiente 024-C.9 y, expresamente, el [complemento metodológico S0 v0.3](MNEMOSYNE-S0-v0.3-COUNTERS-ADDENDUM.md) y el [ADR-0022](adr/0022-armonizacion-contadores-admision.md). Esta acta da vigencia a los textos evaluados, con las precisiones siguientes. Sus rótulos de borrador y propuesta se conservan como parte del [paquete histórico de revisión](HERMES-ADR-0022-REVIEW-PACKAGE.md).

## Integridad

Base `99afb271d372767309b546e282e1e0e787a3ed49`. El [manifiesto de revisión](HERMES-ADR-0022-REVIEW-SHA256.txt), SHA-256 `ed53faee9d5b2e9d1a29ea7c0e0a8ce3e0fdc6a686e0ea2eeeb57c0d5621393a`, coincide con los tres documentos (3/3). El dictamen también verificó ADR-0021, protocolo MNE-05, diccionario MNE-06, complemento S0 v0.2 y los manifiestos de MNE-07 (7/7) y MNE-08 (20/20). Se conservan los documentos cerrados.

## Decisiones y precisiones de 024-C.9

- Queda resuelto **PROP-CNT-02** por el complemento y **PROP-CNT-01** por el complemento y ADR-0022. Se aceptan **AV-06, AV-07, ASIM-B, CNT-16, CNT-17 y la precedencia V-02**. CNT-16 cumple el evento agregado de RL-01 y no es el clic «No acepto» (CNT-03). CNT-17 extiende descriptivamente el inventario de cierres de MNE-05 §12.3 a la terminación anticipada. No existe CNT-18: sin apertura o en pausa no se cuenta, salvo vencimiento en pausa. PROP-CNT-03 sigue pendiente de HER-05.
- **Atribución:** la versión se reconoce dentro de la campaña, incluso en borrador o retirada. La única casilla residual por campaña y código se permite, en HER-04, exclusivamente para rechazos individuales **CNT-07, CNT-09, CNT-11, CNT-12, CNT-16 y CNT-17**. No se conserva, registra, devuelve, imputa ni reasigna el valor desconocido. CNT-06 y los eventos previos al envío quedan fuera; `record_event` con versión no reconocida no incrementa. Esta lista cerrada prevalece sobre la abreviación de §13 del complemento.
- **PCA-01 a PCA-08:** se acepta la sustitución parcial de ADR-0021. ADR-0022 §3 sustituye toda la tabla de §7.4; AC22-01 sustituye la parte matricial de AC-23; 18′, 19′ y 25′ sustituyen las pruebas correspondientes. Se conservan las demás decisiones de ADR-0021. La separación de dominios, roles, respaldos y bitácoras sigue vigente.
- **Precedencia e invariantes:** bajo el mismo bloqueo por campaña y con la hora observada después del bloqueo, prevalecen cierre, vencimiento aplicable y estado/capacidad; después, duplicado, consentimiento e invalidez. Se aceptan I-01 a I-06. `reject_invalid` no recibe respuestas y solo consulta la huella K02; no la inserta. Solo la admisión guarda respuesta y huella e incrementa `C_g`. El invariante de ADR-0021 §7.7 conserva sus condiciones de retiro y purga. Solo las filas 2, 5 y 9 pueden cambiar el estado por estas vías.
- **AC22-01 a AC22-05 y AC22-08:** emparejar SYN-C3-11 y 12 con la vía estructural equivalente; distinguir SYN-C3-22 (versión no reconocida en campaña abierta) de N22-02 (campaña fuera de `open`). Probar también CNT-07 y CNT-12 residuales, unicidad bajo concurrencia y ausencia de parámetros rechazados en registros incluso ante errores de validación o de base.
- **AC22-06:** comparar admisiones equivalentes con tiempos y estado controlados, con y sin rechazos intercalados. Se conservan `C_g`, filas, invariante y las definiciones de `N_val`, `U(Y)` y los denominadores científicos. Los 26 casos están trazados documentalmente; SYN-C3-25/AC22-07 se difiere a MNE-09 y SYN-C3-26/AC22-09 a HER-05.
- **Divulgación de T-14:** la casilla residual queda separada y el total incluye versiones reconocidas y residual. Se aplican supresión primaria (`n < 10`) y complementaria también al total; publicar solo el total exige que sea divulgable y que no permita reconstruir celdas mediante otras salidas. La salida declara el riesgo residual de reidentificación. `CNT-02 − CNT-06` es una diferencia de eventos agregados: no cuantifica abandonos ni permite descomponer causas o reconstruir flujos de personas. Deben declararse los escenarios sin conteo de §6 del complemento. CNT-16 cuenta envíos y reenvíos, no personas, y no se resta de esa diferencia.
- **V-03:** `research_app` puede inflar los contadores descriptivos mediante las funciones autorizadas: CNT-01, CNT-01c, CNT-02 a CNT-05, CNT-07, CNT-09, CNT-11 y CNT-12 cuando corresponda el cierre, CNT-16 y CNT-17. Las vías de rechazo no guardan respuestas ni aumentan `C_g`, y el rol no puede alterar directamente contadores ni reducirlos. CNT-02 sí sirve de base a tasas descriptivas; inflar CNT-02 o CNT-03 sesga la tasa de rechazo explícito aunque no cambie la fórmula. Inflar CNT-07 puede distorsionar la futura señal de pausa (PP-10/CP-17). La garantía de conservación no cubre admisiones fabricadas aceptadas por la vía normal ni efectos de carga sobre qué envíos llegan a evaluarse antes del corte.

## Autorización de implementación separada

La fase II de 024-C.10 queda autorizada **una vez verificada la publicación** de esta aceptación. Incluye **A-1**, versionado inmutable y anclajes, y **A-2**, diario independiente y compuerta de restauración aislada con fallo cerrado. El retiro extremo a extremo se reserva a MNE-11.

| Condición | Aplicación |
|---|---|
| V-01 | Corte provisional hasta ratificar PP-03. |
| V-02 / V-03 | Precedencia ratificada; registrar el riesgo ampliado anterior. |
| V-04 | Consulta de estado diferida a HER-06. |
| V-05 | Incorporar 18′, 19′, N22-01 y N22-02, además de las comprobaciones AC22 y de trazabilidad anteriores; explicitar la separación de esquemas OpenAPI en AC-10. Trazar la prueba 30 en MNE-11. |
| V-06 | La ausencia de fecha en el diario es una adaptación de ADR-0020, pendiente de D-24/DH4-08. |
| V-07 | Actualizar el SAD y el manifiesto de anclajes junto con los documentos exigidos por ADR-0021. |

Aplican las condiciones 4 a 11 de ADR-0021 y las de ADR-0022. Solo perfiles desechables, locales y sintéticos; sin migraciones de DEV/DEMO ni exposición. Los criterios condicionados a otros incrementos no se acreditan. Esta acta no acredita criterios técnicos, PA-16, RF-31, PA-17, CP-12 ni B-07. RF-42 sigue parcial, el instrumento no se congela para R1 y las Puertas B y B-R siguen cerradas.
