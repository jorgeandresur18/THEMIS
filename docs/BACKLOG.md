# THEMIS: Backlog priorizado

**Revisión:** 0.1 | **Fecha:** 16 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** alineado con la línea base vigente.
**Base:** [ERS v0.8](THEMIS-ERS-v0.8.md) §11; [ROADMAP](ROADMAP.md); [acta de activación](ATHENA-ERS-v0.8-APPROVAL.md).

**Estados:** `pendiente` · `en curso` · `en revisión` · `hecho` · `bloqueado`. La autorización de fase cubre únicamente los ítems explícitamente incluidos en su alcance; remoto y CI alojada quedan fuera de esa autorización. Prioridades P0–P3.

---

## Fase 00: ATHENA

| ID | Ítem | Prior. | Estado | Criterio de aceptación |
|---|---|---|---|---|
| ATH-01 | Análisis de la ERS v0.4 y propuesta arquitectónica | P0 | hecho | Presentado al responsable (PROMPT 001) |
| ATH-02 | ERS v0.6 y registro de resolución | P0 | hecho | Huellas v0.4/v0.5 intactas; alcance y aceptación trazados |
| ATH-03 | SAD, DATA-MODEL, API-SPEC, SECURITY, DATA-GOVERNANCE | P0 | hecho | Coherentes con la ERS v0.6 y los ADR |
| ATH-04 | TEST-PLAN, TRACEABILITY-MATRIX, RESEARCH-METHODOLOGY, RISK-REGISTER, ROADMAP, BACKLOG | P0 | hecho | Todos los RF M trazados a componente y prueba |
| ATH-05 | ADR corregidos y antecedentes conservados | P0 | hecho | Aceptados 0005/0006; condiciones de 0019/0020 conservadas |
| ATH-06 | README, AGENTS.md, CLAUDE.md compatibles | P0 | hecho | CLAUDE.md importa AGENTS.md sin reglas duplicadas ni contradictorias |
| ATH-07 | Revisión y aprobación del responsable | P0 | hecho | Autorización condicionada de PROMPT 005 satisfecha |

## Fase 01: ATLAS (autorizada en local)

| ID | Ítem | Prior. | Depende | Requisitos | Criterio de aceptación |
|---|---|---|---|---|---|
| ATL-01 | Inicializar Git local y preservar bytes de las ERS históricas en Git y checkout | P0 | ATH-07 e inicio autorizado | D-09 | Primer commit local; huellas v0.4/v0.5 iguales tras checkout limpio |
| ATL-03 | Seleccionar versiones estables compatibles y herramientas; registrar ADR-0018 | P0 | ATL-01 | RNF-08 | Matriz de versiones reproducible; archivos de bloqueo se generan en ATL-04 |
| ATL-04 | Esqueleto web/API, infraestructura y comandos mínimos; generar archivos de bloqueo desde los manifiestos | P0 | ATL-03 | ADR-0001 | Construcción local limpia sin dominio ni paquetes vacíos innecesarios |
| ATL-05 | Compose con BD local y perfil demo separado; configuración de ejemplo | P0 | ATL-04 | ADR-0009, RNF-08 | Web solo loopback, API y BD internas, credenciales y volumen separados por entorno |
| ATL-06 | Salud HTTP y configuración mínima del esqueleto | P0 | ATL-04 | ADR-0014 | Salud 200, configuración inválida falla al arrancar, errores sin datos sensibles |
| ATL-07 | Alembic inicial y roles mínimos de migración/aplicación | P0 | ATL-05 | RNF-08 | Migrar arriba/abajo/arriba localmente; rol de aplicación no administra esquema. Sin tablas de dominio, extensiones sin consumidor, auditoría ni RLS anticipados. |
| ATL-11 | Proxy mismo origen con aviso base en web | P0 | ATL-05, ATL-06 | ADR-0002 | Humo por web, revisión de puertos y cabeceras; sin caché de respuestas privadas |
| ATL-08 | Fixture mínimo de verificación local, sin siembra de dominio | P1 | ATL-07 | RNF-08 | Repetición de humo reproducible con el mismo fixture; generador de directorio en HER-03 |
| ATL-10 | Chequeos locales sobre módulos presentes | P1 | ATL-04 | RNF-07 | Lint, tipos y humo verdes; reglas de importación y cobertura de dominio cuando existan sus módulos |
| ATL-12 | OpenAPI de salud si web lo consume; posponer tipos de dominio | P1 | ATL-06 | ADR-0012 | Si hay consumidor, regeneración verificable localmente; si no, registrar que se activa con el primer contrato consumido |
| ATL-13 | Documentar y ejecutar verificación local desde limpio | P0 | ATL-05–08, ATL-10–12 | RNF-08, RNF-12 | Checkout limpio reproduce instalación, migración, humo, lint y tipos sin remoto ni CI alojada |
| ATL-02 | Remoto en cuenta propia o expresamente autorizada; público por [decisión del propietario](ATLAS-PUBLIC-REPOSITORY-DECISION.md) | Opcional | ATL-01 y permiso independiente | D-09 | Auditoría de secretos y alcance antes del primer envío; `main` publicado sin `force push` |
| ATL-09 | CI alojada reutilizando comandos locales | Opcional | ATL-02, ATL-13 y permiso independiente | RNF-07 | Revisar permisos, registros, artefactos y datos antes de habilitar |
| ATL-14 | Ganchos locales | Opcional | ATL-10 | — | Documentados si se incorporan; no bloquean fase |

**Salida de ATLAS:** ítems locales cumplidos, con ATL-12 condicionado al consumidor y verificación ATL-13 reproducida. No se requiere cuenta remota. Extensiones, auditoría, autorización, siembra y migraciones de dominio se introducen con su consumidor.

**Evidencia de PROMPT 005**

| Ítem | Estado y evidencia |
|---|---|
| ATL-01 | Verificado: Git local en `main`, línea base `922c005`, sin remoto. Las dos huellas históricas son idénticas en un checkout limpio. |
| ATL-03/04 | Verificados: ADR-0018, `uv.lock`, `package-lock.json`, imágenes base fijadas, construcción web y API. |
| ATL-05/06/07 | Verificados: Compose local, PostgreSQL 17.12, API sana, revisión `0001_atlas` y ciclo bajar/subir. La aplicación no puede crear en la BD ni acceder al esquema de migración. |
| ATL-08 | Verificado: fixture versionada utilizada por Pytest y el chequeo de humo, sin inserción en datos de dominio. |
| ATL-10/11 | Verificados: Ruff, mypy, Pytest, ESLint y TypeScript; salud por proxy y controles de origen, cabeceras y puertos. Restricciones de dominio y cobertura de reglas se activan con sus módulos. |
| ATL-12 | Diferido según el ADR: el proxy retransmite la respuesta sana sin interpretarla; no existe aún un cliente web tipado que consuma el contrato. |
| ATL-13 | Verificado: arranque desde el checkout limpio `e218f40` con volúmenes nuevos y puertos alternos `13230`/`13231`; `check-local.py` pasó en ambos perfiles y el checkout se mantuvo limpio. Instrucciones en el README. |
| ATL-02 | Hecho: remoto público según [decisión del propietario](ATLAS-PUBLIC-REPOSITORY-DECISION.md), `main` publicado sin `force push`. |
| ATL-05/07/13 — PROMPT 023-A | Corrección de A-04/B-01 de HEPHAESTUS: [gobierno de entornos y migraciones](ATLAS-ENVIRONMENTS.md). Revisión e imagen declaradas por entorno, `schema-gate`, arranque sin migraciones de bases existentes, autorización explícita en Alembic, migración con respaldo verificado y pruebas con imágenes y credenciales propias. |
| ATL-09/14 | CI alojada no autorizada; ganchos opcionales no incorporados. |

**Entrada a DIKE:** revisión del resultado de ATLAS por el responsable y autorización expresa del alcance funcional de DIKE. Mantener solo datos sintéticos; PA-02/03/06/13 siguen siendo pruebas del dominio, no del esqueleto. La revisión APO-07 y las condiciones de Puerta B conservan sus plazos propios.

## Fase 02: DIKE (núcleo funcional)

| ID | Ítem | Prior. | Requisitos | PA |
|---|---|---|---|---|
| DIK-01 | Identidad: usuarios, invitaciones (comando), login/logout, sesiones, CSRF, limitación de intentos, roles, auditoría | P1 | RF-01, RF-13, RNF-01 | PA-02, PA-07 |
| DIK-02 | Matriz de autorización automatizada | P1 | RNF-01 | PA-02 |
| DIK-03 | Directorio local de lectura, catálogo 1.0.0 (36 sociedades), búsqueda, filtros, ficha y procedencia | P1 | RF-03, RF-04 | Consulta y procedencia verificadas; RNF-04 acreditado en PROMPT 009 |
| DIK-04 | Expediente: caso, rectificación, borrado lógico | P1 | RF-05, RF-12 | PA-02 |
| DIK-05 | Obligaciones, abonos, anulación, asignaciones y conciliación | P1 | RF-06, RF-07 | PA-03 |
| DIK-06 | Períodos trabajados y de afiliación | P1 | RF-08 | PA-04 |
| DIK-07 | Cuestionario versionado | P1 | RF-09 | PA-05 |
| DIK-08 | Catálogo de reglas, sincronización, revisiones, activación, separación de funciones | P1 | RF-14, RB-06 | PA-06 |
| DIK-09 | Motor de evaluación, instantáneas, hallazgos D1–D4 y reglas PAY-001…003, AFF-001, CON-001 | P1 | RF-10, RB-01…05, RB-13 | PA-04, PA-05, PA-06 |
| DIK-10 | Informe HTML | P1 | RF-11 | PA-06 |
| DIK-11 | Mora patronal sintética y PAT-001 | P1 | RF-23, RF-24 | PA-11 |
| DIK-12 | Registro independiente, purga y restauración con revocación | P1 | RF-12, RNF-09/14 | PA-13 |
| DIK-13 | Contexto transaccional y permisos mínimos con repositorios de propietario; preparar políticas y probar ambos modos; activación antes de datos reales | P1 | RNF-01, RNF-13 | PA-02, PA-15 |

**PROMPT 013 (DIK-06 / RF-08):** registro versionado de períodos trabajados y de afiliación declarada; comparación descriptiva a corte inclusivo en la ficha privada. La conciliación histórica de DIK-05 no es prerrequisito y sigue pendiente. La evaluación formal AFF-001 y sus instantáneas corresponden a DIK-09, con DIK-08 para versionamiento de reglas; PA-04 sigue parcial. Los aportes no son períodos de afiliación: un historial de aportaciones y un contrato de ausencia acreditada o contradicción requieren aprobación. Mora patronal sigue en DIK-11 (RF-23/RF-24); horario, supervisión y demás indicios pertenecen a DIK-07 (RF-09) y su evaluación a DIK-09. La modalidad declarada se conserva en DIK-04.

**PROMPT 019 — prioridad D2, programación documental:** (1) modelo privado de evidencias sintéticas compatible con **DIK-06/DIK-04**; (2) propiedad, autorización, RLS y ciclo de vida (**DIK-02/DIK-13/DIK-12**); (3) **DIK-08** política y reglas versionadas; (4) **DIK-09** AFF-001 e instantáneas; (5) **DIK-10** informes privados; (6) validación de la demostración D2. El incremento probatorio no recibe un ID nuevo en esta aprobación. El [registro](ATHENA-ERS-v0.7-APPROVAL.md) identifica contratos pendientes y los criterios **OBS-01/CA-01** y **OBS-02/CA-01**. No se inicia ninguna actividad funcional ni se habilitan superficies privadas nuevas.

**Ramas del MVP:** DIK-05 (D1), DIK-07 (D4) y DIK-11 (D3) conservan alcance y PA sin preceder la demostración focalizada D2. PA-04 y el MVP no se cierran con esta aprobación ni con la evaluación exclusiva de D2. APO-07 y Puerta B son independientes.

**PROMPT 020:** base de persistencia y servicios internos sobre DIK-06/DIK-04 (`0009_affiliation_evidence`), propiedad y separación de roles (DIK-02), políticas RLS preparadas (DIK-13), y baja, restauración y purga de dependientes (DIK-12). Ver [entidades, pruebas y límites](DIKE-AFFILIATION-EVIDENCE.md). OBS-01 se comprueba en la selección interna; OBS-02 bloquea nuevas entregas. DIK-08, DIK-09, DIK-10 y las aceptaciones globales PA-04, PA-06 y PA-15 quedan pendientes.

**PROMPT 023-B — remediación previa a DIK-09 (HEPHAESTUS PROMPT 022):** `0011_temporal_attribution` y [registro de decisiones](DIKE-REMEDIATION-023B.md). DIK-06 adopta el dominio diario común con evidencias (A-03); el modelo probatorio de la extensión DIK-06/DIK-04 incorpora estados temporales, atribución por empleador histórico y adaptador al filtro de DIK-08 (A-01, M-02, M-03); DIK-08 incorpora el catálogo empaquetado verificable, el login `themis_rules` y filas del registro no borrables (A-02, M-01, B-05). DIK-02/12/13 cubren las tablas nuevas. DIK-09, AFF-001 ejecutable, PA-04 y PA-06 siguen pendientes; la aprobación para DIK-09 corresponde a la reauditoría de PROMPT 023-C.

**Estado tras 024-A.12:** la [adenda temporal R2](R2-TEMPORAL-ADDENDUM-CANDIDATE.md) rige como complemento normativo. DIK-09 y AFF-001 ejecutable siguen sin autorizar; D-30, N-01 y N-02 siguen pendientes. OBS-02 sigue pendiente para habilitar la entrega probatoria.

**PROMPT 021 — DIK-08:** [fundamento interno](DIKE-VERSIONED-RULES.md) implementado con `0010_versioned_rules`: catálogo, revisiones, activación experimental, política probatoria y selección por corte. AFF-001 queda como borrador sin lógica. PA-06 permanece parcial: sin activación normativa ni administración HTTP. DIK-09 y DIK-10 siguen pendientes de autorización.

Se verificaron **33 pruebas con PostgreSQL** y reversión de Alembic a `0001_atlas`, así como **5 pruebas temporales** con `node --test apps/web/tests/coverage.test.mjs`: cobertura declarada completa, inicio posterior, interrupciones, solapes, límites inclusivos, ausencia de evidencia y fechas desconocidas. No hay casos aprobados de ausencia acreditada o contradicción probatoria con el contrato de captura vigente.

`scripts/check-local.py` verificó ambos perfiles habituales en `0008_case_periods`, con bases y registros de eliminación aislados. RNF-09 operativo, automatización de retención y Puerta B siguen pendientes.

**PROMPT 012 (DIK-05, parcial):** registro, rectificación, anulación y asignaciones de obligaciones y abonos sintéticos verificados; RF-06 y base de asignaciones de RF-07. `scripts/test-dike.ps1 -Http`: **31 pruebas con PostgreSQL**, reversión de Alembic, concurrencia, reversión transaccional y RLS en ambos modos. El humo registró y asignó abonos, verificó la ficha SSR y restauró un respaldo anterior a la baja de expedientes y cuentas sin reactivar sus hijos financieros. La conciliación por fecha de corte y las conclusiones de atraso/vencimiento de PA-03 siguen pendientes en DIK-05. RNF-09 operativo, automatización de retención y Puerta B siguen pendientes.

`scripts/check-local.py` verificó los perfiles habituales dev y demo en `0007_case_finance`, con aislamiento entre ambos y 36 sociedades sintéticas por perfil.

**PROMPT 011 (DIK-12 y eliminación de DIK-04): verificado para el alcance sintético.** 28 pruebas con PostgreSQL; un dump anterior a la eliminación mantuvo inaccesibles la cuenta y los expedientes tras restaurar antes y después de la purga simulada. El dump corrupto mantuvo el perfil cerrado. [Evidencia y procedimiento](DATA-LIFECYCLE.md). RNF-09 operativo, programación de purga y expiración, RPO/RTO, política jurídica y ensayo completo de Puerta B siguen pendientes.

**DIK-03 (PROMPT 007): verificado para el catálogo local.** Migración reversible y 19 pruebas Pytest en PostgreSQL. `check-local.py` pasó en los perfiles habituales; se verificaron también filtro, ausencia de coincidencias y ficha SSR en ambos perfiles. PROMPT 008 integró la importación y PROMPT 009 acreditó RNF-04 con los índices existentes.

**Evidencia DIK-01 (PROMPT 006):** identidad sintética y alta por invitación, sesión y revocación, rol de auditor, bitácora y acceso web implementados. `scripts/test-dike.ps1 -Http`: 16 pruebas aprobadas con PostgreSQL, ciclo `upgrade → downgrade a 0001_atlas → upgrade` y flujo HTTP/SSR aislado entre desarrollo y demo. La baja de cuenta y la recuperación siguen diferidas a DIK-12.

**PROMPT 010:** DIK-02 verificado para las rutas disponibles; DIK-04 incorpora alta, consulta y rectificación de datos básicos. DIK-13 prepara RLS para `atlas.casework_cases`, desactivado en los perfiles habituales por ADR-0017. La suite PostgreSQL aprobó 24 pruebas, incluidos ambos modos de RLS, escritura ajena denegada, reutilización de conexión y reversión de Alembic. El borrado lógico depende del registro independiente de DIK-12; faltan tablas hijas y la verificación global de PA-15 antes de la Puerta B.

## Fase 03: HERMES

| ID | Ítem | Prior. | Requisitos | PA |
|---|---|---|---|---|
| HER-01 | Registro de fuentes y estado de licencia | P1 | RF-02 | PA-01 |
| HER-02 | Importación CSV: validación, normalización, simulación, confirmación idempotente, errores sin valores | P1 | RF-02, RNF-11 | PA-01 |
| HER-03 | Generador del directorio sintético de 100 000 filas para RNF-04 — verificado | P1 | RNF-04 | PA-08, tramo de carga |

**HER-01/HER-02 (PROMPT 008):** registro cerrado de `SYN-DIRECTORY`, huellas de dos revisiones, previsualización, confirmación idempotente, errores sin valores, procedencia por fila y auditoría. La referencia histórica de DIK-03 sigue disponible si no hay publicación para una sociedad. `scripts/test-dike.ps1 -Http`: 21 pruebas con PostgreSQL, ciclo reversible de Alembic y confirmación por el proxy en demo sin cambios de procedencia en desarrollo.

**HER-03 (PROMPT 009):** `SYN-PERFORMANCE` 1.0.0, 100.000 sociedades únicas y verificadas en un proyecto desechable; ambos perfiles habituales conservaron sus 36 sociedades. [Manifiesto y resultados](performance/PROMPT-009.md).

**PROMPT 024-C.1 a 024-C.5 — Diseño del almacenamiento del dominio B (HER-04, ADR-0021).** Se redactó el [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) (024-C.1). El dictamen independiente 024-C.2 lo declaró favorable con enmiendas previas (B-1 a B-4 y 16 observaciones), y la revisión 2 las atendió en 024-C.3. La verificación independiente 024-C.4 fue **favorable, con observaciones no bloqueantes V-01 a V-07**. En **024-C.5** el responsable aceptó el dictamen y autorizó:

- ADR-0021, **exclusivamente para R0/S0** ([acta de aceptación](HERMES-ADR-0021-ACCEPTANCE.md)).
- La sustitución parcial de ADR-0001 (número de bases de datos; anexo B). El texto de ADR-0001 no se modifica.
- DH4-01 a DH4-07, con sus restricciones; DH4-08 queda pendiente de D-24.

**La aceptación es arquitectónica y no autoriza la implementación.** Condiciones pendientes:

| Elemento | Condición |
|---|---|
| HER-04 (implementación) | Integrado y verificado localmente en CASA (024-C.12) con PostgreSQL 17: migración, aprovisionamiento, compuerta, admisión y contadores, roles, concurrencia, confidencialidad, respaldo y restauración aislada; defectos D-01 a D-05 corregidos ([registro](HERMES-HER-04-CASA-INTEGRATION.md)). 024-C.13: compuerta reforzada ante extensiones no autorizadas, AC-01, AC-02 y AC-11 completados, `closed` terminal y reanudación verificados; sin bloqueantes técnicos. 024-C.15: corregidos los bloqueantes del dictamen 024-C.14. A-2: volúmenes `research-lifecycle-data` y `research-backup`, 36/36 (cifra corregida en 024-C.16.1; antes, 35). AC-19: adaptador validado por la versión aprobada y anclada, reanudación con un segundo instrumento sintético. 024-C.16 (verificación independiente): A-2 satisfecho para R0/S0, aceptado por el responsable; AC-19 con el hallazgo R-AC19-01. 024-C.16.1: R-AC19-01 corregido (V13 por versión y rechazo explícito de las estructuras no representables); observaciones O-1 a O-4 registradas. 024-C.16.2 (verificación independiente final): R-AC19-01 resuelto, sin bloqueantes; observaciones O-A a O-D. **024-C.17: cerrado técnicamente, exclusivamente para R0/S0** ([acta](HERMES-HER-04-CLOSURE.md)). Se aceptaron P-AC10-01 a P-AC10-03 ([precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md)) y O-1 a O-4 y O-A a O-D, como no bloqueantes. AC-17, AC-18 (aplicación), la prueba 9 y la separación OpenAPI se trasladan a HER-06 como condiciones de su aceptación. A-1 y A-2 autorizadas por la [aceptación 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md) |
| PROP-CNT-02 | Resuelto para R0/S0 por el complemento S0 v0.3 |
| PROP-CNT-01 | Resuelto para R0/S0 por el complemento S0 v0.3 y ADR-0022 |
| PROP-CNT-03 | Resolución propuesta (opción D: CNT-19, más CNT-20 y casilla residual de CNT-13) en el [complemento S0 v0.4](MNEMOSYNE-S0-v0.4-BATCH-COUNTERS-ADDENDUM.md) y en [ADR-0023](adr/0023-importacion-atomica-lotes-canal-c.md), ambos en revisión 4. **Resuelto en el diseño para R0/S0 (024-D.7):** cotejo favorable de R-01, R-02 y T-01 a T-11; complemento y ADR-0023 aceptados solo para R0/S0 ([acta](HERMES-HER-05-DESIGN-ACCEPTANCE.md)) |
| V-01 a V-07 | Condiciones de implementación según el [acta 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md#autorización-de-implementación-separada) |
| PP-03, DH4-08 | Decisiones pendientes |
| AC-01 a AC-27 | Estado por criterio en el [acta de cierre §5](HERMES-HER-04-CLOSURE.md#5-estado-de-los-criterios-adr-0021-con-las-sustituciones-de-adr-0022): satisfechos para R0/S0 salvo los parciales (AC-07, AC-18, AC-26 y V-05), los condicionados (HER-05, MNE-09 y MNE-11) y los trasladados a HER-06 (AC-17, AC-18 en su parte de aplicación, prueba 9 y separación OpenAPI) |
| HER-05 | **Cerrado técnicamente para R0/S0 (024-D.11).** Historial: autorizado e implementándose (024-D.6), sin cierre, en la rama `work/her-05-r0`: E1 (O-1 sobre `r0001`, commit `c7b9bc4`) y E2 (`r0002`, importación atómica, rol importador). Verificado en TRABAJO sin base de datos; las verificaciones de PostgreSQL quedan para CASA. `r0002` sin ejecutar. Las observaciones T-01 a T-11 del dictamen 024-D.5 se atendieron en 024-D.6.1; T-03 se confirma en el paso 2 del [procedimiento de CASA](HERMES-HER-05-CASA-PROCEDURE.md) antes de ejecutarla. Véase el [registro de implementación](HERMES-HER-05-IMPLEMENTATION.md). O-1, O-B, O-D y los cuatro errores de mypy se atienden dentro de HER-05. **024-D.7:** S0 v0.4 y ADR-0023 aceptados solo para R0/S0 ([acta](HERMES-HER-05-DESIGN-ACCEPTANCE.md)); en CASA se aplican las correcciones de su §4 (paso 2 con `-SimpleMatch`, manifiestos sobre `d085c40`). **Sin cierre técnico** hasta verificar PostgreSQL en CASA. **024-D.9:** PostgreSQL 17.12 verificado en CASA ([registro](HERMES-HER-05-CASA-INTEGRATION.md)): pasos 0 a 9 en `OK`, tras corregir los defectos D-01 a D-03 del arnés. Sigue **sin cierre técnico**, pendiente de la verificación independiente final (H5-16) y de la decisión sobre OC-04. **024-D.10:** verificación independiente final favorable, sin bloqueantes. **024-D.11: cerrado técnicamente, exclusivamente para R0/S0** ([acta](HERMES-HER-05-CLOSURE.md)), e integrado en `main`. H5-01 a H5-19, AC23-01 a AC23-19 y N23-01 a N23-09 satisfechos para R0/S0. Quedan resueltos los condicionados de HER-04 (lote de AC-07, AC22-09, prueba 26 y casilla de CNT-13) y O-1. OC-04 queda como precisión documental (`transaction_timeout` de 120 s por la configuración del rol, probado). M-1 a M-5, no bloqueantes |
| HER-06 | **024-E.3: cerrado técnicamente, exclusivamente para R0/S0** ([acta](HERMES-HER-06-CLOSURE.md)), e integrado en `main`. D6-01 a D6-08 aceptadas; V-06 y V-08 corregidos y verificados; V-03 a V-05 aceptados como riesgos residuales que deben resolverse antes de R1 (R-H6-1 a R-H6-4). Historial: **autorizado (PROMPT HER-06) e implementado en `work/her-06-r0`.** Canal A del formulario S0 (prototipo 8-bit integrado) contra la API y el almacenamiento científico. Verificado localmente con PostgreSQL 17.12 y Edge headless: AC-17, AC-18 de aplicación, prueba 9 y separación OpenAPI. Decisiones D6-01 a D6-08 pendientes de aceptación; pendientes CP-15 (revisión manual de accesibilidad), CP-17/PP-10/D-24 (antiabuso definitivo) y D-19. 024-E.2: verificación independiente de `ca5ebe0` con NO APROBADO por V-01 (regresión de los arneses de HER-04 y HER-05) y V-02 (vigencia del contrato en la imagen). Ambos corregidos en `3ad9a9a`. Segunda ronda independiente: **APROBADO CON OBSERVACIONES**. El cierre técnico queda a la espera de la aceptación del responsable (D3, D4 y D6); V-03 a V-08 son observaciones ([registro §5](HERMES-HER-06-IMPLEMENTATION.md#5-verificación-independiente-024-e2-y-correcciones)) |
| MNE-09 | **024-E.6: cerrado técnicamente, exclusivamente para R0/S0** ([acta](MNEMOSYNE-MNE-09-CLOSURE.md)), e integrado en `main`; ADR-0024 aceptado solo para R0/S0. SDC-6 corregido: solo eximen los ceros demostrados por las reglas del instrumento; ante la incertidumbre, fallo cerrado. Dictamen independiente FAVORABLE CON OBSERVACIONES (O-E6-1 a O-E6-5). **DV-M09-01:** N_val no se declara (desviación provisional de RB-17, exclusiva de R0/S0; RB-17 no satisfecha; resolución en MNE-10). Historial: autorizado en 024-E.3 §7 e implementado en la rama `work/mne-09-r0`. [ADR-0024](adr/0024-analisis-descriptivo-instantaneas-supresion.md) entonces *Propuesto*: paquete `themis.research.analysis`, migración `r0003_snapshots`, supresión §15.2 con auditoría lineal exacta y salidas canónicas. O-A resuelta (`derive()` y `_others()` usan los ítems de la versión congelada). 024-E.4: dictamen NO CONFORME (bloqueantes DB-1, SDC-1, SDC-2 y SDC-3); 024-E.5: corregidos junto con DB-2, DB-3, SDC-4 y SDC-5, más el verificador independiente `check_disclosure.py` ([registro](MNEMOSYNE-MNE-09-IMPLEMENTATION.md)). **F-01 aceptado en 024-E.4 como limitación provisional exclusivamente para R0/S0**: N_val y los totales que igualan ceros por definición se suprimen |
| MNE-10 | **024-E.8: cerrado técnicamente, exclusivamente para R0/S0** ([acta](MNEMOSYNE-MNE-10-CLOSURE.md)), e integrado en `main`; [ADR-0025](adr/0025-reconstruccion-intervalos-publicaciones-sucesivas.md) aceptado solo para R0/S0 (CM-01 a CM-10). Identidades completas, ceros estructurales publicados, N_val declarado (DV-M09-01 resuelta), INT-1 con certificados, ATR-1, auditoría conjunta de publicaciones sucesivas, presupuesto de trabajo con fallo cerrado y evaluación interna PA-23 ([registro](MNEMOSYNE-MNE-10-IMPLEMENTATION.md)). Limitaciones LIM-M10-1 a LIM-M10-7; antes de R1: registro fiable de publicaciones (LIM-M10-2) y auditoría verificada de tres o más publicaciones (LIM-M10-1) |
| MNE-11 | **024-E.10.8: cerrado técnicamente, exclusivamente para R0/S0** ([acta](MNEMOSYNE-MNE-11-CLOSURE.md)), sobre `98adf9c` tras el cotejo independiente favorable 024-E.10.7, e integrado en `main`; [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) aceptado solo para R0/S0 con dos publicaciones como máximo por campaña. Se conservan RR-M11-1 a RR-M11-8, B-1 y LIM-M10-1; LIM-M10-2 resuelta para R0/S0. Historial: 024-E.9, autorizado e implementado en la rama `work/mne-11-r0`. D-19 aceptada en 024-E.8 solo para el entorno sintético (código aleatorio; el retiro posterior a un congelamiento solo afecta a instantáneas futuras; sales intactas). ADR-0026 entonces *Propuesto*: migración `r0004_withdrawal`, código en los canales A y C, solicitud uniforme con límite global, aplicación con el diario (`research-withdraw`), congelamiento negado con retiros pendientes, registro inmutable de publicaciones (LIM-M10-2) y auditoría conjunta con retiros entre dos publicaciones. **024-E.10.6: alcance reducido a dos publicaciones como máximo por campaña** (D11-10; el motor, los comandos y el registro rechazan la tercera) tras el hallazgo bloqueante B-1 de 024-E.10.5. Tres o más publicaciones no están habilitadas ni acreditadas: requieren antes la desigualdad D = wd(a,b) + wd(b,c) − wd(a,c) ≥ 0 en el motor y en el verificador, y una nueva verificación (LIM-M10-1 sigue abierta para ellas) ([registro](MNEMOSYNE-MNE-11-IMPLEMENTATION.md)). Sin migraciones en DEV o DEMO; R1 y datos reales no autorizados. HER-07 y el selector de empleador no se inician |
| HER-07 | **En revisión (diseño documental, sin aprobación).** Autorizado por el responsable con alcance documental y exclusivamente sintético, en la rama `work/her-07-design` desde `main`, sin commits hasta su aprobación. Entregables: [diseño del UED y del selector](HERMES-HER-07-UED-DESIGN.md), [evaluación de fuentes](HERMES-HER-07-SOURCES-ASSESSMENT.md) [ADR-0028](adr/0028-directorio-unificado-empleadores.md) (*Propuesto* en HER-07; después, aceptado parcialmente solo para R0/S0; D28-07 a D28-10 *Propuestas*) y [borrador de solicitud al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md), sin enviar. Revisión 2: proveedores intercambiables P1 (archivo), P2 (distribución oficial autorizada) y P3 (servicio oficial autorizado), con interfaz, modelo canónico y proceso comunes; transición entre proveedores sin cambiar MNEMOSYNE; sin API pública de HERMES. Alcance mínimo de HER-08 propuesto en el [diseño §16](HERMES-HER-07-UED-DESIGN.md#16-alcance-mínimo-propuesto-para-her-08-pendiente-de-aprobación). Dictamen: ninguna fuente ofrece una API oficial, gratuita y autorizada para consultas en tiempo real; se propone un catálogo local alimentado por archivos oficiales tras D-40 y un selector con descarga local completa (opción L) y derivación en el dispositivo. D-32 y D-37 ratificadas para R0/S0 como decisiones de diseño (verificación de HER-08); D-33, D-34 y D-38 a D-41 siguen pendientes. HER-09 y HER-10 sin autorizar; sin código, esquema ni fuentes reales. R1 no autorizado; Puertas B y B-R cerradas. |
| HER-08 | **Implementado con datos sintéticos, sin cierre técnico** ([registro](HERMES-HER-08-RECORD.md)), en `work/her-07-design` desde `8b6b72e`, sin integrar en `main`. Paquete `themis.hermes.ued` (solo biblioteca estándar): modelo `UED-CANON v1`, interfaz común de proveedores con P1 habilitado y P2 y P3 declarados y desactivados, fuentes `SYN-TAX` y `SYN-SOC`, proceso común con rechazo íntegro y salida reproducible con SHA-256. AC28-10 y AC28-11 parciales. [Verificación focalizada](HERMES-HER-08-VERIFICATION.md) sobre `93d3705`: FAVORABLE CON OBSERVACIONES; bloque 0 de correcciones aplicado y verificado (O-1 a O-7, O-10, O-12, fuentes minimizadas, publicación atómica y exclusión de personas naturales en todas las fuentes): **conforme para R0/S0, sin bloqueantes**, 48 pruebas, huella de referencia `f903fea5…ed7f`; cierre técnico formal pendiente del responsable. D-32 y D-37 ratificadas para R0/S0 como decisiones de diseño. ADR-0028 aceptado parcialmente, solo para R0/S0 (D28-01 a D28-06 y D28-11 a D28-14; D28-07 a D28-10 *Propuestas*). Sin PostgreSQL, rutas, red ni selector. HER-09 autorizado (bloques 1 a 6) e implementado; ver la fila siguiente. **Cerrado técnicamente, exclusivamente para R0/S0 (024-F.14)**, sobre `b57f4d5`, con la huella `51447a48…7354` ([acta](HERMES-HER-08-CLOSURE.md)). O-9, O-11 y O-13 se tratan según el acta §5. |
| HER-09 | **Implementado con datos sintéticos, sin cierre técnico** ([registro](HERMES-HER-09-RECORD.md)), commit `65c1009` en `work/her-07-design`, sin integrar en `main`. Bloques 1 a 6 autorizados: migración `0012_ued_directory` (solo perfiles desechables; tablas inmutables, rol `themis_ued_importer`, revocación de fuentes), historial entre versiones, fuentes minimizadas `SYN-EPS`, `SYN-NFL`, `SYN-PUB`, `SYN-HEALTH`, `SYN-TAX2` y `SYN-SOC2`, generador `SYN-UED-GEN-1`, medición (DU-02), P2 y P3 simulados solo en `127.0.0.1`, cambio de proveedor y vuelta atrás. Corrección de L-H9-1 con la solución A (`no_classifier`). [Verificación focalizada](HERMES-HER-09-VERIFICATION.md): **NO CONFORME para el cierre** por V-01 y V-02 (L-H9-1 incompleto). V-01, V-02, V-03 y V-05 se corrigieron y verificaron después (acta §8; nueva huella de HER-08 `51447a48…7354`). Revisión independiente en CPU-A (024-F.12): correcciones conformes, más los hallazgos V-16 a V-18 y D-01. **024-F.13:** corregidos D-01 (`test-dike.ps1`), V-03b, V-16, V-17 y V-18 (acta §9 a §11). AC28-33 y AC28-34 declarados parciales. V-04 y V-06 a V-14 quedan pendientes, con su plazo. **Cerrado técnicamente, exclusivamente para R0/S0 (024-F.14)**, sobre `b57f4d5` ([acta](HERMES-HER-09-CLOSURE.md)). V-04 y V-06 a V-14 se aceptan como residuales, con sus plazos (acta §6). Mientras sigan abiertas V-06 y V-07, las instantáneas solo pueden construirse con entregas P1. Sin DEV ni DEMO, red externa, rutas ni fuentes reales. HER-10 sin autorizar. |
| HER-10a | **Cerrado técnicamente, exclusivamente para R0/S0** ([acta 024-F.15](HERMES-HER-10A-CLOSURE.md), revisión independiente favorable con observaciones corregidas en `c306c92`; [registro](HERMES-HER-10A-RECORD.md)), en `work/her-07-design`, sin integrar en `main`. Autorizado en 024-F.14. Instantánea `SYN-UED-SEL` en formato propio `UED-SEL v1` (DU-10): un archivo JSON canónico cuya huella es su SHA-256, con orden por semilla, solo los campos del diseño §6.2, proyección únicamente desde versiones P1 verificadas mientras sigan abiertas V-06 y V-07, comprobación de cierre (AC28-40 en HERMES) y comandos `snapshot` y `verify-snapshot`. O-15 resuelta con `UED-NORM-3`, equivalente a la definición del navegador (vector compartido de 20 casos también en Node); nuevas huellas de referencia `fee84cc6…c95c` (HER-08) y `46855785…c1f3` (HER-09). D28-07 y D28-10 aceptadas solo en lo que afecta a la instantánea y solo para R0/S0. Sin `web`, dominio B, rutas, red, fuentes reales, DEV ni DEMO. DU-02 y D-41 pendientes. HER-10b autorizado en 024-F.15 (fila siguiente). |
| HER-10b | **Cerrado técnicamente, exclusivamente para R0/S0 (024-F.21)** ([acta](HERMES-HER-10B-CLOSURE.md), [registro](HERMES-HER-10B-RECORD.md)). Historial: implementado con datos sintéticos, en `work/her-07-design`, sin integrar en `main`. Autorizado en 024-F.15, con D-35, D-36, D-41 (opción L, provisional) y D28-07 y D28-08 solo para R0/S0. Variante S1 sintética `SYN-INSTR-S1-v0.1` (diccionario `SYN-DICT-S1-v0.1`; huellas ancladas), con el ítem Q16 al final: búsqueda local sobre la instantánea `SYN-UED-SEL-1.0.0`, comprobada por la huella que fija la campaña, y las rutas de persona particular, no encontrada, no sabe, no identificar y no responder. Solo se envían V18, P18, V20 y PAR, con la regla RL-04 (i). OV-06-12 a OV-06-14 resueltas documentalmente para S1 sintética; categorías de V18 provisionales, con la revisión jurídica pendiente. Migración científica `r0005_campaign_selector` (fijación inmutable por campaña; `register_version` admite P18 y PAR), solo en perfiles desechables. S1 no se analiza ni se publica. Sin DEV, DEMO, R1, datos reales ni red externa. **Revisión independiente 024-F.16: FAVORABLE CON OBSERVACIONES**, aceptada. **024-F.17:** corregidos R10B-01, R10B-03 y R10B-05; R10B-04 y R10B-09 resueltos según el responsable; baterías de R10B-02 ejecutadas; R10-07 resuelta (acta de HER-08 restaurada a `a95d6b2`). R10B-06 queda para la reconciliación con `work/r1-preparation-e0` (estrategia lineal r0005_robust_submission → r0006_campaign_selector, aceptada provisionalmente y sin ejecutar), y R10B-07 y R10B-10, para la auditoría integral. Recorrido del responsable en Edge hecho (024-F.18) y [auditoría de usabilidad](MNEMOSYNE-S1-USABILITY-AUDIT.md). **024-F.19:** aplicados UX-01, el aviso del límite de 20, los ejemplos solo sintéticos y el identificador con separadores (R10B-08); propuestas sin aplicar de [hoja de información de S1](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md) y de [redacción P-v0.1](MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1.md); verificación CIIU de los términos de actividad aplazada. Siguen abiertos: UX-05 (S1 no se ofrece a personas hasta aprobar su hoja), R10B-06 (reconciliación), R10B-07 y R10B-10 (auditoría integral), R-H10-1 y R-H10-2, y antes del instrumento definitivo la verificación CIIU, CP-10, las revisiones metodológica y jurídica y el versionado del texto visible |
| HER-11 | **Preparación ejecutiva en curso (025-A), rama `work/her-11-sri`, sin integrar.** Alcance reducido por el responsable: solo el buscador local, Los Ríos (provisional), P1, sin campaña, sin persistencia y sin participantes ([acta H11-0](HERMES-HER-11-H11-0-ACT.md), firma pendiente; [ADR-0029](adr/0029-modo-h11-prueba-local-fuente-real.md) *Propuesto*). Hecho: metadatos oficiales examinados y contrato mínimo `SRI-RUC-CONTRACT-1` con pruebas `SYN`. En 025-B, el minimizador fuera de THEMIS y la comprobación agregada P-FMT, probados solo con `SYN`, y el vocabulario antecedente (adendum SRI–IESS de 2007) deshabilitado ([registro](HERMES-HER-11-MINIMIZER.md)). En 025-C, el modo H11 de ADR-0029 implementado y probado solo con `SYN`: activación por acta y variable de entorno, deshabilitado por omisión, catálogo externo conectado al buscador local solo en bucle local, sin PostgreSQL ni campañas; consulta de solo lectura del cifrado de CPU-A (ningún volumen cifrado) y órdenes exactas de ejecución ([procedimiento](HERMES-HER-11-H11-RUNBOOK.md)). En 025-D, ensayo integral único con un catastro sintético de estructura DD-08-2022-V01, de P-FMT al buscador en Edge, con aislamiento comprobado y sin datos en el repositorio, en los registros ni en servicios externos ([registro](HERMES-HER-11-INTEGRAL-REHEARSAL.md)). Hallazgos H-1 (CIIU distinta entre establecimientos: la organización se rechaza) y H-2 (texto «listado sintético» en H11), pendientes de decisión. En 025-E, H-1 resuelto con una regla exclusiva del modo H11 (consolidación por RUC; CIIU distintas → actividad no determinada y contada), H-2 y H-3 corregidos y aislamiento de red resuelto con una red Docker interna y un reenviador en `127.0.0.1` ([registro §8](HERMES-HER-11-INTEGRAL-REHEARSAL.md)). En 025-F, el responsable aceptó H-1 a H-3; D29-11 (consolidación por RUC) se incorporó a ADR-0029 (revisión 2, aún *Propuesto*) y quedó preparada su [acta de aceptación](HERMES-ADR-0029-ACCEPTANCE.md), sin firmar, solo para la prueba local. **025-H: Los Ríos incorporado con datos reales** (acta `H11-025H`; 11 070 organizaciones, 313 485 personas naturales excluidas; buscador local funcionando; [registro](HERMES-HER-11-H11-RUNBOOK.md) §5 bis). Se admitieron la cabecera vigente del SRI (`CODIGO_JURISDICCION`) y el CIIU sin punto. **Catálogo nacional incorporado** (24 provincias; 576 201 organizaciones; 7 751 100 filas de personas naturales excluidas; buscador local en `127.0.0.1`; [registro](HERMES-HER-11-H11-RUNBOOK.md) §5 ter). `PASIVO` se registra como `inactive`, sin atribuirle suspensión ni cierre. Correcciones: límite de razón social de 1 000 caracteres en H11 y nombres normalizados vacíos admitidos en el cargador H11. **La preparación técnica sintética está concluida.** En 025-G se preparó la incorporación del directorio del SRI: primero Los Ríos para validar y después hasta las 24 provincias. Cambios: varias provincias en una entrega minimizada, nombre comercial (`SRI-RUC-CONTRACT-2`, D29-11 c′), topes para el volumen nacional y selección acotada de resultados (p95 84 ms con 400 000 organizaciones sintéticas). Además, custodia proporcional sin cifrado completo, [procedimiento único](HERMES-HER-11-H11-RUNBOOK.md) y [autorización única](HERMES-ADR-0029-ACCEPTANCE.md) A-1 a A-7, sin firmar. Bloqueado por los pendientes ✱ del acta §3, en particular M-1: el diccionario oficial no documenta los valores de `TIPO_CONTRIBUYENTE`. Sin registros reales ni Puerta B; el modo H11 no se ha ejecutado con el archivo real. **Texto anterior (024-F.34):** preparado, sin autorizar ([preparación](HERMES-HER-11-PREPARATION.md)). Prueba controlada del catastro del RUC del SRI de **una sola provincia**, mediante P1 (archivo obtenido a mano por el responsable), en perfiles desechables y con respuestas **sintéticas**. Requisitos: autorización de la fuente (D-40, D-33) y del tratamiento (D-26), decisión sobre datos reales con la Puerta B cerrada (AGENTS.md §4.4), ADR para la primera fuente real, V-04 y V-11 corregidos, y las decisiones D-H11-1 a D-H11-5. No se ha obtenido ni importado ningún dato real. Sin R1, DEV ni DEMO |
| Mejoras registradas (no bloqueantes) | Convención de V13 limitada a instrumentos sintéticos compatibles y revisión antes de R1 (O-C). O-B, O-D y los cuatro errores de tipado de `check_postgres_extended.py` se atendieron en HER-05, según su registro de implementación. HER-05: M-1 (variante E-04 de SYN-C4-55 en el arnés), M-2 (barrido del volcado en N23-06), M-3 (`set -f` en PRH-7), M-4 (permisos y directorios vacíos en el inventario) y M-5 (prefijo de PRH por ejecución), según el [acta §8](HERMES-HER-05-CLOSURE.md#8-mejoras-no-bloqueantes-registradas) |

PA-16 sigue sin acreditar, RF-42 parcial y el instrumento sin congelar para R1. R1 no está autorizado. Puertas B y B-R cerradas.

**PROMPT 024-F.1 — Preparación técnica de R1, etapa E0 (R0/S0).** [Diagnóstico y plan operativo](R1-PREPARATION-PLAN.md), con la matriz CP-01 a CP-18 y la secuencia E0 a E7. E0 autorizada solo para R0/S0 y ejecutada en `work/r1-preparation-e0`, sin integrar en `main` ([registro](R1-PREPARATION-E0-RECORD.md)):

- E0.1: consolidación documental de PA-16 (mecanismo) y PA-17 a PA-22, sin acreditaciones.
- E0.2: estudio de utilidad con 300, 400 y 500 respuestas sintéticas, con y sin cantón (`scripts/research/study_utility.py`); sin fugas.
- E0.3: `Retry-After` (R-H6-2), región viva persistente y CSP (R-H6-4, parcial).
- E0.4: O-R3-1 y la prueba de códigos determinista.

Preferencias preliminares para E1: D-29 con formulario propio y HTTPS; D-19 con código; dos publicaciones como máximo por campaña. Tamaño, cantón y PP-14 se deciden tras el estudio. Sin migraciones, sin DEV ni DEMO. R1 no autorizado; Puertas B y B-R cerradas.

**024-F.1, etapa E1 (solo documental, [propuestas](R1-PREPARATION-E1.md)).** Decisiones preliminares registradas para el diseño del piloto, pendientes de formalización:

- meta de 400 respuestas válidas y máximo estricto de 500 (PP-03);
- provincia opcional;
- propuesta de excluir el cantón, sujeta a una versión nueva del instrumento y a modificar D-20 para R1;
- D-29 con formulario propio y HTTPS;
- D-19 con código, condicionado a la revisión jurídica y ética;
- dos publicaciones como máximo por campaña.

[ADR-0027](adr/0027-envio-y-retiro-robustos-con-minimizacion.md) queda *Propuesto*, sin implementar. Se propusieron los parámetros y las pruebas de PP-10, y se listaron las decisiones y revisiones humanas de D-24, D-25, D-26 y CP-12, ninguna satisfecha. `check_form.ps1` queda pendiente para CASA. El alcance de E2 está pendiente de aprobación. Sin cambios de esquema ni de código.

**024-F.1, etapa E2 (autorizada solo para R0/S0, [registro](R1-PREPARATION-E2-RECORD.md)).** Implementada en `work/r1-preparation-e0`, sin integrar en `main` y **sin cierre técnico**:

- E2-a: ADR-0027 implementado (sigue *Propuesto*), con la migración `r0005_robust_submission`, el código de retiro derivado y recuperable, la consulta de estado, la clave pendiente en la pestaña y las ventanas agregadas sin línea por petición;
- PP-10 provisional, solo para pruebas sintéticas: las señales U1 a U8 generan revisión o propuesta de pausa, nunca exclusiones;
- E2-b, solo los disparadores contra TRUNCATE (RR-M11-8). LIM-M10-5 queda para un incremento posterior, obligatorio antes de R1;
- documentos de [D-26](R1-D26-LEGAL-REVIEW-REQUEST.md), [CP-12](R1-CP12-OPERATOR-APPROVER-SEPARATION.md) y [D-25](R1-D25-ETHICS-REVIEW-PATHWAY.md), sin ninguna revisión hecha;
- [propuesta de instrumento sin cantón](MNEMOSYNE-R1-INSTRUMENT-NO-CANTON-PROPOSAL.md), sin congelar y conservando las versiones anteriores.

**024-F.21 y 024-F.22 (CASA, [verificación](R1-PREPARATION-E2-CASA-VERIFICATION.md)):**

- Ejecutados los cinco pendientes de CASA: `check_form.ps1`, el recorrido en Edge, `check_history.ps1` desde r0004 (8 de 8), `check_archive.ps1` con r0005 (`failures=0`), y el lint, tipos y compilación web.
- **E2-H01, bloqueante**: el proxy web no dejaba pasar la consulta de estado. Corregido con una prueba de regresión que ejecuta el proxy real, y verificado de nuevo con `check_form.ps1` y en Edge.
- E2-H02 corregido. E2-H03 queda para la reconciliación; E2-H04, recursos conservados.
- **Sin bloqueantes técnicos para R0/S0.** Para cerrar E2 faltan la revisión independiente de ADR-0027 (alcance en §5 de la verificación), su aceptación (sigue *Propuesto*) y la ratificación de PP-10 (§6). AC27-13 sigue parcial.

**024-F.24 y 024-F.25 (CPU-B, [registro de correcciones](R1-PREPARATION-E2-REVIEW-CORRECTIONS.md)):**

- Revisión independiente favorable con observaciones, aceptada como revisión técnica para R0/S0 con limitaciones de independencia.
- Correcciones:
  - **RV-01:** ventana horaria solo con 403, 413, 415 y 422; lo demás es diario; U1 y U8 por día.
  - **RV-02:** la misma K02 tras `not_stored` y al empezar de nuevo, con la prueba de concurrencia `test_12` (pendiente en CPU-A).
  - **RV-03:** comprobación con la campaña pausada o cerrada.
  - **RV-07:** clave obligatoria.
  - **RV-09:** documentación.
- RV-04, RV-05, RV-06, RV-08 y RV-10 quedan registrados como R-E2-1 a R-E2-5, y el residual de RV-01 como R-E2-6.
- PP-10 ratificado provisionalmente solo para pruebas R0/S0.
- AC27-13: `check_analysis.py` conforme en CPU-B. `check_batches.py` y `check_snapshots.py` siguen pendientes en CPU-A.
- ADR-0027 sigue *Propuesto*; E2 sigue sin cierre técnico.

**024-F.26 (CPU-A, [dictamen final](R1-PREPARATION-E2-FINAL-VERIFICATION.md)):**

- **Verificaciones pendientes ejecutadas una sola vez y conformes**, todas sobre la cabecera r0005:
  - pytest 62 de 62, Ruff y mypy estricto;
  - web 61 de 61, ESLint, `tsc` y build;
  - `check_withdrawal.ps1 -Regression` con 0 fallos, incluidos `test_12` (AC27-15), `check_batches.py` 24 de 24 y `check_snapshots.py` 11 de 11 (AC27-13 completo);
  - `check_form.ps1 -Tag teste2f26` con 0 fallos;
  - Edge con B2, B3 y E (RV-02), P con la campaña pausada (AC27-16) y CSP sin violaciones.
- **E2-H05** (error de tipos en `review.py`, sin efecto en ejecución): corregido.
- **E2-H03** resuelto en la rama con `check_form.ps1 -Tag`.
- **D-R2** incorporada en ADR-0027 D27-01 y en PP-10 §3.3.
- Dictamen favorable para el cierre R0/S0. [Acta de cierre](R1-PREPARATION-E2-CLOSURE.md) preparada como **borrador**. ADR-0027 sigue *Propuesto* hasta la aceptación del responsable.
- Sin integrar en `main`; la reconciliación con HER-10b no se ha ejecutado.

**024-F.27: E2 cerrada técnicamente, exclusivamente para R0/S0** ([acta](R1-PREPARATION-E2-CLOSURE.md)):

- ADR-0027 aceptado solo para R0/S0, con D-R2.
- El responsable acepta el dictamen 024-F.26 con sus limitaciones de independencia.
- PP-10 sigue provisional; R-E2-1 a R-E2-6 y los demás pendientes antes de R1 siguen abiertos.
- La rama `work/r1-preparation-e0` queda lista para la reconciliación con HER-10b, que no está autorizada. No se integra en `main`; HER-11 y R1 siguen sin autorizar.

También siguen pendientes P10-06 y P10-10. Sin migraciones en DEV o DEMO. R1 no autorizado; Puertas B y B-R cerradas. Siguiente incremento previsto: HER-07 (sin autorizar).

**024-F.28: reconciliación de E2 y HER-10b, solo R0/S0** ([registro y dictamen](R1-RECONCILIATION-RECORD.md)), en la rama `work/r1-reconciliation`, **sin integrar en `main`**:

- `merge --no-ff` de `058fd67` sobre `d9462f1` (`5aa39ef`), sin *rebase* ni *squash*. Cadena científica única r0004 → `r0005_robust_submission` → `r0006_campaign_selector`, con 14 tablas protegidas contra TRUNCATE (SC-02, R10B-06 resuelto en su mecanismo).
- Contrato y tipos regenerados una sola vez (SC-09). REC-01 corregido (matriz de rutas). REC-02: `check_history.ps1` aprovisiona tras migrar a r0006 (R-REC-1 abierto para el procedimiento de R1).
- Las nueve verificaciones del relevo §7, cada una una sola vez y conformes. V-R1 demuestra que las huellas nuevas de D-R1 proceden solo del inventario. S0 y S1 verificados en Edge, también con la campaña pausada y una clave S1 pendiente (SC-03).
- Dictamen técnico favorable a la rama para R0/S0, sin revisión independiente. Mejoras no bloqueantes REC-03 a REC-05.
- Sin autorizar: la integración en `main`, HER-11, R1 y los datos reales.

**024-F.30: remediación acotada de la auditoría integral 024-F.29, solo R0/S0** ([registro](R1-RECONCILIATION-F29-REMEDIATION.md)), en `work/r1-reconciliation`, **sin integrar en `main`**:

- Corregidos F29-A01 (recuperación tras cierre o pausa, en el cliente), F29-A02 (caducidad y borrado de la K02 en una pestaña abierta), F29-A03 (PA-23 rechaza S1) y F29-M03 (apertura con versiones desconocidas). Pruebas T-F29-01 a T-F29-06.
- Sin migraciones, esquema, contrato ni dependencias. Huellas de D-R1 conservadas.
- **024-F.32:** en la recuperación de F29-A01, `not_stored` deja el resultado incierto y conserva la misma K02 sin prolongar su caducidad (ADR-0027, RV-02). Regresión de pausa, consulta negativa, reanudación y admisión tardía.
- F29-M01, M02, M04 y M05: deuda documentada (remediación de prioridad 1 de 024-F.29; el número «024-F.31» pasó al dictamen de Astra), no indispensable para `main` en R0/S0 y obligatoria antes de R1. Residuales R-F30-1 y R-F30-2; R-F30-3 resuelto en 024-F.32.

**024-F.34: consolidación de R0/S0 en `main`** ([acta](R1-CONSOLIDATION-CLOSURE.md)):

- El responsable aceptó los dictámenes 024-F.29, 024-F.31 y 024-F.33, las correcciones y el aplazamiento documentado.
- `main` se adelantó por avance rápido de `8849947` a `a19bee3`: E2, HER-08 a HER-10b, la reconciliación y la remediación, solo para R0/S0. Ramas históricas conservadas.
- Hallazgos aplazados: los del acta §4.
- Siguiente incremento preparado, **sin autorizar**: HER-11 ([preparación](HERMES-HER-11-PREPARATION.md)).
- Sin autorizar: R1, datos reales, migraciones en DEV o DEMO, la remediación de prioridad 1 y la ejecución de HER-11.

## Fase 04: APOLLO

| ID | Ítem | Prior. | Requisitos | PA |
|---|---|---|---|---|
| APO-01 | Modelo, canonicalización y hash | P1 | RF-17, RNF-15 | PA-09 |
| APO-02 | `apollo.wm` v0.1 (referencia) | P1 | RF-17 | PA-09 |
| APO-03 | `apollo.nc` v0.2.0-exp | P1 | RF-17 | PA-09 |
| APO-04 | Líneas base `kleene3` y `fuzzy` | P1 | RF-17, ERS §9.1 | PA-09 |
| APO-05 | Propiedades P1–P16 y escenarios S01–S15 | P1 | RF-17 | PA-09 |
| APO-06 | Adaptador DIKE y endpoints de demo | P1 | RF-17, RB-15 | PA-09 |
| APO-07 | Punto de paso científico de ADR-0019 antes de APO-01…06 | P0 para APOLLO | D-08 | Registro de decisión, rúbrica y vectores revisados |

APO-07 sigue pendiente. APO-08 sigue como propuesta, fuera del backlog operativo.

## Fase 07: HEPHAESTUS (transversal)

| ID | Ítem | Prior. | Requisitos |
|---|---|---|---|
| HEP-01 | E2E CU-01, CU-02, CU-05, CU-07 | P1 | PA-01…PA-09, PA-11 |
| HEP-02 | Accesibilidad (axe + manual) | P1 | RNF-06 |
| HEP-03 | Carga y rendimiento documentados | P1 | RNF-04, RNF-05 |
| HEP-04 | Prueba de logs sin datos sensibles | P1 | RF-13, RNF-03 |

**HEP-03 (PROMPT 009): avance parcial.** RNF-04 cumplido en el [ensayo local](performance/PROMPT-009.md): búsqueda HTTP p95 de 809,29 ms con 100.000 sociedades y diez clientes. Sin cambios de índices. Falta medir RNF-05; PA-08 queda parcial.

## Fase 08: MNEMOSYNE (transversal)

| ID | Ítem | Prior. |
|---|---|---|
| MNE-01 | Dataset cards de los generadores sintéticos | P1 |
| MNE-02 | Borrador de preregistro del experimento RF-18 | P2 |
| MNE-03 | Localización y verificación de la bibliografía (RESEARCH-METHODOLOGY §9) | P2 |
| MNE-04 | Elicitación de tablas de calidad con especialistas | P3 |

### PROMPT 026 — Preparación del piloto (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo demostración local; R1 no habilitado):**
- redacción P-v0.1 aplicada al formulario, sin cambiar códigos, estados, saltos ni huellas;
- hoja de información por capas, con todos sus marcadores pendientes;
- Q16 con el buscador nacional H11, solo en `127.0.0.1`;
- descarga anticipada del catálogo desde la guía;
- R-E2-4 resuelto.

Pendiente mínimo de R1, agrupado en A (revisiones externas), B (decisiones B-1 a B-8) y C (trabajo técnico tras las decisiones): [preparación del piloto](PILOT-026-READINESS.md) §4.

**Mejoras no esenciales** (§5):

| ID | Ítem | Prior. |
|---|---|---|
| PIL-01 | Brotli precomprimido como archivo estático en el proxy, si se publica el catálogo (19,2 MB frente a 28,5 MB) | P3 |
| PIL-02 | Formato compacto `UED-SEL v2` (10,9 MB) | P3 |
| PIL-03 | Búsqueda en un Web Worker | P3 |
| PIL-04 | Caché del catálogo por huella | P3 |
| PIL-05 | Aviso de consumo de datos en la hoja de información, si R1 usa S1 | P2 |
| PIL-06 | Prueba en un teléfono físico de gama baja | P2 |

### PROMPT 060 - Vinculación organizacional científica controlada (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo documentos; sin código, migraciones ni despliegue; R1 intacta):** [auditoría y diseño](ORG-LINKAGE-060.md), [ADR-0038](adr/0038-vinculacion-organizacional-fuera-de-linea.md) y [ADR-0039](adr/0039-criterios-de-divulgacion-por-organizacion.md) (propuestos), [borrador de P-v1.1](CONSENT-P-v1.1-DRAFT.md).

**Dictamen:**
- La hoja P-v1.0 **prevé** que el responsable, y no una cuenta de análisis, agrupe por organización y sepa con la clave a qué organización corresponde un código.
- La consulta individual es **compatible con reservas**: C-1 («con el código no se obtiene el RUC») no la hace inequívoca.
- **Hoy no hay autorización suficiente para implementar** ninguna de las dos. Lo impiden la ERS v0.8 (RB-19, PA-30 B), ADR-0031 (D31-05 y D31-06) y la falta de PIL-13.

**Hallazgo H-1:** ADR-0031 (aceptado) guarda una referencia reversible del RUC; RB-19 de la ERS v0.8, que tiene mayor jerarquía, dice que el dominio B no recoge ni agrega por RUC. La ERS no se revisó. Hace falta una revisión (D-060-1).

**PB-20 y PB-21 pasan a:**

| ID | Decisión del responsable | Recomendación |
|---|---|---|
| D-060-1 | Revisión de la ERS v0.9 (RB-19 y PA-30 B; texto propuesto en el §8) | Autorizar |
| D-060-2 | Aceptar ADR-0038 y autorizar su implementación (`r0014_linkage` ensayada, `up.sh linkage-export`, guion fuera de línea, vista de exportaciones) | Aceptar después de D-060-1 |
| D-060-3 | Alcance sobre las respuestas de P-v1.0: A) nada; B) solo el análisis por organización; C) también la consulta individual | B |
| D-060-4 | Aceptar ADR-0039 (PIL-13) como criterios provisionales | Aceptar |
| D-060-5 | P-v1.1 solo para la próxima campaña | Sí |
| D-060-6 | Enviar la pregunta 2 de V-02, ampliada | Sí |
| D-060-7 | Indicadores por organización (AGENTS.md §4.8) | Aplazar |

### PROMPT 059 - Organizaciones vinculadas en el panel privado (rama `work/her-11-sri`, sin integrar en `main`)

**Revisión previa:**
- La base guarda de cada organización solo `corpus.responses.organisation_ref`: `ORG-` más un HMAC-SHA-256 del RUC con `RESEARCH_FORM_ORG_KEY`. Es un cálculo de un solo sentido, fuera de las respuestas. Nunca se guardan el RUC ni el nombre.
- El recorrido de la clave: la API la usa para calcular la referencia, y el responsable la custodia sin conexión (R-14).
- Ningún rol lee la columna ni existe ninguna función de vinculación (ADR-0031 D31-05, aceptado). Los microdatos nunca sirven la referencia (ADR-0036).
- La hoja P-v1.0 aceptada dice: «THEMIS no guarda ni el RUC ni el nombre», «se guarda aparte de sus respuestas y ninguna cuenta de análisis puede leerlo» y «no se publicarán resultados por organización sin controles de privacidad aprobados».

**Hecho (R1 en curso; ninguna respuesta, campaña, consentimiento, instrumento ni clave tocados; sin migraciones):**
- **Sección `/admin/organizaciones`**, con sesión, rol y auditoría `research.panel_read` como las demás. Muestra:
  - las respuestas vinculadas y las organizaciones distintas (totales de r0012);
  - el máximo posible de participaciones en una misma organización (vinculadas − distintas + 1), que demuestra sin leer la referencia cuándo ninguna llega al umbral de 10;
  - V18 y V20 con su procedencia, sobre todas las respuestas y una variable cada vez;
  - la tabla de alcance, con lo disponible y lo bloqueado.
- **Microdatos:** la tarjeta «Organización vinculada» de cada cuestionario muestra el estado (de V18 y P18; con la instantánea H11, `P18 = derived` solo se admite con una organización válida del listado), el tipo y la actividad registrada. Si no hay vinculación, dice «Sin organización vinculada».
- **«Territorio y organizaciones»** pasa a llamarse «Territorio».

**Bloqueado, con su motivo:**

| Elemento | Motivo | Qué haría falta |
|---|---|---|
| Nombre, RUC, provincia de la organización y enlace a su ficha, en el módulo y en el visor individual | Exige leer `organisation_ref` y tener la clave en el panel: lo prohíben D31-05, ADR-0036 y R-14. Además, P-v1.0 promete que no se guardan ni el RUC ni el nombre | Decisión del responsable, un ADR que sustituya D31-05 y esa parte de ADR-0036, una revisión jurídica y ética de si P-v1.0 cubre esta consulta y, si no la cubre, una hoja nueva **solo para quienes participen después**. Nunca retroactivamente |
| Buscador y paginación de organizaciones vinculadas | No hay lista que buscar sin la clave | Lo mismo |
| Participaciones por organización | Agrupar por la referencia exige una función nueva sobre la columna (D31-05) y los criterios de divulgación por organización (PIL-13) | Un ADR, PIL-13 y una migración ensayada |
| Indicadores laborales por organización | AGENTS.md §4.8: autorización de fase, una revisión de la ERS (RB-08, RB-13, RB-19) y un ADR, más la validación metodológica, ética, jurídica y de privacidad | Esa secuencia completa |

| ID | Ítem | Prior. |
|---|---|---|
| PB-20 | Decidir si el responsable debe poder ver la organización de cada respuesta y, en su caso, el ADR que sustituya D31-05 (dónde vive la clave, quién la usa, qué se registra) | P2, del responsable |
| PB-21 | Criterios de divulgación por organización (PIL-13) antes de cualquier recuento o indicador por organización | P2 |

### PROMPT 058 - Rediseño del panel privado por secciones (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (R1 en curso; ninguna respuesta, campaña, consentimiento, instrumento ni clave tocados; sin migraciones):** [ADR-0037](adr/0037-panel-privado-por-secciones-y-script-propio.md) (propuesto).
- **Panel:** acceso nuevo; menú lateral plegable y barra superior; doce secciones en páginas propias, cada una con sesión, rol y auditoría (ver [README del piloto §10](../deploy/pilot-s1/README.md)); sistema de diseño en `themis.admin.design` (SVG generado en el servidor, tema claro u oscuro, impresión A4).
- **Script propio** de mejora progresiva y fuentes Outfit servidas por el panel; la política de contenido añade solo `script-src 'self'` y `font-src 'self'`.
- **Sin cambios de reglas:** mismos denominadores, estados, supresión (§13.2) y derivaciones de 056; microdatos con la separación de ADR-0036.
- **Operación:** `up.sh admin-update` (solo el panel, sin migraciones), constancia de `restore-check` junto al respaldo, constancia de `up.sh start` y la revisión desplegada. El README §11 se corrige con la configuración de encendido y apagado REPORTADA por el responsable.

| ID | Ítem | Prior. |
|---|---|---|
| PB-18 | Aprobar o rechazar ADR-0037 (script propio en el panel) | P1, del responsable |
| PB-19 | Decidir si AGENTS.md §1 admite el lema «..And justice for all» en el acceso del panel privado (hoy dice «no uses eslogan») | P2, del responsable |

### PROMPT 057 - Microdatos del responsable y exportación cifrada (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (R1 en curso; ninguna respuesta tocada):** [ADR-0036](adr/0036-microdatos-del-responsable-y-exportacion-cifrada.md) (propuesto).
- **Migración científica `r0013_microdata`** y rol `research_microdata`; ver [DATA-MODEL](DATA-MODEL.md).
- **Panel privado:** `/admin/microdatos`, cada cuestionario con un seudónimo, solo para las cuentas de `THEMIS_ADMIN_MICRODATA_ACCOUNTS` (hoja P-v1.0). Cada lectura queda auditada.
- **Exportación cifrada** por SSH (`up.sh microdata-export`): CSV y diccionario cifrados con gpg, sellados con su SHA-256 y marcados como obsoletos tras un retiro (`up.sh microdata-status`).
- **Corrección:** `hermes_obs.suios.build_sgdpn` ya no falla con una fila más corta que la columna del número.
- **Prueba de actualización** r0011 → r0012 → r0013 sobre un clúster con datos sintéticos (`scripts/research/check_upgrade.ps1`).

| ID | Ítem | Prior. |
|---|---|---|
| PB-17 | Aprobar o rechazar ADR-0036 | P1, del responsable |
### PROMPT 056 - Panel científico de R1 y seguimiento público (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (R1 en curso; ninguna respuesta tocada):**
- **Migración científica `r0012_panel_distributions`:** solo funciones y permisos; ver [DATA-MODEL](DATA-MODEL.md).
- **Panel privado:** todas las preguntas cerradas de S1 con los denominadores del §13.2 del protocolo, el embudo (eventos, no personas) y los componentes de evidencia E1 a E4 y CD-3 a CD-5. Son **exploratorios**, privados y nunca publicados. CD-1 y CD-2 no están revisados para S1 v0.4.
- **Seguimiento público de R1** en `/observatorio`: cifra redondeada a la decena inferior, sin resultados.
- **Fichas del directorio:** «Sin información suficiente para generar indicadores laborales», con el contrato `THEMIS-LABOUR-ORG v1` y su compuerta (`hermes_obs.labour`: mínimo de 10 y supresión complementaria), sin ningún dato de R1.

| ID | Ítem | Prior. |
|---|---|---|
| PB-14 | Función T/I/F formal (APO-07/APO-08, RF-39, ADR-0034) antes de usar las medidas exploratorias fuera del panel | P1 |
| PB-15 | Revisar CD-1 y CD-2 para S1 v0.4 (`uninvoiced_services`) | P2 |
| PB-16 | Publicación de indicadores por organización: acta, revisión metodológica, ética y jurídica (PIL-13) | P2, del responsable |

### PROMPT 053 - R1 lista para abrir y panel privado de investigación (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (sin datos reales; R1 cerrado hasta el acta del responsable):** [procedimiento único R1-OPENING](R1-OPENING.md) y [ADR-0035](adr/0035-apertura-r1-por-el-responsable-y-panel-privado.md) (propuesto).
- **Versiones congeladas:** `THM-*-S1-v1.0` con los ítems de S1 v0.4 y sus anclajes reales; gemelo `THM-CHECK-*-S1-v1.0`.
- **Hoja P-v1.0** sin marcadores (huella `c4b8a26c…0fe4`).
- **Avisos públicos** ligados al estado real de la campaña.
- **Apertura** por el responsable con `up.sh open-r1`; plazo de retiro con `close-r1`.
- **Panel privado** `themis.admin` (127.0.0.1:13270, túnel SSH): agregados, progreso hacia 400, retiros, respaldos, salud y exportación agregada auditada.
- **Migración del dominio A** `0013_research_admin` (rol `research_admin`). Se aplica en el servidor del piloto con `up.sh update`; **nunca en DEV ni DEMO**.

Verificado con `check_real_profile.ps1` (perfil `real_check` desechable, 0 fallos), las pruebas de la API y la web, y la batería del dominio A.

| ID | Ítem | Prior. |
|---|---|---|
| PB-10 | Hoja v1.0 aplicada (P-v1.0) | `hecho` en 053 |
| PB-11 | Acta R1 y apertura con `up.sh open-r1` ([R1-OPENING §3](R1-OPENING.md)); decisiones X-1 a X-3 (§2) | P0, del responsable |
| PB-12 | Aceptar ADR-0035 (elimina la segunda persona aprobadora R-7 y D-5) | `hecho`: aceptado en 053-A |
| PB-13 | RR-053-1 y RR-053-2: rol `research_monitor` (`r0011_panel_monitor`) y redes internas del panel | `hecho` en 053-A |

### PROMPT 048 — Preparación de R1 con vinculación empresarial (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (sin datos reales; R1 cerrado):** [expediente único R1-DOSSIER-048](R1-DOSSIER-048.md), con:
- la auditoría de identificación;
- el estado de RC1 y R1;
- las solicitudes ética y jurídica listas para enviar;
- la hoja v1.0 propuesta, sin aplicar;
- los criterios de publicación del observatorio;
- los pendientes clasificados, las decisiones y el cronograma.

Verificado en el servidor (bucle local y respuestas ficticias):
- R-E2-5 cerrada (volcado sin RUC, K02, códigos ni claves);
- ninguna IP en los registros.

Dos hallazgos corregidos:
- `--log-driver none` en los contenedores de `backup.sh` que llevan datos (`5db999d`);
- `ForwardToSyslog=no`, comprobado por `up.sh` (`d046d17`).

| ID | Ítem | Prior. |
|---|---|---|
| PB-09 | Decisiones D-1 a D-9 de [R1-DOSSIER-048 §7](R1-DOSSIER-048.md). **28-12-2026:**<br>• D-8 aceptada.<br>• D-4 mantenida provisionalmente, sujeta a la revisión jurídica.<br>• Solicitudes ética y jurídica definitivas, con la lista exacta de adjuntos (§3), generados fuera del repositorio y sin enviar.<br>• D-1 y D-9 siguen pendientes. | P0 antes de R1 |
| PB-10 | Aplicar la hoja v1.0 (§4) en el incremento de congelamiento (R-6) | P0 antes de R1 |

Sin cambios de esquema, migraciones, contrato, dependencias, preguntas ni textos versionados.

### PROMPT 043 a 045 — Servidor del piloto en Azure y dominio propio (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (sin datos reales; R1 cerrado; piloto sin desplegar):** servidor existente preparado por SSH, con los pasos de `cloud-init.yaml` (Docker, journald a 30 días, UFW solo con el 22, custodia vacía y swap). Código transferido sin `push` e imágenes construidas. Dominio `themis.jorgeandres.dev` configurado y Caddy validado. Discrepancia `H11-028`/`H11-030` resuelta en 046 con `H11-CAMP-045` ([registro](AZURE-PILOT-SERVER-043-045.md)).

| ID | Ítem | Prior. |
|---|---|---|
| PB-07 | Decisiones P-1 a P-6 del [registro §5](AZURE-PILOT-SERVER-043-045.md). **046:** P-1 a P-6 decididas; solo falta la firma del acta H11-PUB-042 (F-1 de [R1-RESOLUTION-042 §7.4](R1-RESOLUTION-042.md)) | P0 antes de publicar el piloto |
| PB-08 | ~~Escapar los puntos del dominio en la reescritura de `Origin` del `Caddyfile`~~ **Hecho en 046:** comparador exacto `@same_origin`, probado en el servidor | P2 |

**046:**
- C-03 (PB-04) implementado en `/fuentes`, con el texto aprobado en P-3;
- `H11-CAMP-045` fijado;
- acta H11 en su versión final, pendiente de firma;
- custodia instalada en el servidor;
- ensayo completo en el servidor, bucle local y respuestas ficticias ([registro §6](AZURE-PILOT-SERVER-043-045.md));
- bloqueos reclasificados en A, B y C, con una sola lista de decisiones ([R1-RESOLUTION-042 §7](R1-RESOLUTION-042.md)).

043 a 045, sin cambios de código. 046 cambia solo la web (una página estática y tres enlaces), el `Caddyfile` y `up.sh check`. En ningún caso cambian el esquema, las migraciones, el contrato, las dependencias, las preguntas ni los textos versionados.

### PROMPT 042 — Resolución consolidada de las decisiones de R1 (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo documentación; sin datos reales; R1 cerrado):**
- **Decisiones R-01 a R-17 registradas** ([R1-RESOLUTION-042](R1-RESOLUTION-042.md)). ADR-0030 a ADR-0033 pasan a *Aceptado*; las cuestiones abiertas quedan en §1.2.
- **R-06:** los códigos `SYN-V18-*` y `SYN-V20-*` se conservan, con su fundamento.
- **R-14:** reglas de secretos, que corrigen la destrucción de `RESEARCH_FORM_ORG_KEY` por campaña.
- **Documentos preparados:**
  - [acta H11 para la firma](H11-PUBLICATION-ACT-042.md), con el flujo corregido y el aviso de fuentes;
  - [paquete de validaciones externas](R1-EXTERNAL-VALIDATIONS-042.md);
  - [guía CP-10](CP-10-GUIDE-042.md);
  - [procedimiento de Azure](AZURE-DEPLOYMENT-042.md);
  - [complemento del prerregistro](MNEMOSYNE-PREREGISTRATION-S1-R1-ADDENDUM-DRAFT.md).

Sin cambios de código, esquema, contrato, preguntas ni textos.

| ID | Ítem | Prior. |
|---|---|---|
| PB-04 | ~~Aviso de fuentes estático en la web (acta H11 §5)~~ **Hecho en 046** (`/fuentes`, autorizado en P-4) | P0 antes de publicar el piloto con el texto completo |
| PB-05 | Cuentas nominales: regla de `sudo` y ensayo de la contraseña propia del aprobador (C-07) | P1 antes de R1 |
| PB-06 | ~~Comprobar que el respaldo y la recuperación del piloto conservan y reaplican el diario de retiro (C-08)~~ **Hecho en 042-A**: C-08 confirmado y corregido ([R1-RESOLUTION-042 §1.5](R1-RESOLUTION-042.md)). Falta el ensayo en el servidor, dentro de C-04 | P0 antes de R1 |

**042-A (rama `work/her-11-sri`, sin integrar en `main`):**
- C-08: diario de retiro duradero en el piloto, copia cifrada con cada respaldo y cada `up.sh withdraw`, y recuperación que lo reaplica antes de reabrir (`deploy/pilot-s1/backup.sh`, `up.sh`);
- comprobaciones F-2 a F-7 de la fuente H11, con consulta de solo lectura autorizada de las 24 fichas ([acta H11 §4](H11-PUBLICATION-ACT-042.md)). El acta sigue sin firmar.

Sin cambios de esquema, migraciones, contrato, dependencias, preguntas ni textos versionados.

### PROMPT 041 — Puerta B técnica: perfil de datos reales (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (sin datos reales; R1 cerrado):** [ADR-0033](adr/0033-perfil-de-datos-reales-puerta-b.md) propuesto, con los siguientes elementos:
- `r0010_dataset_profile`: el perfil de la base lo fija y lo impone la propia base;
- perfiles `real_check` (verificación desechable) y `real_r1`, separados del sintético;
- gemelo `THM-CHECK-INSTR-S1-v0.4` de S1 v0.4 con P-v0.8;
- códigos de retiro `THM-RET-`;
- apertura real solo con el acta R1 registrada por el aprobador;
- `real_campaign.py`, una orden y un rol por paso;
- `up.sh` con `THEMIS_PILOT_PROFILE=real_r1`, que no arranca sin versiones congeladas y nunca abre la campaña;
- `backup.sh`, que comprueba el perfil del volcado antes de restaurar;
- configuración de Azure (`deploy/pilot-s1/azure/`);
- [borrador del acta de publicación H11 con L-1](H11-PUBLICATION-ACT-DRAFT.md), sin aprobar.

Sin cambios en las preguntas, los textos ni el contrato. [Lista única de decisiones, validaciones y activación](R1-PUERTA-B-041.md).

| ID | Ítem | Prior. |
|---|---|---|
| PB-01 | Congelar las versiones reales (B-6), sus anclajes y el gemelo en la web (§4, paso 1) | P0 antes de R1 |
| PB-02 | Cuentas nominales para operador y aprobador en el servidor (B-07) | P1 antes de R1 |
| PB-03 | Decidir los códigos `SYN-V18-*` y `SYN-V20-*` de la instantánea H11 (R-06) | Decidido en 042: se conservan ([§1.3](R1-RESOLUTION-042.md)) |

### PROMPT 035 — Ajustes focalizados del cuestionario (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; respuestas sintéticas):** `SYN-INSTR-S1-v0.4` con «servicios prestados sin factura acordada» en Q5 (ADR-0032 D32-14) y texto P-v0.7 (D32-15). Sin migraciones ni cambios del contrato. [Registro §10](PILOT-030-RC1.md).

| ID | Ítem | Prior. |
|---|---|---|
| PIL-20 | Ratificar en CP-10 la categoría `uninvoiced_services` y el «No aplica» de los décimos y las utilidades (texto P-v0.8, 036) | P1 antes de R1 |

### PROMPT 033 — Cierre técnico de RC1 (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; respuestas sintéticas):** perfil público local, texto de la organización con «Más ayuda» sobre el código HMAC, textos sin códigos internos, avisos de datos, consentimiento P-v0.6 con el uso futuro en indicadores y clasificaciones, favicon (PIL-11), [lista única de condiciones de R1](R1-LAUNCH-CONDITIONS.md) y comparación única de alojamiento con USD 0. [Registro §9](PILOT-030-RC1.md). **Desarrollo funcional de RC1 congelado.**

| ID | Ítem | Prior. |
|---|---|---|
| ORG-01 | Indicadores y clasificaciones de organizaciones: ERS nueva, ADR que sustituya en lo pertinente a ADR-0028 y autorización de fase (grupo F de las condiciones) | Sin autorizar; en paralelo a R1 |
| ORG-02 | **037 (rama `work/ranking-prototype`):** [propuesta metodológica](RANKING-METHODOLOGY-PROPOSAL.md) y prototipo `research/ranking/` con datos ficticios, aislado, sin puntuación compuesta. Decisiones abiertas D-RK-01 a D-RK-06 | Hecho como propuesta; no integrado |
| ORG-03 | **038 (rama `work/ranking-prototype`):** Ranking Explorer experimental en `/ranking-prototype` (panel, mapa de calor territorial, explorador, fichas y comparador) sobre el conjunto ficticio de `ranking_proto.export`; solo local (127.0.0.1:13251), interno en el perfil público, sin API científica ni respuestas reales; lente neutrosófica reservada, sin fórmula. D-RK-01 a D-RK-06 siguen abiertas | Prototipo local; no integrado ni publicado |
| ORG-04 | **039 (rama `work/hermes-open-data`):** [observatorio laboral experimental](HERMES-OPEN-DATA-OBSERVATORY.md) en `/observatory` con datos oficiales abiertos (SCVS, INEC ENEMDU y REESS, IESS y SRI; MDT solo en custodia por licencia no declarada). Descarga manual bajo una excepción limitada a §4.6, con custodia y manifiestos fuera del repositorio; solo local (127.0.0.1:13252) y sin enlace con RC1 ni con respuestas piloto o sintéticas. [ADR-0034](adr/0034-observatorio-datos-abiertos.md) Propuesto. Indicadores THEMIS «Pendiente de datos del estudio»; D-RK-01 a D-RK-06 siguen abiertas. **039-A:** [organizaciones sociales](HERMES-OPEN-DATA-SUIOS.md) del SUIOS (Ministerio de Gobierno), con los complementos SDH 2022 y SGDPN; enlace solo por RUC exacto y coincidencias por denominación nunca fusionadas. La licencia del SUIOS no está declarada y su exposición local queda pendiente de decisión (DV-039A-01) | Prototipo local; no integrado ni publicado |

### PROMPT 032 — Interfaz pública del piloto (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0):** portada pública, perfil `THEMIS_PUBLIC_PROFILE=pilot` (módulos internos con 404 y fuera del menú en el piloto), referencias corregidas (S1, catálogo real del SRI frente a respuestas sintéticas, estado sin R1) y alternativas de alojamiento con USD 0. [Registro §8](PILOT-030-RC1.md). Sin cambios en el cuestionario.

### PROMPT 031 — RC1: redacción y experiencia de uso (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; respuestas sintéticas):** texto P-v0.5, con redacción en presente, pasado o neutral según una respuesta local de la guía que no se envía (D32-12), y los cuatro beneficios de uno en uno (D32-13). Sin cambios en el instrumento, el esquema ni el contrato. [Registro §7](PILOT-030-RC1.md). **Diseño y funciones congelados.**

| ID | Ítem | Prior. |
|---|---|---|
| PIL-19 | Ratificar en CP-10 la pregunta local «¿Sigue en ese trabajo?» o sustituirla por una variable registrada | P1 antes de R1 |

### PROMPT 030 — THEMIS RC1 (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; respuestas sintéticas; sin desplegar ni publicar):** [ADR-0032](adr/0032-instrumento-s1-v03-rc1.md) propuesto; `SYN-INSTR-S1-v0.3` (ocupación CIUO 08 por subgrupo, V06a derivada de V05 = Sí, décimos y utilidades); catálogo `SYN-CAT-CIUO08` y mapa `SYN-MAP-DPA2026` externos; pantalla «Beneficios laborales»; mapa de píxeles; texto P-v0.4; perfil de Internet deshabilitado por omisión, con comprobación, respaldo, restauración y actualización. Sin migraciones ni cambios del contrato. [Registro, verificación y condiciones](PILOT-030-RC1.md). **Congelamiento de funciones tras RC1.**

| ID | Ítem | Prior. |
|---|---|---|
| PIL-16 | Revisión metodológica de los sinónimos CIUO y de los términos de búsqueda CIIU (B-7) | P1 antes de R1 |
| PIL-17 | Comprobaciones en el servidor: HTTPS, `up.sh check`, recuperación completa desde un respaldo y teléfono físico | P0 antes de abrir el piloto |
| PIL-18 | Licencias del INEC para la CIUO y la cartografía (además de la DPA) | P0 antes de R1 |

### PROMPT 029 — Referencia empresarial interna y catálogo DPA 2026 (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; respuestas sintéticas):** [ADR-0031](adr/0031-referencia-empresarial-y-catalogo-dpa.md) propuesto; `SYN-INSTR-S1-v0.2`; catálogo `SYN-CAT-DPA2026` externo; `r0009_organisation_ref`; campo `organisation` del contrato; hoja P-v0.3. [Registro y condiciones](PILOT-029-S1.md).

| ID | Ítem | Prior. |
|---|---|---|
| PIL-13 | Criterios de privacidad y divulgación por organización (umbral, supresión, sin rankings) antes de cualquier análisis | P0 antes de R1 |
| PIL-14 | Custodia, rotación y destrucción de `RESEARCH_FORM_ORG_KEY` (D-24, D-26) | P0 antes de R1 |
| PIL-15 | Prueba de actualización r0008 → r0009 en un clúster existente | P2 |

### PROMPT 028 — Piloto S1 con el buscador nacional (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; respuestas sintéticas; sin desplegar ni publicar):**
- [ADR-0030](adr/0030-catalogo-h11-en-campana-s1-piloto.md), propuesto e implementado por autorización de 028;
- `r0008_h11_selector`;
- apertura de la campaña S1 con el pin H11 y el acta;
- web con regla de publicación condicionada (`X-Themis-Public` y `THEMIS_H11_PUBLICATION_ACT`);
- hoja S1 P-v0.2;
- `check_form.ps1 -Variant H11`;
- `deploy/pilot-s1/`.

[Registro y condiciones para participantes reales](PILOT-028-S1.md) §5.

| ID | Ítem | Prior. |
|---|---|---|
| PIL-11 | Favicon (resuelto en 033 con `app/icon.svg`) | Hecho |
| PIL-12 | Prueba de extremo a extremo de la marca pública con Caddy real | P1 en el primer despliegue |

### PROMPT 027 — Última preparación técnica del piloto (rama `work/her-11-sri`, sin integrar en `main`)

**Hecho (solo R0/S0; R1 no habilitado):**
- `r0007_operator_purge` y el comando `research-operate` (R-E2-1 y R-E2-2 resueltos para R0/S0; cierre del plazo de retiro según D-24);
- versión del texto P-v0.1 con huella registrada;
- `ciiu_check.py`;
- CSP en el prototipo;
- despliegue de demostración sintética en `deploy/pilot-demo/`, no desplegado.

[Registro y decisiones B-1 a B-8](PILOT-027-DECISIONS.md).

**Pendiente:**

| ID | Ítem | Prior. |
|---|---|---|
| PIL-07 | Ejecutar `ciiu_check.py` sobre el archivo CIIU 4.1 V2 que descargue el responsable y ampliar los términos de Q4 (B-7) | P1 |
| PIL-08 | Validar el `Caddyfile` y fijar el digest de Caddy en el primer despliegue (B-1) | P1 |
| PIL-09 | Rotación de las líneas agregadas a los 30 días en el servidor de R1 (P10-10) | P1 antes de R1 |
| PIL-10 | Probar la actualización de un clúster r0006 existente a r0007 | P2 |

### Planificación documental R0 (fuera del backlog operativo)

| ID | Alcance documental | Estado |
|---|---|---|
| MNE-05 | Protocolo científico y borrador de preregistro | `cerrado` en 024-B.1.5, exclusivamente para el diseño documental R0 en S0 |
| MNE-06 | Diccionario de variables y catálogo territorial verificado | `cerrado` en 024-B.2.6, exclusivamente para el diseño documental R0 en S0 |
| MNE-07 | Instrumento y consentimiento | `cerrado` documentalmente en 024-B.4, exclusivamente para R0/S0; condiciones previas al congelamiento en el acta |
| MNE-08 | Generador y validación de respuestas sintéticas (RF-42, PA-16) | `cerrado` técnicamente en 024-B.6.5, exclusivamente para R0/S0 ([acta](MNEMOSYNE-MNE-08-CLOSURE.md)); RF-42 parcial, PA-16 sin acreditar, instrumento sin congelar para R1 |

**PROMPT 024-B.1 — MNEMOSYNE MNE-05 (protocolo científico y preregistro).** Autorizado expresamente por el responsable el 16-12-2026, con alcance exclusivamente documental y ejemplos sintéticos. Entregables: [protocolo científico v0.1](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md), [borrador de preregistro R0](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md) y [registro de cumplimiento OV-05-01 a OV-05-11](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md). Ninguna observación se declara cerrada: OV-05-02, OV-05-04, OV-05-07, OV-05-08 y OV-05-11 dependen además de MNE-06, MNE-09 o R1; IR-A1 y HR-A2 se resuelven de forma coordinada en MNE-07. MNE-06 y MNE-07 no se inician sin autorización expresa.

**PROMPT 024-B.1-R y 024-B.1.1.** La revisión independiente 024-B.1-R dictaminó **NO APROBADO** (comunicado por el responsable; informe no versionado). En 024-B.1.1 se corrigieron los tres entregables: clasificación de la afiliación (último estado y trayectoria), configuraciones CD-1 a CD-5, denominadores, matriz única pregunta → análisis → tabla (T-01 a T-16), divulgación por línea, regla provisional de parada, S0 sin V18, secuencia de autorizaciones, matriz PP-01 a PP-10 y una propuesta de traspaso de verificación de observaciones. En ese punto, PP-01 a PP-10 y el traspaso seguían pendientes de ratificación.

**PROMPT 024-B.1.2 y 024-B.1.3.** La verificación independiente 024-B.1.2 dictaminó **NO APROBADO** (comunicado por el responsable; informe no versionado). En 024-B.1.3 se corrigieron CD-2 y CD-4 con matrices exhaustivas, el estado AB y las bases nulas, SA-03, HE-2, HE-4, la correspondencia con T-01 a T-16, la notación sin barras verticales, la regla A′ y la secuencia de 12 pasos, con casos sintéticos de escritorio (protocolo, anexo C). El responsable ratificó PP-02, PP-07, PP-08, PP-09 y el traspaso de OV-05-02, 04, 06, 07, 08, 10 y 11, y adoptó provisionalmente A′ (PP-03); la ratificación es metodológica para el diseño R0 y no autoriza actividades reales. PP-11 y PP-12 se incorporaron como propuestas.

**PROMPT 024-B.1.4 y 024-B.1.5.** El autor comunicó y aceptó el dictamen independiente **APROBADO CON OBSERVACIONES** y autorizó el cierre documental **solo para R0/S0** tras las precisiones finales. El protocolo consolida 81 casos de escritorio y la cobertura de las 24 combinaciones de CD-2. El [registro de cumplimiento](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md) conserva las condiciones trasladadas y las verificaciones pendientes. Los insumos de MNE-06 constan en las §§21.1–21.2 del protocolo; su inicio requiere autorización expresa y su cierre requiere el catálogo territorial oficial verificado.

**PROMPT 024-B.2 — MNEMOSYNE MNE-06 (diccionario de variables).** Autorizado expresamente por el responsable el 16-12-2026, con alcance documental y sintético para R0/S0. Entregables: [diccionario de variables v0.1](MNEMOSYNE-DATA-DICTIONARY-v0.1.md), [especificación del catálogo territorial v0.1](MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md) y [registro de cumplimiento OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md). El catálogo oficial candidato (Clasificador Geográfico Estadístico 2025, INEC) no se consultó ni se importó: OV-06-04 sigue pendiente y bloquea el cierre. OV-06-12 a OV-06-14 quedan condicionadas a S1. PP-04, PP-05, PP-06 y PP-13 se presentan para ratificación. MNE-06 sigue `en curso`; MNE-07 no se inicia sin autorización expresa.

**PROMPT 024-B.2.1 y 024-B.2.2 — Consolidación de MNE-06.** El responsable aportó localmente la DPA 2026 (fuente estructurada principal), el CGE 2026 (complementaria; 31-12-2025 como fecha de referencia), la CIIU 4.1 V2, el Acuerdo MDT-2025-195 (SBU 2026 = USD 482), el Decreto 538 y las publicaciones INEC de regiones; THEMIS no consultó portales. Se verificaron 24 provincias, 222 cantones regulares, unidades 90 separadas (discrepancia DPA/CGE de Sinaí-Cuchaentza sin resolver), Costa 7 / Sierra 10 / Amazonía 6 / Insular 1 y la equivalencia Insular ↔ Galápagos. Se ratificaron PP-04, PP-05, PP-06 y PP-13; se autorizaron NS en V07, la agrupación THEMIS de 12 grupos de la CIIU para V03 y los criterios de D-28 (límites propuestos, aprobación final pendiente). Los catálogos derivados quedan locales, fuera del repositorio, hasta verificar las condiciones de reutilización. MNE-06 sigue `en curso`, preparado para verificación independiente; MNE-07 no se inicia.

**PROMPT 024-B.2.3 y 024-B.2.4 — Revisión y remediación de MNE-06.** La revisión independiente 024-B.2.3 dictaminó **APROBADO CON CORRECCIONES** (comunicado por el responsable; informe no versionado). En 024-B.2.4 se corrigieron H-01 a H-11: `act_g11` sin inferir la categoría jurídica de trabajo doméstico ni modalidad; discrepancias de Sinaí-Cuchaentza, `160167` y homonimia «MORONA» documentadas sin reasignación; regla SE/AB por condición de presentación, coherente con el protocolo cerrado; zonas 90 nunca seleccionables; alias sin códigos parroquiales; huellas completas de las diez fuentes; Marco Maestro SIEH 2021 excluido como referencia normativa; correspondencias de códigos; regla V03-AGG (propuesta PP-14); sin rutas personales. El responsable autorizó para R0: múltiplos exactos del SBU (D-28; valor y año de R1 antes del piloto), exclusión de M02, V14_nn solo con trazabilidad, S0, 12 grupos de V03, provincia y cantón opcionales, `k = 10` necesario y no suficiente, y catálogos fuera del repositorio. Casos de escritorio: DD-01 a DD-58 y TS-01 a TS-19. MNE-06 sigue `en curso`, pendiente de verificación focalizada y autorización de cierre; MNE-07 no se inicia. Detalle en el [registro OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md).

**PROMPT 024-B.2.5 y 024-B.2.6 — Cierre de MNE-06.** La verificación independiente focalizada 024-B.2.5 emitió dictamen favorable con siete observaciones no bloqueantes (comunicado por el responsable; informe no versionado). El responsable lo aceptó y autorizó el **cierre documental solo para R0/S0**. En 024-B.2.6 se registró la correspondencia de identificadores de 024-B.2.3 aportada por el responsable y se corrigieron tres erratas (referencia de M02 al preregistro §7, rótulo de la tabla de estados no sustantivos y alcance de la reproducción literal de tablas). OV-06-01 a OV-06-11 y la parte S0 de OV-06-14 quedan satisfechas documentalmente; OV-06-12, OV-06-13 y el resto de OV-06-14, condicionadas a S1; las verificaciones pendientes, trasladadas a MNE-07, MNE-08, MNE-10 y a las condiciones del depósito y del piloto. PP-14 sigue pendiente de aprobación y CP-12, de verificación formal. Commit local documental, sin push; fuentes y catálogos derivados fuera del repositorio. **MNE-07 no se inicia sin autorización expresa.**

**PROMPT 024-B.3 — Diseño documental MNE-07.** El responsable autorizó el alcance R0/S0. Entrega: [instrumento](MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md), [consentimiento](MNEMOSYNE-CONSENT-S0-v0.1.md), [trazabilidad](MNEMOSYNE-MNE-07-TRACEABILITY.md), [protocolo cognitivo](MNEMOSYNE-MNE-07-COGNITIVE-PROTOCOL.md), [casos sintéticos](MNEMOSYNE-MNE-07-SYNTHETIC-CASES.md), [registro OV-07](MNEMOSYNE-MNE-07-OBSERVATIONS-COMPLIANCE.md), [decisiones](MNEMOSYNE-MNE-07-PENDING-DECISIONS.md) y [huellas](MNEMOSYNE-MNE-07-SHA256.txt). PP-01 y PP-11 se presentan para ratificación. Revisión independiente, jurídica y experta pendientes; CP-10 no autorizado. No se inicia MNE-08.

**PROMPT 024-B.3.1 y 024-B.3.2 — Revisión y remediación de MNE-07.** El dictamen independiente fue **APROBADO CON CORRECCIONES**. La remediación documenta H-01 a H-05, registra PP-01 y PP-11 ratificadas para R0 y amplía el inventario a 43 casos de escritorio (11 nuevos, 7 corregidos, 25 sin cambios). Véase [OV-07, §4](MNEMOSYNE-MNE-07-OBSERVATIONS-COMPLIANCE.md#4-remediación-024-b32-y-evidencia-para-la-verificación-focalizada). MNE-07 sigue en curso; faltan verificación independiente focalizada y autorización expresa de cierre. D-19, D-24, D-25, D-26 y las revisiones jurídica, ética, experta y cognitiva siguen pendientes; MNE-08 no se inicia.

Los demás ítems de la [planificación v0.8](ATHENA-v0.8-PLANNING.md#1-backlog-propuesto), incluidos HER-07 a HER-10, siguen propuestos. La activación no incorpora nuevos incrementos al backlog operativo. Puertas B y B-R cerradas.

**PROMPT 024-B.3.3-R y 024-B.4 — Cierre documental de MNE-07.** El responsable aceptó el dictamen independiente **APROBADO CON OBSERVACIONES** y autorizó el cierre para R0/S0. Se verificaron H-01 a H-05, 43 casos de escritorio, las siete huellas y 28 documentos protegidos. PP-01 y PP-11 ratificadas para R0. El [acta de cierre](MNEMOSYNE-MNE-07-CLOSURE.md) registra OV-07-01 a OV-07-18 y la condición expresa de armonizar V12/Q13 y V14/Q15.01 mediante un cambio documental autorizado antes del congelamiento. Revisiones jurídica, ética, experta y cognitiva pendientes. MNE-08 no iniciado.

**PROMPT 024-B.5 y 024-B.6 — Recuperación en CASA e inicio de MNE-08.** El responsable autorizó MNE-08 exclusivamente dentro de R0/S0, conforme a RF-42 y PA-16. Como el [acta §1](ATHENA-ERS-v0.8-APPROVAL.md#1-alcance-exacto-de-la-aprobación), nivel 3, exige D-17 y D-18, el responsable decidió el 16-12-2026:

- **D-17:** canal A (formulario propio) como principal y canal C (importación de un archivo sintético) para la validación sintética. El canal de R1 se confirma antes de la Puerta B-R; B no se usa.
- **D-18:** base de datos separada para el corpus, con roles y respaldos propios, que se concretará en el ADR HER-04, todavía sin redactar.
- El código se ubica de forma provisional en `research/mnemosyne/`, aislado, solo con la biblioteca estándar y sin persistencia.

El acta no se modifica. Entregables: [registro de validación](MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md) (140 pruebas aprobadas en 024-B.6) y [propuesta de armonización HARM-01/HARM-02](MNEMOSYNE-MNE-08-HARMONIZATION-PROPOSAL.md), pendiente de autorización. RF-42 queda **parcial** y **PA-16 no se declara satisfecha**.

**PROMPT 024-B.6.1 — Armonización del instrumento sintético.** El responsable aprobó **HARM-01** (V12 alineado con Q13: incluye pagos únicos vencidos; NA solo cuando se sabe que no hubo vencimientos en la ventana) y **HARM-02 con la opción A** (V14_01 con `included` y `not_included`; `receives` y `not_receives` retirados y no reutilizables).

- Las decisiones constan en el [complemento S0 v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md). MNE-05, MNE-06 y MNE-07 quedan intactos.
- El instrumento sintético pasa a `SYN-INSTR-S0-v0.2`, con huella `c8c487dd…a6f8`; la v0.1 queda retirada. El generador pasa a `SYN-GEN-MNE08-v0.2.0`.
- **No congelado para R1.** PP-14 sigue sin ratificar: solo se ejecuta en modo experimental y nunca se aplica por defecto.
- 159 pruebas aprobadas, con casos positivos, negativos y límites de HARM-01 y HARM-02.
- Huellas en [`MNEMOSYNE-MNE-08-SHA256.txt`](MNEMOSYNE-MNE-08-SHA256.txt).
- RF-42 parcial y PA-16 no satisfecha. Las condiciones de cierre están en el [registro §7](MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md#7-condiciones-para-cerrar-el-alcance-de-mne-08). HER-04 no se ha iniciado.

**PROMPT 024-B.6.2 y 024-B.6.3 — Remediación técnica final de MNE-08.** El dictamen independiente 024-B.6.2 (comunicado por el responsable; informe no versionado) identificó el bloqueante B-01 (Ruff y mypy estricto) y las observaciones O-01 a O-09. En 024-B.6.3:

- Se corrigieron con una configuración propia y aislada en `research/mnemosyne/pyproject.toml`, sin dependencias ni exclusiones generales.
- Las huellas históricas se conservan con algoritmos versionados (`SYN-FP-1` y `SYN-FP-2`).
- Resultados: 167 pruebas aprobadas (unittest, pytest y `python -O`); Ruff, formato y mypy estricto sin errores en `themis-api:test` sin red; lote de referencia reproducible en Python 3.12 y 3.13.
- Detalle en el [registro §3–§4](MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md#3-remediación-024-b63).

**Traslados registrados, sin autorizar su implementación:**

| Pendiente | Destino |
|---|---|
| Almacenamiento, contadores y regla de parada | HER-04, HER-05 y HER-06 |
| RL-09 | HER-06 y MNE-09, condicionada a PP-10 |
| RL-10 y retiro | MNE-11, que requiere HER-04 (D-19 condiciona la habilitación real) |
| Agregación, supresión y privacidad | MNE-09 y MNE-10 |
| Canal A y pruebas de comunicación | HER-06 |
| OV-06-04 | Antes del congelamiento o de R1 |

RF-42 continúa parcial y PA-16 sin acreditar. MNE-08 queda pendiente únicamente de verificación independiente focalizada y de autorización expresa de cierre. HER-04 no se ha iniciado.

**PROMPT 024-B.6.4 y 024-B.6.5 — Cierre técnico de MNE-08.** El responsable aceptó el dictamen independiente 024-B.6.4 (comunicado por el responsable; informe no versionado) y autorizó el **cierre técnico exclusivamente para R0/S0**. Lo registra el [acta de cierre](MNEMOSYNE-MNE-08-CLOSURE.md):

- Manifiesto de 20 archivos íntegro (`adaa3e9c…48d5`).
- 167 pruebas satisfactorias; Ruff y mypy estricto sin errores.
- Ocho mutaciones detectadas.
- Traslados autorizados. La implementación de sus destinos no está autorizada.

Observaciones finales:

- El retiro sintético depende de HER-04.
- Las versiones nuevas del instrumento conservan los ítems históricos, para que sus huellas sigan siendo reproducibles.
- La prueba de aislamiento debe ampliarse si se incorporan subpaquetes.

Sin cambios funcionales. RF-42 sigue parcial, PA-16 sin acreditar y el instrumento sin congelar para R1. **HER-04 sigue pendiente de autorización expresa.** Puertas B y B-R cerradas.

## Fase 09: ZEUS

| ID | Ítem | Prior. |
|---|---|---|
| ZEU-01 | Landing con avisos de independencia y datos sintéticos | P1 |
| ZEU-02 | Guía de demo local y presentación técnica | P1 |
| ZEU-03 | Ejecución y registro de PA-01…09, PA-11, PA-13, PA-14 | P1 |
| ZEU-04 | Informe de cierre de 0.1 y evaluación de la Puerta A | P1 |

## Posteriores (sin planificar)
RF-15, RF-16 (DIKE corpus jurídico), RF-27 → 0.2 · RF-18, RF-25, RF-26 → 0.3 · RF-19, RF-20 → 0.4 · RF-21 → 0.5 · RF-22 → 1.0.
