# THEMIS: Plan de pruebas (HEPHAESTUS)

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** [ERS v0.8](THEMIS-ERS-v0.8.md) §§7, 10; RNF-07; D-10; [acta de activación](ATHENA-ERS-v0.8-APPROVAL.md). Pruebas planificadas; ninguna ejecución de producto en ATHENA.

**D2, por ejecutar bajo autorización posterior:** los [oráculos R2](AFFILIATION-EVIDENCE-ACCEPTANCE-v0.7-R2.md) se complementan con [OBS-01/CA-01 y OBS-02/CA-01](ATHENA-ERS-v0.7-APPROVAL.md#2-observaciones-obligatorias-para-el-contrato-ejecutable). El segundo criterio es una puerta funcional antes de habilitar la entrega protegida. Ninguno reemplaza PA-04, PA-13 o PA-15.

**PROMPT 020:** `apps/api/tests/test_evidence.py` ejercita la base interna en PostgreSQL real en dos modos RLS y compara actos bajo concurrencia. `scripts/test-dike.ps1 -Http` prueba migración, regresiones HTTP existentes y restauración desechable anterior a las bajas. Estas pruebas solo cubren los objetos internos y el oráculo de selección OBS-01; no acreditan AFF-001 ni OBS-02.

**PROMPT 023-B:** suites divididas en escenarios independientes; `scripts/test-dike.ps1` añade la migración de datos heredados de 0010 a 0011 y su rollback, y el rechazo conservador del rollback con datos diarios. La cobertura de líneas de `themis/*` se mide con `pytest -p _coverage` (`sys.monitoring`, sin dependencias nuevas); no mide funciones SQL y **no sustituye** la verificación por requisitos. `scripts/check-environments.py` repite las verificaciones de A-04.

**PROMPT 021:** `test_rule_registry.py` verifica permisos, auditoría, transiciones, concurrencia y cortes en PostgreSQL; `test_rule_temporal.py` verifica canonicalización, huellas, linaje y elegibilidad sobre vistas sintéticas. El alcance y la actualización controlada constan en [DIK-08](DIKE-VERSIONED-RULES.md). La prueba de administración completa PA-06 y AFF-001 quedan pendientes.

**024-C.10 · HER-04 parcial:** pruebas de arquitectura y preverificación de restauración en `apps/api/tests/test_research_*.py`; equivalencia del puerto científico en `scripts/check-research-port.py`. Estas comprobaciones no equivalen a una restauración de PostgreSQL ni a una prueba de aislamiento de roles. Para la validación de integración quedan AC-01 a AC-27 aplicables, AC22-01 a AC22-06 y AC22-08, N22-01 a N22-04 y los casos de V-05 de la [aceptación](HERMES-ADR-0022-ACCEPTANCE.md). AC22-07, AC22-09 y la prueba 30 conservan sus condiciones de MNE-09, HER-05 y MNE-11.

**HER-08 — UED, núcleo sintético:** `tests/test_hermes_ued.py` verifica, sin base de datos ni red, el modelo `UED-CANON v1`, la normalización con el vector compartido `tests/fixtures/ued/normalization-vectors.json`, los contratos, la exclusión de personas naturales, duplicados y conflictos, el rechazo íntegro, la salida reproducible con huella fijada y la ausencia de datos personales en salidas y registros (AC28 aplicables; [registro](HERMES-HER-08-RECORD.md)). La persistencia, P2 y P3 simulados y la transición entre proveedores corresponden a HER-09.

**HER-09 — UED, persistencia y proveedores simulados:** `tests/test_hermes_ued_her09.py` verifica, sin base de datos y con la única red de un servidor propio en `127.0.0.1`, las fuentes nuevas y su minimización, el generador con huella fijada, el historial entre versiones, la clasificación positiva y el rechazo `no_classifier` (L-H9-1), la equivalencia P1/P2/P3, los controles de P2 y P3, la comparación en sombra solo agregada, el cambio de proveedor y la vuelta atrás, y la restricción de red al simulador. `tests/test_hermes_ued_store.py` solo se ejecuta con `scripts/test-ued.ps1`: PostgreSQL 17 desechable en una red Docker interna, ciclo de migraciones `0012`, reutilización de entregas, reconstrucción byte a byte, inmutabilidad, revocación, rechazo antes de persistir y ausencia de privilegios de `themis_app`. Nunca DEV ni DEMO ([registro](HERMES-HER-09-RECORD.md)). Desde 024-F.13 se prueban también: el sellado de versiones (V-05); la versión anterior cotejada con la base (V-16); el manifiesto cotejado sección por sección, con un control sin manipular (V-03b); los errores de reconstrucción traducidos (V-18); y, sin base de datos, que una organización sin clasificación de confianza no se arrastre como cerrada (V-17). `scripts/test-dike.ps1` ejecuta la batería completa con el repositorio montado en solo lectura (D-01).

**HER-10a - instantánea del selector:** `tests/test_hermes_ued_her10a.py` verifica, sin base de datos ni red: la proyección minimizada a los campos del diseño §6.2 (AC28-13, AC28-10); la reproducibilidad por semilla; el rechazo de versiones con entregas P2 o P3, de nombres no sintéticos, de duplicados y de tamaños excesivos; la comprobación de cierre del consumidor (formato desconocido, AC28-40; huella; estructura; bytes no canónicos); los comandos sin nombres ni identificadores en su salida; y que OpenAPI no tiene rutas nuevas (AC28-42). El vector compartido de normalización (`UED-NORM-3`, O-15) incluye casos que distinguen la regla anterior, y su equivalencia con la definición del navegador se comprueba en Node; la prueba en navegadores reales es de HER-10b ([registro](HERMES-HER-10A-RECORD.md)).

**HER-10b - selector S1 sintético:** `tests/test_research_s1.py` recorre las 1 056 combinaciones de V18, P18, V20 y PAR contra un oráculo independiente de las rutas del diseño §6.1 (RL-04 (i), AC28-23). Comprueba además que solo se representa el ítem Q16 completo, que S1 se admite pero no se analiza (AC28-28) y que el script de apertura no importa HERMES (AC28-26). `test_research_form.py` cubre la configuración `RESEARCH_FORM_INSTRUMENT`, la apertura S1 con fallo cerrado sin instantánea (AC28-14) y el envío con solo los cuatro códigos (AC28-24). `test_hermes_ued_her10a.py` reproduce la instantánea publicada con su semilla. En `apps/web`, `node --test tests/research-selector.test.mjs` verifica:

- la huella S1 recalculada en el cliente y la de la instantánea;
- `UED-NORM-3` con el vector compartido (AC28-06, en Node);
- la tabla de secciones;
- la descarga sin credenciales ni referer y el fallo cerrado ante la huella, el estado HTTP, el formato o la forma (AC28-18, AC28-25, AC28-40);
- los límites de búsqueda;
- todas las rutas, con solo las cuatro variables en la fila (AC28-15, AC28-21) y la navegación;
- un oráculo con el validador del backend para cada ruta y cada entrada.

`scripts/research/check_form.ps1 -Variant S1 -Tag <tag>` lo comprueba de extremo a extremo en PostgreSQL 17, a través del proxy web: fijación, archivo estático, rutas admitidas y rechazadas, registros sin datos (AC28-22), AC-17 y prueba 9. El recorrido en navegador real (teclado, 320 px, panel de red; AC28-19 a AC28-21) lo hace el responsable ([registro](HERMES-HER-10B-RECORD.md)).

**024-C.12 · HER-04 integrado en CASA:** el perfil `integration` (`check_postgres.py`) y el perfil `integration-extended` (`check_postgres_extended.py`, que usa el superusuario de arranque solo como accesorio de plazo, bloqueo y fallo) se ejecutan sobre un clúster recién migrado y aprovisionado, tras `gate → storage-ready`. `scan_logs.py` debe terminar sin patrones prohibidos en los registros de origen y destino. Resultados, criterios y limitaciones en el [registro de integración](HERMES-HER-04-CASA-INTEGRATION.md).

**024-C.13:** se añaden `check_gate.ps1` (alteraciones de la compuerta, incluidas extensiones), `check_domain_separation.ps1` (crea y elimina un proyecto desechable `themis-dike-test-*` del dominio A; nunca DEV ni DEMO) y el perfil `integration-resumption`. Este perfil se ejecuta solo en un proyecto desechable propio, cuya compuerta debe negarse a abrir después de la prueba.

**024-C.15:**
- `check_archive.ps1` verifica la disposición de los volúmenes de evidencia, el respaldo, la persistencia independiente (`down -v` del perfil), 14 casos de fallo cerrado y la restauración con no reaparición.
- `integration-resumption` se ejecuta en dos fases (`BeforeRestart` y `AfterRestart`), separadas por la compuerta con y sin los anclajes de prueba independientes de `scripts/research/fixtures`.
- Las comprobaciones de integración cargan los anclajes en `/research/anchors.json` para construir el resolvedor de versiones de `submit()`.

**024-C.16.1 · R-AC19-01:**
- `test_research_version_rules.py` verifica, con versiones sintéticas distintas, que V13 usa los códigos y la exclusividad de la versión aprobada y anclada. También verifica que las versiones con una estructura que el validador no representa se rechazan en el validador (RL-03), en el resolvedor y en el inventario de arranque, y que la ruta por versión con los ítems de S0 v0.2 reproduce la validación histórica.
- `integration-resumption` añade una tercera fase, `VersionRules`, que se ejecuta después de `AfterRestart` en el mismo proyecto desechable y comprueba la misma conducta en PostgreSQL 17 a través de `submit()`.
- `check-research-port.py` sigue siendo el contraste con el oráculo de MNE-08 (ruta por omisión).

**024-C.17 · cierre de HER-04 para R0/S0** ([acta](HERMES-HER-04-CLOSURE.md)):
- Evidencia de cierre (024-C.16.2): 51/51 pruebas de HER-04, 167/167 de MNE-08, 433 filas en el puerto, 45 casos independientes, 7/7 mutaciones detectadas y 13/13 pasos de la integración AC-19 en PostgreSQL 17.12. `apps/api`: 66 aprobadas y 40 omitidas. A-2 (36/36) se acreditó en 024-C.16.
- Trasladados a HER-06 como condiciones de su aceptación: AC-17, AC-18 en su parte de aplicación, prueba negativa 9 y separación de esquemas OpenAPI (V-05). **Acreditados para R0/S0 en el [cierre de HER-06](HERMES-HER-06-CLOSURE.md) (024-E.3).** Pruebas: `test_research_form.py` y el arnés `scripts/research/check_form.ps1`. Condicionados: HER-05 (lote de AC-07, AC22-09, prueba 26), MNE-09 (AC-25, AC22-07) y MNE-11 (retiro extremo a extremo, prueba 30).
- Antes de reproducir A-2 por segunda vez en el mismo equipo, o antes de HER-06 o MNE-11, hay que parametrizar los recursos de evidencia (O-1). Hasta entonces, toda reproducción usa nombres de proyecto propios y no destruye evidencia anterior.
- Mejoras de prueba registradas: temporales de `test_research_restore_inputs.py` fuera de `tests/` (O-D) y los cuatro errores preexistentes de `mypy --strict` en `check_postgres_extended.py`.

**024-D.6 · HER-05 en curso** ([registro](HERMES-HER-05-IMPLEMENTATION.md)):
- **Sin base de datos (TRABAJO):**
  - `test_research_intake.py`: L0, N1/N2, N3, secuencia con espías de N1 y N3, simulación e informe sin valores.
  - `test_research_batches.py`: adaptador.
  - Reglas de arquitectura de `intake`, O-B, O-1 (`test_research_pg_archive.py`), O-D y N23-08 (`test_research_restore_inputs.py`).
  - `build_reference_batch.py`: transformación T y huella de oro.
  - Resultado: `apps/api` con 100 aprobadas y 40 omitidas; `-k research` con 85; MNE-08 con 167; puerto con 433 filas.
- **PostgreSQL 17 (CASA, pendiente):**
  - perfil `integration-batches` (`check_batches.py`: SYN-C4, AC23, N23);
  - regresión de `check_postgres*.py`, `check_gate.ps1`, `check_domain_separation.ps1` y `check_archive.ps1` con nombres propios;
  - `check_history.ps1` (PRH-0 a PRH-7);
  - `inventory_evidence.ps1` antes y después (H5-17).
- Los criterios H5-01 a H5-19 están en el [paquete §4](HERMES-HER-05-REVIEW-PACKAGE.md#4-criterios-de-aceptación-de-her-05).

**024-D.11 · cierre de HER-05 para R0/S0** ([acta](HERMES-HER-05-CLOSURE.md)):
- Las verificaciones de PostgreSQL 17.12 se ejecutaron en CASA (024-D.9) y se reprodujeron en la verificación independiente 024-D.10. Resultados:
  - E1 (`r0001`): `check_archive` 36/36;
  - E2 (`r0002`): `check_postgres` 5/5, `extended` 55/55, `check_batches` 24/24, `check_gate` T01–T15, `check_domain_separation` 20/20 y `check_archive` 36/36;
  - PRH-0 a PRH-7 OK y H5-17 OK;
  - `-k research`: 89 aprobadas en Python 3.12.0 y huella de oro reproducida.
- Comprobaciones complementarias de 024-D.10 y 024-D.11 (sondas externas, no versionadas en el arnés):
  - `transaction_timeout` del importador probado a los 120 s (OC-04);
  - variante E-04 de SYN-C4-55 (OC-06);
  - barrido del volcado para N23-06;
  - prueba negativa de N23-09.
- Mejoras de prueba no bloqueantes: M-1 a M-5 ([acta §8](HERMES-HER-05-CLOSURE.md#8-mejoras-no-bloqueantes-registradas)).

**024-E.3 a 024-E.6 - MNE-09, cerrado técnicamente para R0/S0** ([acta](MNEMOSYNE-MNE-09-CLOSURE.md), [ADR-0024](adr/0024-analisis-descriptivo-instantaneas-supresion.md), [registro](MNEMOSYNE-MNE-09-IMPLEMENTATION.md)):
- Unitarias `test_research_analysis.py`: validación de instantáneas, O-A, supresión primaria y complementaria, auditoría lineal, todo o nada, T-14, HE-4, formato canónico e independencia del orden.
- Contraste diferencial con los oráculos de MNE-08 (`scripts/research/check_analysis.py`, 44 grupos) y huellas idénticas en Python 3.12 y 3.13.
- 024-E.5: verificador independiente de divulgación (`scripts/research/check_disclosure.py`). Usa los valores del documento publicado, identidades e invariantes propios y eliminación modular. Se ejecuta sobre la referencia y sobre variantes de reconstrucción (retiros, categoría vacía, dos canales). Pruebas unitarias de reconstrucción para SDC-1 a SDC-4.
- 024-E.6 (SDC-6): solo quedan exentos de la auditoría los ceros por definición demostrados por enumeración exhaustiva de las reglas del instrumento (`structural.py`). Las pruebas cubren la fidelidad de cada definición a las filas de su recuento, las entradas declaradas de las derivaciones, ceros demostrados frente a combinaciones posibles y el fallo cerrado ante una celda no demostrada. El verificador independiente usa su propio catálogo de reglas e incluye un universo de 300 registros y la mutación de la regla anterior.
- PostgreSQL 17 en perfiles desechables: `check_snapshots.py` (inmutabilidad, privilegios del analista, sal inaccesible y lectores exactos de la sal, orden físico distinto del de llegada, negativa con campaña abierta o `withdrawal` poblado, igualdad base de datos–referencia); `check_postgres_extended.py` y `check_gate.ps1` ampliados a `r0003`; `check_history.ps1 -E1Revision r0002_batch_intake` (PRH-0 a PRH-7) y `check_archive.ps1` como regresión.

**024-E.7 - MNE-10, cerrado técnicamente para R0/S0 (024-E.8, [acta](MNEMOSYNE-MNE-10-CLOSURE.md); [ADR-0025](adr/0025-reconstruccion-intervalos-publicaciones-sucesivas.md), [registro](MNEMOSYNE-MNE-10-IMPLEMENTATION.md)):**
- Unitarias `test_research_analysis.py`: base de identidades completa y verificada, constantes publicadas y fallo cerrado sin ellas, certificados INT-1 comprobados contra todas las relaciones, N_val declarado, instantánea vacía sin salida, publicaciones previas no anidadas o ilegibles rechazadas, presupuesto de trabajo agotado y evaluación PA-23 agregada.
- `check_disclosure.py` reescrito: identidades propias (otro primo y otro pivote), ceros publicados contra su catálogo de reglas, verificación independiente de los certificados, dos publicaciones sucesivas y tres mutaciones del motor que debe detectar.
- PostgreSQL 17.12: `check_snapshots.py` pruebas 10 (dos congelamientos de una campaña en pausa, auditoría conjunta) y 11 (PA-23 sobre la instantánea de la base).

**024-E.9 - MNE-11, cerrado técnicamente para R0/S0 (024-E.10.8, [acta](MNEMOSYNE-MNE-11-CLOSURE.md); [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) *Aceptado* solo para R0/S0; [registro](MNEMOSYNE-MNE-11-IMPLEMENTATION.md)). Cotejo final 024-E.10.7 en CASA secundaria: `check_withdrawal.ps1` y `check_history.ps1` (PRH-0 a PRH-6; PRH-7 omitida por falta de respaldos de HER-04 en ese equipo):**
- Unitarias `test_research_withdrawal.py`: códigos aleatorios, canónicos y con control (más del 99,9 % de errores de un carácter detectados); el orden diario → base → diario; la reconciliación tras un fallo antes o después de borrar, sin contar dos veces CNT-10; el fallo cerrado ante un retiro pendiente ya registrado; y el diario en archivo (cadena, entorno, duplicados y ausencia).
- `test_research_form.py`, `test_research_intake.py` y `test_research_batches.py`: el código se entrega una sola vez, solo con `admitted`; las solicitudes son uniformes y los errores de tecleo no llegan a la base; un código por K02 en el canal C; forma de `coded_digests`. Contrato OpenAPI regenerado.
- `test_research_analysis.py`: dos publicaciones con retiros y altas, la tercera rechazada antes de reproducir nada (D11-10, 024-E.10.6), más la comprobación barata de coherencia con CNT-06 y CNT-10 antes de reproducir.
- `check_disclosure.py`: atacante de n publicaciones con grupos propios (`stay`, `wd`, `add`, `tr`) y retiros hallados por diferencia de multiconjuntos. Escenarios: «solo retiros» y «tres publicaciones con retiros» (024-E.10.6: se auditan las dos primeras y la tercera debe rechazarse). Mutación «retirados sin proteger».
- PostgreSQL 17.12, `check_withdrawal.py`:
  - códigos de los canales A y C, y solo huellas en la base;
  - respuestas uniformes, reutilización de códigos y envío sin código;
  - congelamiento negado con retiros pendientes;
  - retiro posterior a un congelamiento sin tocar sus filas ni su sal;
  - secuencias del diario reutilizadas;
  - registro de publicaciones (comando `publish`, orden, inmutabilidad y privilegios; los rechazos directos se prueban en sesiones de lectura y escritura);
  - tercera publicación rechazada (024-E.10.6): por la función, también con intentos concurrentes, por el `CHECK` aunque se omita la función, y por los comandos `analyse` y `publish` sin salida, sin alterar el registro ni la auditoría;
  - concurrencia de admisiones, solicitudes, aplicación y congelamiento;
  - límite global.

  Además, el servicio real `research-withdraw` sobre un volumen de diario nuevo. Baterías anteriores adaptadas a r0004: `check_postgres*.py`, `check_batches.py`, `check_snapshots.py` (la prueba 09 pasa a ser el bloqueo por retiro pendiente), `check_gate.ps1` (T10c, r0003 como cabecera anterior) y `check_history.ps1` (ruta r0003 → r0004).

---

## 1. Objetivos
1. Verificar cada requisito obligatorio de 0.1 mediante pruebas automatizadas trazables.
2. Impedir regresiones en aislamiento, reproducibilidad y aritmética.
3. Demostrar las propiedades matemáticas de APOLLO (RESEARCH-METHODOLOGY §4.7).
4. Producir evidencia de aceptación (PA-01 a PA-15) para ZEUS.

## 2. Herramientas (candidatas; versiones a fijar en ATLAS)
| Ámbito | Herramienta |
|---|---|
| Python unitario e integración | pytest, pytest-cov (con ramas) |
| Propiedades | Hypothesis (D-10, aprobada) |
| BD de prueba | PostgreSQL real (servicio de Compose o de CI); sin SQLite |
| HTTP | Cliente de pruebas de FastAPI/httpx |
| Arquitectura | `import-linter` o prueba propia de importaciones (decisión en ATLAS) |
| E2E | Playwright |
| Accesibilidad | @axe-core/playwright + revisión manual con teclado |
| Lint / tipos | Ruff, mypy o pyright (estricto), ESLint, `tsc --noEmit` |
| Seguridad | gitleaks, pip-audit, auditoría de paquetes npm |
| Rendimiento | Script de carga documentado (herramienta a elegir en ATLAS sin servicios externos) |

## 3. Niveles y técnicas

### 3.1 Unitarias de dominio (sin BD)
- Conciliación: 500 − 150 − 160 = 190; asignación parcial a varias obligaciones; Σ asignaciones > abono ⇒ error; excedente; abono anulado excluido; importes de 0,01 y máximos.
- Atraso: vencimiento día 10, USD 500 pagados el 20; corte al 15 deja USD 500 vencidos, al 20 deja saldo cero y atraso histórico. Cubrir pago en el vencimiento, fecha de pago desconocida que puede cambiar el estado, fecha de vencimiento ausente y límites en los que el atraso es cierto pese a los faltantes. Separar sobrepago de crédito no asignado.
- Afiliación (AFF-001): cobertura completa, brecha, solape, fecha desconocida ⇒ `indeterminate`, períodos inválidos.
- Indicios (CON-001): facturación sin otros datos ⇒ sin conclusión de dependencia (PA-05); respuestas `unknown`.
- Patronal (PAT-001): registro por siembra auditada; validar FK sintética, emisión y corte documental futuros, fechas incoherentes, vigencia, alcance y verificación ausentes; cubrir capital > 0, 0 y nulo, día de vencimiento y día siguiente. D3 no cancela D2.
- Cada regla: **100 % de ramas** (RNF-07).

### 3.2 Propiedades (Hypothesis)
- APOLLO: P1 a P16 (RESEARCH-METHODOLOGY §4.7).
- Conciliación: saldo = importe − Σ asignaciones válidas; nunca se usan floats; invariancia al orden de inserción.
- Canonicalización: `input_sha256` estable ante permutaciones de claves y colecciones ordenadas.

### 3.3 Golden (instantáneas)
- Comparar bytes canónicos de cálculo ignorando metadatos operativos. Verificar que el HTML histórico permanezca idéntico tras rectificar, cambiar plantilla, retirar reglas o añadir APOLLO. Nueva evaluación con cambios pertinentes produce su propio artefacto.
- Escenarios APOLLO S01–S15 y comparación exacta WM/NC/B0/B1 de §5; redondeo en salida, no en umbrales. Ejecutar después de APO-07.
- Una actualización de golden exige revisión explícita en el PR.

### 3.4 Integración (con PostgreSQL)
- Migraciones: aplicar desde cero, retroceder y volver a aplicar.
- HERMES: CSV válido; filas inválidas reportadas sin valores; duplicados internos; previsualización sin cambios; repetir versión/hash; misma versión con hash distinto, confirmación concurrente, versión anterior, indisponibilidad y archivo inválido sin cambios. Probar registro con prefijo permitido y nombre no generado, fuente no catalogada y exportación sin datos rechazados.
- Búsqueda: exacta por identificador; parcial sin tildes ni mayúsculas («sintetica» encuentra «SINTÉTICA»); paginación; sin resultados.
- Restricciones de BD: `SYN`, `is_synthetic`, `dataset_kind`, rangos de APOLLO, solo inserción en auditoría y evaluaciones.
- Concurrencia: dos asignaciones incompatibles o reducción simultánea del abono no sobreasignan; rechazo de referencias de otro caso sin revelar existencia; evaluación y rectificación concurrentes generan una revisión consistente o conflicto.
- Purga/restore: simular reloj y fallo entre registro y baja; restaurar copia anterior a la eliminación antes del plazo y después de purgar; nunca vuelve el acceso y se invalidan sesiones/invitaciones restauradas. Registro ausente/incompleto bloquea reapertura. Ensayo de cifrado, retención, RPO/RTO antes de B.

### 3.5 Autorización (matriz automatizada)
- Enumerar pares método/ruta y cotejar sus requisitos de propietario, rol, modo y CSRF. Una ruta nueva sin política ni caso negativo hace fallar la suite.
- Para cada ruta privada: anónimo ⇒ 401; otro usuario ⇒ 404 en `own`; rol incorrecto ⇒ 403 en `role`; propietario ⇒ éxito.
- Login/alta: origen erróneo, ausente o tipo no JSON se rechaza; invitación usada simultáneamente da un solo éxito. Mutación autenticada sin token o con token de otra sesión da 403. Comprobar expiración, revocación, orígenes y aislamiento de caché entre cuentas.
- Separación de funciones: un revisor no puede activar como `validated` su propia revisión.
- RLS (políticas con tablas consumidoras en DIKE, puertas 0.1/B según SECURITY): con rol efectivo de aplicación, lectura y escritura ajenas denegadas, incluidos hijos, contexto ausente o vacío, caso borrado y conexión reutilizada; probar el flujo permitido y la purga aislada.

### 3.6 Contrato
- El OpenAPI coincide con el artefacto versionado al existir consumidor; tipos TS regenerables. Probar por HTTP importes como cadenas, errores sanitizados y salidas discriminadas por método cuando se implementen.
- Los importes se serializan como cadena en todas las respuestas (prueba que recorre los esquemas buscando `number` en campos monetarios).

### 3.7 E2E (Playwright)
- CU-01: buscar por identificador y por nombre; ver ficha con procedencia y aviso sintético.
- CU-02: iniciar sesión con una cuenta de demo; crear caso; registrar obligación, abonos y asignaciones; períodos; cuestionario; evaluar con fecha de corte; descargar informe.
- CU-05: certificado sintético con capital 0 y alerta de afiliación independiente.
- CU-07: escenario APOLLO con comparación de métodos.
- Landing: aviso de proyecto independiente.

### 3.8 No funcionales
| RNF | Prueba | Criterio |
|---|---|---|
| RNF-04 | Carga: 100 000 empresas sintéticas, 10 usuarios concurrentes, mezcla de búsquedas | p95 ≤ 2 s en entorno documentado (CPU, RAM, versiones) |
| RNF-05 | Evaluación con 100 abonos y 100 períodos | p95 ≤ 2 s |
| RNF-06 | axe sin violaciones serias o críticas en las páginas principales; recorrido completo con teclado | Lista de comprobación firmada |
| RNF-07 | Cobertura | 100 % de ramas en `dike/rules/catalog`, `dike/casework/domain` y `apollo`; ≥ 80 % de líneas en el motor; CI falla si baja |
| RNF-08 | Instalación limpia en CI desde cero | `compose up`, migraciones, semilla y prueba de humo verdes |
| RNF-11 | Simulación de fuente indisponible | Se conserva la última importación con fecha y aviso |
| RNF-15 | Ejecutar dos veces la misma evaluación con el mismo manifiesto | Resultado canónico idéntico byte a byte; UUID y marcas operativas pueden variar |

### 3.9 Arquitectura
- `apollo` solo importa la biblioteca estándar.
- `*.domain` no importa `sqlalchemy`, `fastapi` ni `themis.core.db`.
- Ningún módulo importa repositorios de otro módulo.
- `logic_sha256` de las versiones publicadas no cambia.

### 3.10 Seguridad y privacidad
- gitleaks sin hallazgos.
- Logs de API, proxy y validación sin valores rechazados, correos, importes, tokens ni consultas sensibles. Auditabilidad de éxito, denegación y rollback de acciones privilegiadas; comprobar integridad de la bitácora sin retener contenido sensible.
- Cabeceras de seguridad presentes.
- Neutralización de inyección en CSV y escapado HTML del informe.

## 4. Pruebas de aceptación
| PA | Requisitos | Escenario resumido | Nivel |
|---|---|---|---|
| PA-01 | RF-02–04 | Importación repetible; búsqueda; procedencia; sin datos personales; rechazo de personas naturales y fuentes sin licencia | Integración + E2E |
| PA-02 | RF-01, 05, 12, RNF-01 | Aislamiento A/B; eliminación propia; alta solo por invitación | Autorización + E2E |
| PA-03 | RF-06–07 | Conciliación 190,00; sin atraso antes del vencimiento; anulación de duplicado; asignaciones | Unitaria + E2E |
| PA-04 | RF-08–10 | Faltantes ⇒ indeterminado; discrepancia ⇒ alerta preliminar | Unitaria |
| PA-05 | RF-09–10 | Facturación sola no concluye dependencia | Unitaria |
| PA-06 | RF-10–11, 14, RNF-10, RNF-15 | Determinismo; informe con versión y fecha de corte; experimental marcado; separación de funciones | Golden + autorización |
| PA-07 | RF-13, RNF-02–03 | Auditoría sin datos sensibles y de solo inserción; sin secretos; revisión de privacidad documentada | Integración + CI |
| PA-08 | RNF-04–08, 11 | Carga, accesibilidad, cobertura, instalación y fallo de fuente | No funcional |
| PA-09 | RF-17 | Propiedades P1–P16; S01–S15; abstención/banderas y salidas por método | Propiedades + golden, tras APO-07 |
| PA-11 | RF-23–24, 28 | Demo aislada; capital 0 no implica afiliación; vencido etiquetado; dimensiones independientes | E2E |
| PA-13 | RF-12, RNF-09, RNF-14 | Purga a 30 días; restauración con reaplicación | Integración (antes de la Puerta B: ensayo completo) |
| PA-14 | RNF-12 | Humo limpio local y ejecución de la demo sin dependencias externas; verificación local sin remoto ni CI alojada | Revisión documentada |
| PA-15 | RNF-13 | RLS activo: 0 filas de otra cuenta | Integración (condición de la Puerta B) |
| PA-10, PA-12 | Futuro | Fuera de 0.1 | — |

### 4.1 Aceptación planificada del dominio B

**PA-16 a PA-30 están planificadas y no ejecutadas.** **[024-B.6 a 024-B.6.5]** MNE-08, cerrado técnicamente para R0/S0 ([acta](MNEMOSYNE-MNE-08-CLOSURE.md)), aporta evidencia sintética parcial para PA-16: 167 pruebas en `research/mnemosyne/`, instrumento S0 v0.2, Ruff y mypy estricto sin errores y ocho mutaciones detectadas. PA-16 no se declara satisfecha ([registro](MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md)). La activación acepta la línea base documental. Las pruebas sintéticas requieren sus incrementos autorizados; la validación en el canal real corresponde a R1 conforme a la Puerta B-R y no se sustituye con los ensayos sintéticos.

| PA | Requisitos | Comprobación planificada | Nivel o condición |
|---|---|---|---|
| PA-16 | RF-29, RF-30, RF-42, RB-18 | Versionado e inmutabilidad del instrumento aprobado, diccionario y distinción de NS, NA, PNR y omisión | Sintético |
| PA-17 | RF-31, RNF-03 | Consentimiento de versión vigente como condición de guardado y separado del corpus | Sintético |
| PA-18 | RF-33, RF-34 | Rechazo de columnas identificativas o ajenas al diccionario, idempotencia y trazas de exclusión | Sintético |
| PA-19 | RF-35, RB-16, RNF-18, RNF-22 | Separación de accesos, ausencia de conversión de respuestas en evidencia y controles de minimización del instrumento | Sintético |
| PA-20 | RF-38, RNF-17, RB-19 | Supresión primaria y complementaria; sin salidas por empleador ni reconstrucción entre geografías o publicaciones | Sintético |
| PA-21 | RF-37, RF-41, RNF-20, RB-17, RB-20 | Reproducción byte a byte, trazabilidad del preregistro y separación de resultados empíricos y experimentales | Sintético y documental |
| PA-22 | RF-36, RB-21 | Retiro con código sintético antes y después de congelar la instantánea | Sintético |
| PA-23 | RNF-16, RNF-17 | Evaluación de divulgación sobre combinaciones de variables, precisión territorial y riesgo residual; ampliación al selector solo si se habilita | Evaluación documentada antes de R1 |
| PA-24 | RF-32, RNF-22 | Prototipo local reproducible, minimización y controles antiabuso sin identificación ni servicios externos | Sintético; comprobación en canal real por CP-05 y CP-17 |
| PA-25 | RF-39, RB-15, RB-20 | Salidas experimentales separadas, sin alterar estadísticas ni indicadores y sin presentarlas como probabilidades | Sintético, condicionada a APO-07 y APO-08 |
| PA-26 | RF-40, RF-38, RB-17 | Indicadores reproducibles con denominador, versión, limitaciones y supresión; sin ruta de publicación en R0 o R1 | Sintético |
| PA-27 | RF-43, RB-22 | Completar la encuesta sin identificar al empleador en todas las rutas del selector | Sintético; inactiva por C-02 |
| PA-28 | RF-44, RNF-25, RB-23 | Importación UED con fuente, versión y huella; idempotencia, rechazo de campos no permitidos y conservación de homónimos y conflictos | Sintético; inactiva por C-02 |
| PA-29 | RF-45, RB-23 | Selección explícita, sin similitud automática ni incorporación de declaraciones al catálogo oficial | Sintético; inactiva por C-02 |
| PA-30 | RF-46, RB-19, RB-22, RNF-24, RNF-25, RF-35 | Comprobar por separado catálogo institucional, corpus e instantánea científica, y registros técnicos; sin vínculo identificable con respuestas en Modalidad 1, búsqueda directa excluida, Modalidad 2 deshabilitada y Modalidad 3 disponible | Sintético; inactiva por C-02. Verificación de la búsqueda en canal real por CP-21 |

**Criterio de divulgación para PA-20 y PA-23:** aplicar la [interpretación vinculante de OV-06-09](DATA-GOVERNANCE.md#71-control-de-divulgación). `k = 10` es el umbral inicial. `n ≥ k` es necesario, pero insuficiente: aplicar supresión complementaria y evaluar reidentificación residual, reconstrucción por diferencias y represalias. Comprobar que se pueda suprimir una categoría incluso con `n > k`, como en el caso 17 del UED cuando corresponda a C-02. Cumplir el umbral no autoriza publicar ni demuestra anonimización.

## 5. Entornos y datos
- Local y CI con PostgreSQL efímero; semilla sintética determinista.
- Nunca datos reales (AGENTS.md §4).
- Reloj inyectable para pruebas de tiempo.

## 6. Verificación local y eventual integración continua

ATLAS solo verifica el esqueleto local (ATL-13); las etapas de dominio se activan al existir consumidores. GitHub Actions, auditorías que consulten servicios y remotos autorizados se tratan aparte. La verificación local no necesita esas consultas.
| Etapa | Trabajos | Bloquea fusión |
|---|---|---|
| 1. Estático | Ruff, tipos Python, ESLint, `tsc`, gitleaks | Sí |
| 2. Unitarias y propiedades | pytest (dominio, APOLLO), cobertura | Sí |
| 3. Integración | pytest con PostgreSQL; migraciones arriba y abajo; autorización | Sí |
| 4. Contrato | Diferencia OpenAPI/tipos | Sí |
| 5. E2E y accesibilidad | Playwright + axe (en PR a la rama principal) | Sí |
| 6. Dependencias | pip-audit y auditoría npm | Sí ante críticas |
| 7. Rendimiento | Manual o programado; no en cada PR | No (informe) |

## 7. Criterios de entrada y salida
- **Entrada a una historia:** criterios de aceptación definidos en BACKLOG; requisitos trazados.
- **Salida:** pruebas verdes; cobertura cumplida; trazabilidad actualizada; sin defectos críticos ni altos abiertos.
- **Salida de 0.1 (ZEUS):** PA-01 a PA-09, PA-11 y PA-14 aprobadas; PA-13 aprobada en la variante 0.1; PA-15 preparada (obligatoria en la Puerta B).

## 8. Gestión de defectos
| Severidad | Ejemplo | Política |
|---|---|---|
| Crítica | Fuga entre cuentas; cálculo monetario erróneo; dato real en repo | Bloquea todo; corrección inmediata |
| Alta | Resultado no reproducible; regla experimental mostrada como normativa | Bloquea la versión |
| Media | Error de validación o de interfaz con alternativa | Planificar |
| Baja | Cosmética | Backlog |
