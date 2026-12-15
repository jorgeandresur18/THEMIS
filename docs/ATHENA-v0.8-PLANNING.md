# THEMIS — Planificación de dos líneas de desarrollo (v0.8 candidata)

**Estado: PENDIENTE DE APROBACIÓN.** Acompaña a la [ERS v0.8 candidata](THEMIS-ERS-v0.8-CANDIDATE.md). Los identificadores de backlog nuevos (HER-04 en adelante, MNE-05 en adelante, HEP-05 en adelante, DIK-09a/b) son **propuestos**: no se incorporan al [BACKLOG oficial](BACKLOG.md) hasta su aprobación. Ninguna actividad queda autorizada por este documento. **[024-A.4]** El estado vigente de las decisiones D-14 a D-31 está en el [acta preparada](ATHENA-ERS-v0.8-APPROVAL.md#4-matriz-de-decisiones-d-14-a-d-41); las condiciones vinculantes de MNE-05 a MNE-07, en el [registro de observaciones](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md). La línea de observatorio se denomina «OBS» (antes «R2»).

## 1. Backlog propuesto

### Línea A — Motor computacional (dominio A)

| ID propuesto | Actividad | Origen | Requisitos | Condición de inicio |
|---|---|---|---|---|
| DIK-09a | Anclar en la base las huellas publicadas del catálogo de reglas antes de registrar AFF-001 ejecutable | N-01 | RF-14, RB-06 | Autorización |
| DIK-09b | Emisión de documento simulado fijada por documento en el plan, validada contra el catálogo | N-02 | RF-08, RB-10 | Autorización |
| ATL-15 | Corregir documentación de recuperación de `0011` y probar restauración del respaldo previo en proyecto desechable | N-03 | RNF-09, RNF-14 | Antes de migrar DEV/DEMO |
| HEP-05 | Pruebas de `operator status/startup/restore` y `rules.sync` | N-04 | RNF-07 | Independiente |
| DOC-01 | Corregir el README: dependencias no incorporadas (Tailwind, shadcn/ui, Hypothesis, Playwright) | M-05 | RNF-08 | Independiente |
| DIK-09 | Lógica pura AFF-001, captura consistente, instantáneas e informe interno | Backlog oficial | RF-10, RB-01…05 | DIK-09a y DIK-09b |
| — | Adenda temporal R2 aprobada | A-03 | RF-08 | Antes de cerrar DIK-09 |
| OBS-02 | Árbitro de entrega protegida y su prueba funcional | ERS v0.7 | RF-11/12 | Antes de cualquier superficie probatoria |
| DIK-10 | Informes privados | Backlog oficial | RF-11 | OBS-02 |
| APO-07 → APO-01…06 | Revisión científica y APOLLO | Backlog oficial | RF-17 | APO-07 |

### Línea B — Investigación (dominio B)

| ID propuesto | Actividad | Requisitos | Línea | Condición de inicio |
|---|---|---|---|---|
| MNE-05 | Protocolo científico y preregistro borrador | RF-41, RB-17 | R0 | ERS v0.8 aprobada |
| MNE-06 | Diccionario de variables v1 con justificación y riesgo, incluido el catálogo territorial oficial versionado (provincias, cantones, región derivada y correspondencias) | RF-30, RNF-16 | R0 | MNE-05; verificación del catálogo |
| MNE-07 | Diseño del instrumento, hoja de información y consentimiento | RF-29, RF-31 | R0 | MNE-06 |
| MNE-08 | Generador de respuestas sintéticas `SYN` con casos límite | RF-42 | R0 | MNE-06 |
| HER-04 | ADR del almacenamiento separado del corpus (base o esquema, roles, respaldos) | RF-35, RNF-18 | R0 | D-18 |
| HER-05 | Importación de archivo estructurado y CSV con manifiesto y rechazo de columnas identificativas | RF-33, RF-34 | R0 | HER-04, MNE-06 |
| HER-06 | Modelo de instrumento y prototipo de formulario propio, solo local y sintético | RF-29, RF-32, RNF-21/22 | R0 | MNE-07 |
| MNE-09 | Análisis descriptivo y agregación con supresión, reproducibles | RF-37, RF-38, RNF-17/20 | R0 | HER-05, MNE-08 |
| MNE-10 | Evaluación de reidentificación, incluidas combinaciones territoriales, cantones pequeños, reconstrucción por diferencia y decisión de mantener o reducir el cantón | PA-20, PA-23 | R0 | MNE-06, MNE-09 |
| MNE-11 | Retiro con código y congelamiento, solo con códigos sintéticos (habilitación real en R1 tras D-19 y Puerta B-R) | RF-36, RB-21 | R0 | HER-04 |
| MNE-12 | Paquete de privacidad: conservación, incidentes, separación de identidades (B-07) | RNF-19, RNF-23 | R0 | Revisión jurídica |
| MNE-13 | Autorización formal del piloto (Puerta B-R) | CP-01…CP-09 | R1 | Todo lo anterior |
| MNE-14 | Piloto real acotado y procesamiento estadístico | RF-32/33/37 | R1 | MNE-13 |
| APO-08 | Revisión científica de neutrosofía sobre respuestas | RF-39 | R0 | APO-07 |
| MNE-15 | Indicadores candidatos del observatorio | RF-40 | R0→OBS | MNE-09 |
| HER-07 **[024-A.5]** | ADR del directorio unificado (UED): modelo, ampliación de tipos de contribuyente sin personas naturales (sin modificar ADR-0010), precedencia por atributo, instantánea mínima para el dominio B, búsqueda literal (ADR-0011) | RF-44, RNF-25 | R0 | D-32, D-37 |
| HER-08 **[024-A.5]** | Contratos de importación y adaptadores por fuente sobre HER-02, solo con formatos sintéticos hasta D-40 | RF-44, RNF-25 | R0 | HER-07 |
| HER-09 **[024-A.5]** | Catálogo sintético UED con naturalezas, establecimientos, homónimos, conflictos y versiones | RF-44, RF-45 | R0 | HER-07 |
| HER-10 **[024-A.5]** | Instantánea mínima versionada para el dominio B y selector local sintético con derivación en el dispositivo y búsqueda sujeta a RNF-24 (sin búsqueda directa en el servidor; condiciones HR-A1 y HR-M2) | RF-43, RF-46, RNF-24 | R0 | HER-04, HER-09, MNE-07, D-41 |

## 2. Dependencias entre líneas

- **Independientes:** toda la Línea B en R0 puede avanzar sin DIK-09, OBS-02 ni APOLLO; la Línea A no depende de la Línea B.
- **Compartidas:** separación de identidades operativas (B-07) es requisito de la Puerta B y de la Puerta B-R; el control de reidentificación y supresión (RNF-17) reutiliza la misma disciplina que las bajas y restauraciones de DIK-12; HEPHAESTUS audita ambas.
- **Acopladas:** RF-39 depende de APO-07 y APO-08; cualquier publicación de indicadores depende de RF-20/21 y del observatorio.
- **Prohibidas:** ninguna dependencia de datos entre dominios (RF-35); la Línea B no lee expedientes y la Línea A no lee el corpus.

## 3. Trazabilidad propuesta

| Requisito | Componente propuesto | Backlog | Aceptación |
|---|---|---|---|
| RF-29, RF-30 | MNEMOSYNE instrumentos y diccionario | MNE-06, MNE-07, HER-06 | PA-16 |
| RF-31 | Consentimiento separado | MNE-07 | PA-17 |
| RF-32 | Formulario propio (prototipo R0; canal real R1) | HER-06, MNE-14 | PA-24 (R0); CP-05, CP-17 (R1) |
| RF-33, RF-34 | HERMES importación de investigación | HER-05 | PA-18 |
| RF-35, RNF-18 | Almacenamiento separado | HER-04 | PA-19 |
| RF-36, RB-21 | Retiro | MNE-11 | PA-22 |
| RF-37, RF-38, RNF-17, RNF-20 | Análisis y agregación | MNE-09 | PA-20, PA-21 |
| RF-39 | APOLLO investigación (experimental) | APO-08 | PA-25 (solo tras APO-07 y APO-08) |
| RF-40 | Indicadores candidatos | MNE-15 | PA-26 |
| RF-41 | Preregistro y manifiesto | MNE-05 | PA-21 |
| RF-42 | Sintéticos de respuestas | MNE-08 | PA-16 |
| RNF-16, PA-23 | Diccionario y evaluación | MNE-06, MNE-10 | PA-23 |
| RF-43 **[024-A.5]** | Selector de organización | MNE-07, HER-10 | PA-27 |
| RF-44, RNF-25 **[024-A.5]** | Directorio unificado (HERMES) | HER-07 a HER-09 | PA-28 |
| RF-45 **[024-A.5]** | Coincidencias | HER-09, HER-10 | PA-29 |
| RF-46, RNF-24, RB-22 **[024-A.5]** | Derivación en Modalidad 1 y búsqueda sujeta a RNF-24 | HER-10 | PA-30 |
| RB-23 **[024-A.5]** | Organización, establecimiento y lugar de trabajo | HER-07, MNE-06 | PA-28, PA-29 |
| RNF-19, RNF-23, B-07 | Paquete de privacidad | MNE-12 | CP-07, CP-08 |
| RB-16…RB-20 | Transversal dominio B | MNE-05…MNE-09 | PA-19, PA-20 |

## 4. Hoja de ruta

| Paso | Línea A | Línea B |
|---|---|---|
| 1 | Aprobación de v0.8 y adenda R2 (D-14, D-15) | Aprobación de v0.8 (D-14) |
| 2 | DIK-09a, DIK-09b, HEP-05, DOC-01 (incremento correctivo, D-30) | MNE-05 a MNE-08 (protocolo, diccionario, instrumento, sintéticos) |
| 3 | DIK-09 con AFF-001 interno y sintético; adenda R2 aprobada antes de cerrarlo | HER-04 a HER-06 (almacenamiento, importación, prototipo local) |
| 4 | OBS-02 y su prueba funcional | MNE-09 a MNE-11 (análisis, reidentificación, retiro) |
| 5 | DIK-10; validación de la demo D2 | MNE-12 y revisión jurídica y ética |
| 6 | APO-07 → APOLLO | Puerta B-R (MNE-13) |
| 7 | ATL-15 antes de migrar DEV/DEMO | R1: piloto acotado (MNE-14) |
| 8 | Puerta B (datos reales en expedientes) | APO-08/RF-39 y MNE-15 (indicadores internos) |

Sin fechas comprometidas; cada paso requiere autorización expresa.

## 5. Registro de decisiones pendientes

**[024-A.9] Autorización del responsable (15 de diciembre de 2026):** D-14, D-15, D-16, D-20, D-21, D-22, D-23, D-31, D-35 (solo diseño) y D-36 autorizadas, condicionadas a la verificación de 024-A.9; las otras 18 siguen pendientes. La columna «Recomendación» de la tabla siguiente es histórica: el estado de cada decisión consta en el acta.

**[024-A.4] Estado vigente:** [acta preparada](ATHENA-ERS-v0.8-APPROVAL.md#4-matriz-de-decisiones-d-14-a-d-41) (D-31 ejecutada; las demás pendientes). La matriz completa de 024-A.1 (alternativas, justificación, riesgos, dependencias y consecuencias) se conserva como registro histórico en la [revisión 024-A.1](ATHENA-v0.8-REVIEW.md#3-matriz-de-decisiones-d-14-a-d-31). La tabla siguiente es el resumen de 024-A; la recomendación de D-17 se actualizó allí con la preferencia del autor por el formulario propio.

| ID | Decisión | Opciones | Recomendación |
|---|---|---|---|
| D-14 | Aprobar la ERS v0.8 candidata | Aprobar / aprobar con observaciones / rechazar | Revisión independiente previa |
| D-15 | Aprobar la adenda temporal R2 | Aprobar / modificar | Aprobar antes de cerrar DIK-09 |
| D-16 | Líneas R0, R1 y OBS y adelanto de encuestas sobre 0.3 | Aprobar / mantener 0.3 | Aprobar; entrevistas siguen en 0.3 |
| D-17 | Canal de recopilación para R1 | A propio / B Google Forms / ambos | A principal (prototipo R0, R1 según D-29); B y C como importación autorizada |
| D-18 | Separación física del corpus | Base de datos separada / esquema separado | Base separada con roles propios para R1 |
| D-19 | Retiro de participación | Código de retiro / sin retiro tras un envío sin identificación directa | Código aleatorio hasta congelamiento |
| D-20 | Resolución geográfica | Solo región / provincia / provincia y cantón | Provincia y cantón opcionales del lugar de trabajo, región derivada del catálogo oficial; publicación según MNEMOSYNE §2.2 (revisado en 024-A.2) |
| D-21 | Tamaño del lugar de trabajo | Incluir / excluir | Excluir de la primera versión (revisado en 024-A.1) |
| D-22 | Edad y género | Excluir / rangos amplios | Excluir en la primera versión |
| D-23 | Umbral de celda y supresión | k = 10 / otro | k = 10 inicial (publicar si n ≥ k, suprimir si n < k) con supresión complementaria |
| D-24 | Plazos de conservación del dominio B | Definir | Tras revisión jurídica |
| D-25 | Vía de revisión ética | Comité aplicable / revisión independiente documentada | Verificar mecanismo aplicable |
| D-26 | Responsable del tratamiento y revisor jurídico | Designar | Requisito de Puerta B-R |
| D-27 | Neutrosofía sobre respuestas (APO-08) | Aprobar revisión / diferir | Diferir hasta APO-07 |
| D-28 | Referencia de rangos de remuneración | Múltiplos del salario básico / importes fijos | Múltiplos, valor de referencia verificado |
| D-29 | Infraestructura expuesta para un formulario propio | Contratar / no | Decisión de costo y Puerta B; excepción a RNF-12 |
| D-30 | Incremento correctivo previo a DIK-09 | DIK-09a/b y N-03/N-04/M-05 antes / dentro de DIK-09 | Incremento corto previo |
| D-31 | Publicar los commits locales y los documentos v0.8 | Push ahora / tras revisión | **Ejecutada** mediante el push autorizado `10bdcf6..a537d11` (ver acta) |
| D-32 a D-41 **[024-A.5]** | Directorio unificado, fuentes, selector, organizaciones no encontradas, organización y establecimiento, modalidad de R1, vínculos futuros, condiciones de las fuentes y mecanismo de búsqueda | Ver la [especificación del UED §16](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md#16-decisiones-pendientes-d-32-a-d-41) | Pendientes |

## 6. Observaciones de HEPHAESTUS incorporadas

| Hallazgo | Planificado en | Estado |
|---|---|---|
| N-01 | DIK-09a | Abierto |
| N-02 | DIK-09b; adenda R2 §2.8 | Abierto |
| N-03 | ATL-15 | Abierto |
| N-04 | HEP-05 | Abierto |
| B-03 | ERS v0.8 encabezado | Corregido en la candidata; cierra al aprobar v0.8 |
| B-07 | MNE-12; criterio de Puerta B y B-R | Abierto |
| M-05 | DOC-01 | Abierto (README) |

Los hallazgos IR-A1 a IR-B9 (024-A.3), HR-* (024-A.6) y SH-* (024-A.6-R) y su estado constan en el [acta preparada](ATHENA-ERS-v0.8-APPROVAL.md#5-hallazgos-de-las-revisiones) y en el [registro de observaciones](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md).
