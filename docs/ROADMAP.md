# THEMIS: Hoja de ruta

**Revisión:** 0.1 | **Fecha:** 16 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** alineada con la línea base vigente.
**Base:** [ERS v0.8](THEMIS-ERS-v0.8.md) §§1.2, 11 y 15; [acta de activación](ATHENA-ERS-v0.8-APPROVAL.md).

> Las fases son identificadores de trabajo, no compromisos de calendario. **Ninguna fase se inicia sin aprobación expresa del responsable.** Las puertas no se abren automáticamente.

---

## 1. Estado de las fases

| Fase | Nombre | Responsabilidad | Estado | Condición de inicio | Condición de cierre |
|---|---|---|---|---|---|
| 00 | ATHENA | Arquitectura y planificación | **Cerrada para la línea base v0.8** | — | Acta §11; activación en 024-A.12 |
| 01 | ATLAS | Infraestructura | Criterios locales verificados | Cierre de ATHENA + autorización | Evidencia en BACKLOG; no autoriza DIKE |
| 02 | DIKE | Núcleo funcional | Identidad, directorio, expedientes y DIK-12 sintético; DIK-05 parcial; PROMPT 013 incorpora períodos y comparación descriptiva de cobertura (DIK-06) | ATLAS verificada | DIK-01…12 hechos; PA asociadas verdes; siguientes etapas bajo autorización expresa |
| 03 | HERMES | Ingeniería de datos | HER-01 y HER-02 verificados en PROMPT 008; HER-03 verificado en [PROMPT 009](performance/PROMPT-009.md); HER-04 cerrado técnicamente para R0/S0 en 024-C.17 ([acta](HERMES-HER-04-CLOSURE.md)); HER-05 autorizado (024-D.6) e implementado en la rama `work/her-05-r0`; S0 v0.4 y ADR-0023 aceptados solo para R0/S0 en 024-D.7 ([acta](HERMES-HER-05-DESIGN-ACCEPTANCE.md)), con PROP-CNT-03 resuelto en el diseño; verificado en PostgreSQL 17.12 en CASA (024-D.9) y por la verificación independiente 024-D.10; **cerrado técnicamente para R0/S0 en 024-D.11** ([acta](HERMES-HER-05-CLOSURE.md)) e integrado en `main` | ATLAS cerrada (puede solaparse con DIKE tras DIK-01) | HER-01…03 |
| 04 | APOLLO | Computación neutrosófica | No autorizada | ATLAS cerrada y APO-07 aprobada antes de implementar | APO-01…06 y PA-09 |
| 05 | ARTEMIS | Inteligencia documental | Versión 0.2 | 0.1 cerrada + autorización | — |
| 06 | DIONYSUS | Explicaciones y contenido | Posterior, opcional | Decisión del responsable | — |
| 07 | HEPHAESTUS | Ingeniería y calidad | Transversal; HEP-03 acredita RNF-04 en PROMPT 009, RNF-05 pendiente | Desde ATLAS | Continua |
| 08 | MNEMOSYNE | Investigación científica | MNE-05, MNE-06 y MNE-07 cerrados documentalmente para R0/S0 en 024-B.1.5, 024-B.2.6 y 024-B.4; MNE-08 cerrado técnicamente para R0/S0 en 024-B.6.5 (solo sintético; RF-42 parcial); MNE-09, MNE-10 y MNE-11 cerrados técnicamente para R0/S0 en 024-E.6, 024-E.8 y 024-E.10.8 (MNE-11: retiro sintético con código y dos publicaciones como máximo por campaña) | Autorización expresa de cada incremento | Continua |
| 09 | ZEUS | Integración y lanzamiento | No autorizada | DIKE, HERMES y APOLLO cerrados | Puerta A evaluada |

## 2. Ruta crítica D2 y secuencia histórica

**Prioridad de investigación:** afiliación y continuidad de cobertura. Esta secuencia se refiere a la futura demostración focalizada; ninguna etapa de implementación queda autorizada por PROMPT 019.

**Avance de PROMPT 020:** base interna del paso 1 y controles de persistencia del paso 2. La entrega protegida de OBS-02 sigue pendiente; el siguiente trabajo requiere autorización.

1. Modelo privado de evidencias sintéticas, sobre períodos de **DIK-06** y expedientes de **DIK-04**.
2. Propiedad y autorización (**DIK-02**), RLS y permisos (**DIK-13**) y ciclo de vida (**DIK-12**); desarrollar los criterios de OBS-01 y OBS-02 en los contratos respectivos.
3. **DIK-08:** [fundamento interno de política y reglas versionadas](DIKE-VERSIONED-RULES.md) implementado por PROMPT 021. La activación normativa y el uso por DIK-09 no forman parte de este corte.
4. **DIK-09:** AFF-001 e instantáneas.
5. **DIK-10:** informes privados.
6. Validación de la demostración D2 exclusivamente sintética, experimental y local. Habilitar las superficies protegidas solo tras la comprobación funcional de OBS-02.

DIK-05, DIK-07 y DIK-11 son ramas complementarias del MVP completo, no prerrequisitos de esta demostración. D1, D2, D3 y D4 conservan su independencia. PA-04 y el MVP siguen pendientes de sus aceptaciones completas.

**Cronograma histórico orientativo de la línea anterior:** la tabla siguiente se conserva como antecedente del MVP completo; no fija precedencias D2 ni compromisos de calendario.

| Semana | Fases | Resultado verificable |
|---|---|---|
| 0 | ATHENA | Documentos aprobados |
| 1 | ATLAS | Git local, esqueleto, Compose, migración base y verificación local |
| 2 | DIKE + HERMES | Identidad, autorización, importación y búsqueda |
| 3–4 | DIKE | Expedientes, pagos, asignaciones, conciliación, períodos, cuestionario |
| 5 | DIKE | Reglas, evaluación, informe |
| 6 | DIKE + APOLLO | Mora sintética y APOLLO |
| 7–8 | HEPHAESTUS + ZEUS | Aceptación, accesibilidad, rendimiento, landing, guía de demo |

Remoto, CI alojada y ganchos no forman parte de la salida local. `prob_sum` se aplaza por razones científicas; las líneas base determinista y difusa permanecen en la demo. Cualquier recorte de alcance requiere cambio aprobado.

## 3. Versiones y puertas

| Versión | Contenido | Puerta / condición |
|---|---|---|
| 0.1 MVP | [ERS v0.8](THEMIS-ERS-v0.8.md) §1.2 | **Puerta A:** demo anónima en loopback, solo datos ficticios, reglas no revisadas marcadas como experimentales |
| 0.2 Evidence | ARTEMIS (PDF/OCR), DIKE corpus jurídico (RAG), certificados reales aportados | **Puerta B** previa: RLS activo (PA-15), revisión jurídica y de privacidad, HTTPS, purga y restauración validadas, incidentes, presupuesto |
| 0.3 Research | RF-18 experimento; RF-25/26 entrevistas | Revisión ética, jurídica y científica; preregistro |
| 0.4 Community | RF-19, RF-20 | Moderación y protección contra identificación |
| 0.5 Observatory | RF-21 | Control de sesgo y suficiencia de datos |
| 1.0 Pilot | RF-22 | **Puerta C:** autorización institucional formal |

### 3.1 Líneas de investigación de la ERS v0.8

La [ERS v0.8](THEMIS-ERS-v0.8.md) §1.2 y el [acta](ATHENA-ERS-v0.8-APPROVAL.md) incorporan R0 como línea documental con ejemplos sintéticos (D-14, D-16), bajo autorización individual por incremento. Ninguna línea de investigación está integrada en la aplicación; R0 solo cuenta con componentes sintéticos cerrados para R0/S0 (MNE-08 a MNE-11 y HER-04 a HER-06). Las Puertas B y B-R siguen cerradas.

| Línea | Contenido | Condición | Estado |
|---|---|---|---|
| R0 | Protocolo, diccionario e instrumento documentales, con ejemplos sintéticos | Autorización expresa de cada incremento. La implementación y la validación sintética ejecutable requieren autorización aparte. | MNE-05 a MNE-07 cerrados documentalmente y MNE-08 cerrado técnicamente, solo para R0/S0. Instrumento sin congelar para R1; RF-42 parcial y PA-16 sin acreditar. Contadores y admisión armonizados por [ADR-0022 y complemento S0 v0.3](HERMES-ADR-0022-ACCEPTANCE.md). Almacenamiento científico sintético (HER-04) cerrado técnicamente para R0/S0 en 024-C.17 ([acta](HERMES-HER-04-CLOSURE.md)), sin integración en la aplicación (HER-06). HER-05 y HER-06 cerrados para R0/S0 en 024-D.11 y 024-E.3; análisis, control de divulgación y retiro sintético (MNE-09 a MNE-11) cerrados para R0/S0 en 024-E.6, 024-E.8 y 024-E.10.8 ([acta de MNE-11](MNEMOSYNE-MNE-11-CLOSURE.md)). R1 no autorizado. |
| R1 | Piloto real acotado (fase cognitiva y recopilación) | Puerta B-R completa (CP-01 a CP-18) y autorización expresa | Bloqueada |
| OBS | Indicadores publicables (antes llamada «R2»). **033:** incluye los indicadores y las clasificaciones (ranking) de organizaciones basados en evidencia, objetivo estratégico decidido por el responsable | Condiciones de 0.5 Observatory; autorización expresa de fase, revisión nueva de la ERS (RB-08, RB-13, RB-19) y ADR que sustituya en lo pertinente a ADR-0028; validación metodológica, ética, jurídica y de privacidad antes de publicar ([condiciones](R1-LAUNCH-CONDITIONS.md) grupo F) | No se adelanta. Su desarrollo irá en paralelo a la recopilación autorizada, sin retrasar el piloto |

La Línea A conserva la ruta crítica D2 de §2. D-30, N-01 y N-02 siguen pendientes para DIK-09; OBS-02 sigue pendiente para la entrega protegida. APO-07 sigue pendiente y APO-08 es una propuesta.

El diseño documental del [directorio unificado de organizaciones empleadoras y el selector](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md) acompaña a R0. D-35 y D-36 no habilitan implementación. Los requisitos del selector siguen condicionados por C-02; las fuentes reales dependen de D-40 y el uso en R1 de la Puerta B-R (CP-19 a CP-22). La cooperación institucional queda fuera del alcance funcional.

## 4. Lista de comprobación para cerrar ATHENA

- [x] Huellas originales v0.4 y v0.5 verificadas en la consolidación.
- [x] Hallazgos con decisión, criterio y fase de verificación en [el registro de resolución](ATHENA-REVIEW-RESOLUTION.md).
- [x] ERS v0.6 y paquete corregido aprobados al cumplirse la comprobación final de PROMPT 005, incluidos ADR-0005/0006.
- [x] ERS v0.7 activada documentalmente en PROMPT 019, con OBS-01 y OBS-02 registradas; ejecución no autorizada por este acto.
- [x] ERS v0.8 y adenda temporal R2 activadas documentalmente en 024-A.12 tras 024-A.11; N-02 permanece abierto.
- [x] ATHENA cerrada documentalmente. Riesgos abiertos y condiciones de APO-07 y Puerta B conservados.
- [x] ATLAS autorizado en alcance local. Remoto y GitHub Actions quedan fuera de esta autorización.
