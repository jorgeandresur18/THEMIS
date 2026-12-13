# THEMIS: Hoja de ruta

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** ERS v0.6 §1.2, §15.

> Las fases son identificadores de trabajo, no compromisos de calendario. **Ninguna fase se inicia sin aprobación expresa del responsable.** Las puertas no se abren automáticamente.

---

## 1. Estado de las fases

| Fase | Nombre | Responsabilidad | Estado | Condición de inicio | Condición de cierre |
|---|---|---|---|---|---|
| 00 | ATHENA | Arquitectura y planificación | **En revisión** | — | Aprobación expresa de los documentos (lista de comprobación §4) |
| 01 | ATLAS | Infraestructura | No autorizada | Cierre de ATHENA + autorización | Salida de ATLAS (BACKLOG) |
| 02 | DIKE | Núcleo funcional | No autorizada | ATLAS cerrada | DIK-01…12 hechos; PA asociadas verdes |
| 03 | HERMES | Ingeniería de datos | No autorizada | ATLAS cerrada (puede solaparse con DIKE tras DIK-01) | HER-01…03 |
| 04 | APOLLO | Computación neutrosófica | No autorizada | ATLAS cerrada y APO-07 aprobada antes de implementar | APO-01…06 y PA-09 |
| 05 | ARTEMIS | Inteligencia documental | Versión 0.2 | 0.1 cerrada + autorización | — |
| 06 | DIONYSUS | Explicaciones y contenido | Posterior, opcional | Decisión del responsable | — |
| 07 | HEPHAESTUS | Ingeniería y calidad | Transversal | Desde ATLAS | Continua |
| 08 | MNEMOSYNE | Investigación científica | Transversal | Desde ATHENA (solo documental) | Continua |
| 09 | ZEUS | Integración y lanzamiento | No autorizada | DIKE, HERMES y APOLLO cerrados | Puerta A evaluada |

## 2. Secuencia orientativa del MVP 0.1 (un desarrollador; no es compromiso)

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
| 0.1 MVP | ERS v0.6 §1.2 | **Puerta A:** demo anónima en loopback, solo datos ficticios, reglas no revisadas marcadas como experimentales |
| 0.2 Evidence | ARTEMIS (PDF/OCR), DIKE corpus jurídico (RAG), certificados reales aportados | **Puerta B** previa: RLS activo (PA-15), revisión jurídica y de privacidad, HTTPS, purga y restauración validadas, incidentes, presupuesto |
| 0.3 Research | RF-18 experimento; RF-25/26 entrevistas | Revisión ética, jurídica y científica; preregistro |
| 0.4 Community | RF-19, RF-20 | Moderación y protección contra identificación |
| 0.5 Observatory | RF-21 | Control de sesgo y suficiencia de datos |
| 1.0 Pilot | RF-22 | **Puerta C:** autorización institucional formal |

## 4. Lista de comprobación para cerrar ATHENA

- [x] Huellas originales v0.4 y v0.5 verificadas en la consolidación.
- [x] Hallazgos con decisión, criterio y fase de verificación en [el registro de resolución](ATHENA-REVIEW-RESOLUTION.md).
- [ ] El responsable aprueba la ERS v0.6, documentos derivados, matriz de trazabilidad, reglas de agentes y ADR-0005/0006 corregidos. Si solicita cambios, ATHENA sigue en revisión.
- [ ] El responsable aprueba el backlog local, registra riesgos y condiciones pendientes (APO-07 antes de implementar APOLLO; validaciones de seguridad, retención y derecho antes de Puerta B) y declara el cierre de ATHENA.
- [ ] El responsable autoriza expresamente el inicio de ATLAS y su alcance local. El remoto y GitHub Actions quedan fuera de esta autorización.
