# THEMIS — Adenda temporal al paquete probatorio R2 (candidata)

**Estado: PENDIENTE DE APROBACIÓN.** Preparada en PROMPT 024-A y precisada en 024-A.4. Atiende la observación documental que la reauditoría HEPHAESTUS de PROMPT 023-C (informe no versionado en el repositorio) formuló sobre el hallazgo **A-03 de la auditoría HEPHAESTUS de PROMPT 022** («dominio temporal común»), resuelto en código por la [remediación de PROMPT 023-B, §1](DIKE-REMEDIATION-023B.md#1-a-03--dominio-temporal-común). No debe confundirse con los identificadores A-03 de [ATHENA-REVIEW-RESOLUTION](ATHENA-REVIEW-RESOLUTION.md) ni de [ATHENA-AFFILIATION-REMEDIATION-R2](ATHENA-AFFILIATION-REMEDIATION-R2.md), que designan hallazgos distintos. Debe aprobarse expresamente **antes de cerrar DIK-09**; no es requisito para empezarlo. No modifica ningún documento del paquete probatorio R2 aprobado, cuyas huellas constan en [ATHENA-ERS-v0.7-APPROVAL](ATHENA-ERS-v0.7-APPROVAL.md) y se conservan.

**Terminología.** «Paquete probatorio R2» = los documentos de afiliación aprobados en PROMPT 019 (candidata R2 revisada, especificación, controles, aceptación y remediación R2). «Adenda temporal» = este documento. La línea de investigación de observatorio de la ERS v0.8 se denomina «línea OBS» y no guarda relación con R2.

## 1. Motivo

La [aceptación del paquete probatorio R2](AFFILIATION-EVIDENCE-ACCEPTANCE-v0.7-R2.md) (Datos comunes) indica que sus ejemplos «no amplían el catálogo operativo de DIK-06», que entonces solo admitía inicios de trimestre de 2024–2025. En PROMPT 023-B el responsable autorizó expresamente un dominio diario común para atender el hallazgo A-03 de PROMPT 022; está implementado en `0011_temporal_attribution` y descrito en [DIKE-REMEDIATION-023B.md §1](DIKE-REMEDIATION-023B.md#1-a-03--dominio-temporal-común). Esta adenda formaliza esa ampliación en el nivel de requisitos, sin cambiar la semántica aprobada.

## 2. Texto propuesto

1. **Dominio sintético de pruebas.** Los períodos trabajados y de afiliación de DIK-06 y todas las fechas probatorias (ocurrencia, observación, emisión, vigencia documental y máscaras de comprobación) comparten el dominio de días civiles **[2024-01-01, 2025-12-31]**, en `America/Guayaquil`.
2. **Extremos inclusivos.** Todo intervalo de hechos es cerrado `[inicio, fin]`; un intervalo de un solo día es válido. `as_of` es inclusivo e interpretado como día civil de `America/Guayaquil`; las marcas operativas (`recorded_at`, `checked_at`, `T`) son UTC y se convierten a día civil solo cuando el contrato R2 lo exige.
3. **Semántica conservada.** Se mantienen sin cambios: extremos `exact`/`bounded`/`unknown`, intervalos posible y cierto (contrato R2 §2), recorte posterior al cálculo, tabla de elegibilidad (controles R2 §2), sucesión explícita de comprobaciones y OBS-01. Los oráculos con `dNN = 2025-01-NN` siguen siendo válidos y quedan incluidos en el dominio.
4. **Compatibilidad períodos–evidencias.** Un período y una evidencia del mismo ámbito se comparan día a día en el dominio común; dos períodos consecutivos no superpuestos se expresan sin día compartido (`… 03-31 | 04-01 …`); varios períodos representan discontinuidades.
5. **Incertidumbre.** Un extremo desconocido permanece `null`; no se completa con límites del dominio ni con `as_of`. La observación conserva `known`/`unknown`; la emisión y la vigencia documental, `known`/`unknown`/`not_applicable` (emisión no aplicable solo en declaraciones; vigencia no aplicable solo si el catálogo lo autoriza).
6. **Atribuciones históricas.** La atribución de un período a un ámbito usa el empleador declarado en el expediente cuando se registró esa revisión del período; antes de la línea base de `0011` es desconocido y el período queda sin atribuir. Esto no acredita la relación laboral real ni el empleador efectivo.
7. **Solapes heredados.** Los períodos registrados con el catálogo trimestral anterior se conservan tal como se declararon. Si dos de ellos comparten el día de frontera, el solape declarado permanece hasta que el titular lo rectifique; no se reinterpreta automáticamente.
8. **Emisión por documento (N-02).** La fecha de emisión de cada documento simulado debe poder fijarse por documento dentro del dominio, autorizada en el plan de siembra y validada contra el catálogo, antes de implementar los oráculos R2 que la usan (por ejemplo SYN-AFF-10 y SYN-AFF-16). Hoy el catálogo fija una emisión común; esta cláusula es condición de DIK-09, no un cambio ya implementado.

## 3. Dominio futuro de datos reales

El intervalo [2024-01-01, 2025-12-31] es **exclusivamente sintético y de prueba**. El dominio temporal para datos reales (fechas mínimas plausibles, tratamiento de fechas anteriores, horizonte respecto de `as_of`, calendario y zona horaria de relaciones fuera de Ecuador) queda **sin definir** y requerirá decisión y revisión propias antes de la Puerta B. Ninguna regla debe codificar los límites sintéticos como si fueran normativos.

## 4. Efectos

- Sin cambios de código ni de esquema por esta adenda; describe lo ya implementado más la condición N-02.
- **Incorporación [024-A.4].** Si se aprueba junto con la ERS v0.8, esta adenda se incorpora a la línea base como **complemento normativo del paquete probatorio R2**, registrado con su huella en el [acta de v0.8](ATHENA-ERS-v0.8-APPROVAL.md). Su texto no se copia dentro de la ERS v0.8 para no alterar la candidata revisada; la siguiente revisión de la ERS (v0.9 o posterior) lo integrará en su cuerpo. Mientras tanto, el paquete probatorio R2 rige con esta precisión y, en caso de conflicto sobre el dominio temporal, prevalece la adenda.
- **N-02 sigue abierto:** la cláusula 2.8 es condición de DIK-09 (DIK-09b propuesto); la aprobación de la adenda no la da por implementada.
- Los documentos aprobados del paquete probatorio R2 y sus huellas se conservan sin cambios.
- Verificación existente: `test_periods.py::test_common_daily_domain` y el ciclo de migración con datos heredados de `scripts/test-dike.ps1` (PROMPT 023-B/023-C).
