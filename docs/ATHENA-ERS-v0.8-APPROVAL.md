# THEMIS — Acta de aprobación de la ERS v0.8

**Estado: VIGENTE DESDE EL 16 DE DICIEMBRE DE 2026 — PROMPT 024-A.12 (CASA).** La [edición vigente de la ERS v0.8](THEMIS-ERS-v0.8.md) y la adenda temporal R2 entraron en vigor al cumplirse la §11. El Ing. Jorge Andrés Urgilés autorizó diez decisiones el 15 de diciembre de 2026, sujetas a verificación (§10), y autorizó expresamente la transición documental en 024-A.12. Quedan como antecedentes la [ERS v0.7](THEMIS-ERS-v0.7.md) y el acta anterior a la transición (redactada en 024-A.4 y actualizada en 024-A.5, 024-A.7 y 024-A.9, entorno TRABAJO).

## 1. Alcance exacto de la aprobación

La aprobación se escalona en cuatro niveles independientes. **Aprobar un nivel no autoriza los siguientes**, y ninguna decisión exclusiva de un nivel posterior es necesaria para autorizar uno anterior.

| Nivel | Qué autoriza | Qué no autoriza | Estado |
|---|---|---|---|
| **1. Aprobación documental de la ERS v0.8** | v0.8 como línea base documental, con las cláusulas de la §6 y los requisitos del selector condicionados | Implementación, datos reales, formularios, contacto con personas, Puertas B y B-R | D-14, D-15 y D-16 formalizadas en 024-A.12 (§11) |
| **2. Diseño documental de R0** | Preparar MNE-05, MNE-06 y MNE-07 como documentos, sin Docker ni datos reales | Código, prototipos, recopilación | D-16, D-20 a D-23, D-35 y D-36 autorizadas; cada incremento requiere además autorización expresa |
| **3. Implementación sintética** | Prototipos y validación solo con datos sintéticos | Datos reales, exposición a internet | **No autorizada.** Requiere D-17, D-18 y autorización expresa; con selector, además D-32, D-37, D-41 y sus ADR |
| **4. Habilitación de R1** | Fase cognitiva y piloto con personas | — | **No autorizada.** Puerta B-R completa (CP-01 a CP-18 y, con selector, CP-19 a CP-22) |

| Documento | Papel |
|---|---|
| [ERS v0.8](THEMIS-ERS-v0.8.md) | Línea base vigente |
| [ERS v0.8 candidata](THEMIS-ERS-v0.8-CANDIDATE.md) | Texto verificado, conservado íntegramente |
| [Adenda temporal al paquete probatorio R2](R2-TEMPORAL-ADDENDUM-CANDIDATE.md) | Complemento normativo vigente (D-15): prevalece en caso de conflicto sobre el dominio temporal sintético de R2. N-02 permanece abierto. |
| [Registro de cambios 0.7 → 0.8](ATHENA-ERS-v0.8-CHANGELOG.md) | Acompañante |
| [Propuesta MNEMOSYNE/HERMES](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md) | Acompañante: diseño y Puerta B-R |
| [Planificación v0.8](ATHENA-v0.8-PLANNING.md) | Acompañante: backlog propuesto, no incorporado |
| [Revisión 024-A.1](ATHENA-v0.8-REVIEW.md) | Registro histórico; su matriz queda sustituida por la §4 |
| [Borrador del cuestionario 0.1](MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md) | Insumo de MNE-07; no es un formulario |
| [Registro de observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) | Condiciones de MNE-05 a MNE-07, HER-07, HER-10 y D-41; preparación de la transición |
| [Especificación del directorio unificado (UED)](THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md) | Diseño documental y sintético del selector y del directorio |

## 2. Integridad

Verificado en 024-A.9 sobre el árbol de trabajo, sin Docker ni pruebas:

- **Estado inicial:** HEAD `a537d11d3ad8a64a3547982cf1200e14cd79c285` = `origin/main`; 12 archivos modificados y 3 nuevos; huella de la ERS `165086D0…1C92` y del acta `85F36429…1066`, como se esperaba; 9 huellas históricas y 18 del acta coincidentes.
- **v0.7 conservada:** 73 identificadores únicos (28 RF, 15 RNF, 15 RB, 15 PA) en 84 filas documentales, todas literalmente presentes en v0.8; solo difieren 8 líneas de cabecera y entregables de v0.7, explicadas en el registro de cambios.
- **v0.8:** RF-01 a RF-46, RNF-01 a RNF-25, RB-01 a RB-23 y PA-01 a PA-30, sin duplicados ni huecos. **Totales: 46 RF, 25 RNF, 23 RB y 30 PA (124).** 024-A.9 no añade identificadores.
- **Trazabilidad:** cada RF nuevo (RF-29 a RF-46) tiene al menos un PA; RNF-19, RNF-21 y RNF-23 se verifican con criterios de la Puerta B-R (CP-08 y CP-15).
- **Sin cambios** en `apps/`, `packages/`, `scripts/`, `docs/adr/`, TEST-PLAN, las ERS v0.4 a v0.7, el paquete probatorio R2, `ATHENA-ERS-v0.7-APPROVAL.md` ni la revisión 024-A.1.
- **Secretos y datos personales:** ninguno; solo la autoría pública del responsable. Ejemplos con identificadores `SYN` y nombres «SINTÉTICA».

## 3. Huellas SHA-256

Archivos con LF (sin CR). Las huellas de §§3.1–3.2 identifican los textos históricos y el paquete verificado en 024-A.11. La huella de esta acta vigente se registra externamente en el informe de 024-A.12.

### 3.1 Documentos históricos aprobados (sin cambios)

| Documento | SHA-256 | Estado |
|---|---|---|
| THEMIS-ERS-v0.4.md | `CAE5A9A73214FF340D01521343D5D98E924920A9FA88B8DB73706C16AF325D87` | Coincide con el registro de PROMPT 019 |
| THEMIS-ERS-v0.5.md | `E32435FCBFE0B3C4473A7895F2A0738D848D437A22099781E2E69B58A8DF7E44` | Coincide |
| THEMIS-ERS-v0.6.md | `81193FE1746B68C081E4BAB99273792D73DC7427622267C915950D5FB45F88A3` | Coincide |
| THEMIS-ERS-v0.7.md | `8EF2BFDACC92598C76F8A8E5E74407F15927F29EB4F2247FA6688166068E2299` | Coincide |
| THEMIS-ERS-v0.7-CANDIDATE-R2.md | `9D2B9CB5E5FFE9083B033005866D3C1D33194AE49601F1603AD3C128A343DB00` | Coincide |
| AFFILIATION-EVIDENCE-SPEC-v0.7-CANDIDATE-R2.md | `697410EE37A4D543EE024ACFC1ABE66CC0416D6F06F8850C71C568A472D34043` | Coincide |
| AFFILIATION-EVIDENCE-CONTROLS-v0.7-R2.md | `FA34C8E3C446B82D68B8B18C24BB2998518A6033C2AB9E842CA6072FFB3AB25B` | Coincide |
| AFFILIATION-EVIDENCE-ACCEPTANCE-v0.7-R2.md | `49DC123334583BEA6E7A1ECACA73E75B060863BC17503C19565DDCBEB702B853` | Coincide |
| ATHENA-AFFILIATION-REMEDIATION-R2.md | `5C31FEC07F24E5BD216B582D79DD212F88B0D175B541B4CD8C486A3E395D84A5` | Coincide |

### 3.2 Paquete candidato (texto final de 024-A.9)

| Documento | SHA-256 | Bytes |
|---|---|---|
| THEMIS-ERS-v0.8-CANDIDATE.md | `53F05E7FD043DE29D9DF9DCB968D75839EC5F8C753C90B58990F7237A8270E69` | 103 087 |
| ATHENA-ERS-v0.8-CHANGELOG.md | `BF4D07BEA40D916057AEB87D4BA1530A67AABFB64EDE3E77C32A8E393B678A4A` | 14 008 |
| R2-TEMPORAL-ADDENDUM-CANDIDATE.md | `CDB35627C2AC7E1EF2D29E310F42EB40B19C9809A5382FA6292927B0C17F3D86` | 6 149 |
| MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md | `CA9EE0DEE63678C878E1F6E1A6C0E42EE02812B631C0FF38E3AEE9AED2DF9969` | 31 132 |
| ATHENA-v0.8-PLANNING.md | `E1B1E6A377736ACEE407E5DC09682E4CABF1EDDF9C2B29308DFAA9B3986FB1E5` | 12 651 |
| ATHENA-v0.8-REVIEW.md | `6A808AADAD70A525AFE38FD4B27F53AA880EAE70668AE2A1D06B12C651CEDEBA` | 11 690 |
| MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md | `58EE2F7E159CED001AA1B35C55A47C0993BA58729CE064286740367694E05161` | 11 107 |
| MNEMOSYNE-R0-BINDING-OBSERVATIONS.md | `5D9B95A331DF37A380B4FF29A6FA7B7DB49801811109DB8E790F6DEA6A239B0B` | 18 436 |
| THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md | `9DDE13C7ECE90DA0179775C13AEC1CC3C530CA77C8822F04022544C78149F1F1` | 34 318 |

Sustituyen a las de 024-A.7 (ERS `165086D0…1C92`, que verificó 024-A.8); la propuesta, la adenda, la revisión 024-A.1 y el cuestionario no cambiaron en 024-A.9.

### 3.3 Edición vigente y acta anterior a la transición

| Documento | SHA-256 |
|---|---|
| [THEMIS-ERS-v0.8.md](THEMIS-ERS-v0.8.md) | `07CB5C8BD6C19A605A3FBEFAF4A25B0BBB046BB74515C5DFCCD33CCB6DFAEA9C` |
| Acta anterior a la transición, en `89755b1ba26a09935478457036ffffe2a0d9f794` | `DB4D2EB4E90FE8B8A28F9EA78D2688777C227CC53734B6A9355C4A31E3EE4D65` |

## 4. Matriz de decisiones D-14 a D-41

Nivel: 1 aprobación de v0.8 · 2 diseño de R0 · 3 implementación sintética · 4 habilitación de R1 · D diferible. «AUTORIZADA» identifica las decisiones expresas del 15 de diciembre de 2026, formalizadas al cumplirse la §11 en 024-A.12. Las condiciones de alcance y de nivel siguen vigentes. Las recomendaciones de las decisiones pendientes **no son aprobaciones**.

| ID | Decisión | Nivel | Estado | Alcance autorizado o resolución recomendada |
|---|---|---|---|---|
| D-14 | ERS v0.8 como línea base | 1 | **AUTORIZADA** | Línea base documental con las cláusulas C-01 a C-08 y los requisitos del selector condicionados; esos requisitos no se consideran implementados ni habilitados |
| D-15 | Adenda temporal al paquete probatorio R2 | 1 | **AUTORIZADA** | Complemento documental de la línea base; N-02 abierto; no autoriza implementar AFF-001 ni cerrar DIK-09 |
| D-16 | Línea de investigación R0 | 1–2 | **AUTORIZADA** | Línea documental y sintética de MNEMOSYNE; cada incremento conserva su requisito de autorización expresa |
| D-17 | Canal de recopilación | 3 · 4 | PENDIENTE | Recomendado: A principal y C para validación sintética; canal de R1 antes de la Puerta B-R |
| D-18 | Separación física del corpus | 3 | PENDIENTE | Recomendado: base separada mediante ADR HER-04 |
| D-19 | Retiro con código | 4 | PENDIENTE | Recomendado: diseñar ambas variantes; decidir tras revisión jurídica |
| D-20 | Resolución geográfica | 2 | **AUTORIZADA** | Provincia y cantón opcionales del lugar efectivo de trabajo; región derivada; catálogo territorial oficial verificado y versionado; controles de divulgación; tratamiento de remotos y sin lugar fijo |
| D-21 | Tamaño del lugar de trabajo | 2 | **AUTORIZADA** | Excluido durante la primera investigación |
| D-22 | Edad y género | 2 | **AUTORIZADA** | Excluidos durante la primera investigación |
| D-23 | Umbral de divulgación | 2 | **AUTORIZADA** | k = 10 inicial con supresión complementaria y evaluación de riesgo; no es garantía de anonimización |
| D-24 | Conservación del dominio B | 4 | PENDIENTE | Recomendado: tras revisión jurídica |
| D-25 | Vía de revisión ética | 4 | PENDIENTE | Recomendado: verificar el mecanismo ya |
| D-26 | Responsable del tratamiento y revisor jurídico | 4 | PENDIENTE | Recomendado: designar ya; también aprobador independiente de CP-12 |
| D-27 | Neutrosofía sobre respuestas (APO-08) | D | PENDIENTE | Recomendado: diferir hasta APO-07 |
| D-28 | Rangos de remuneración | 4 | PENDIENTE | Recomendado: múltiplos del salario básico con valor verificado |
| D-29 | Infraestructura expuesta | 4 | PENDIENTE | Recomendado: decidir antes de la Puerta B-R |
| D-30 | Incremento correctivo previo a DIK-09 | D (Línea A) | PENDIENTE | Recomendado: aprobar cuando se retome la Línea A |
| D-31 | Publicación anterior | — | **AUTORIZADA (ratificación)** | Ratifica el push `10bdcf6..a537d11`; no autoriza nuevos commits ni publicaciones |
| D-32 | Directorio unificado (UED) en HERMES | 3 | PENDIENTE | Recomendado: aprobar el diseño como evolución de HERMES/DIK-03, con ADR HER-07 |
| D-33 | SRI como fuente principal | 4 | PENDIENTE | Recomendado: aprobar como propuesta, condicionada a D-40 |
| D-34 | Fuentes complementarias | 4 | PENDIENTE | Recomendado: evaluar fuente por fuente |
| D-35 | Selector opcional | 2 | **AUTORIZADA (solo diseño)** | Diseño documental del selector; **no** autoriza implementar el UED ni el selector ni usarlos con participantes reales |
| D-36 | Organizaciones no encontradas | 2 | **AUTORIZADA** | Categorías alternativas y participación opcional; no autoriza recopilar identificadores institucionales reales ni incorporar registros manuales al directorio |
| D-37 | Organización, establecimiento y lugar de trabajo | 3 | PENDIENTE | Recomendado: aprobar (RB-23) |
| D-38 | Modalidad de identificación en R1 | 4 | PENDIENTE | Recomendado: Modalidades 1 y 3; la 2 deshabilitada |
| D-39 | Vínculos institucionales futuros (Modalidad 2) | D | PENDIENTE | Recomendado: diferir, con la Modalidad 2 deshabilitada |
| D-40 | Acceso, reutilización y actualización de fuentes | 4 | PENDIENTE | Recomendado: verificar fuente por fuente antes de cualquier importación |
| D-41 | Mecanismo de búsqueda | 3 | PENDIENTE | Recomendado: bloques con tamaño mínimo y sin correlación con el envío, o descarga local si es viable; búsqueda directa en el servidor excluida; con ADR |

**Resumen:** 10 autorizadas (D-14, D-15, D-16, D-20, D-21, D-22, D-23, D-31, D-35, D-36) y 18 pendientes (D-17, D-18, D-19, D-24, D-25, D-26, D-27, D-28, D-29, D-30, D-32, D-33, D-34, D-37, D-38, D-39, D-40, D-41).

**Registro de D-31.** Push normal `10bdcf6..a537d11` (7 commits, `356e66a` a `a537d11`) a `origin/main`, autorizado al cerrar la sesión de PROMPT 024-A.2 (equipo CASA). Verificado: `10bdcf6` es antecesor de `a537d11` y `origin/main` = `a537d11d3ad8a64a3547982cf1200e14cd79c285`.

## 5. Hallazgos de las revisiones

**024-A.3 (IR-\*, 24).** Cerrados en los documentos: IR-A2, IR-M1, IR-M5, IR-M6, IR-M12, IR-B1 a IR-B4, IR-B9 y cobertura PA-24 a PA-26. Cerrados como criterio con validación pendiente: IR-A3 (CP-10), IR-M4 (CP-17), IR-M10 (CP-12). Registrado: IR-B8. Preparado: IR-M11 (§7). Vinculantes: IR-A1, IR-M2, IR-M3, IR-M7, IR-M8, IR-M9, IR-B5, IR-B6 e IR-B7.

**024-A.6 (HR-\*) y 024-A.6-R (SH-\*).** Cerrados en los documentos: HR-M3, HR-M5, HR-B1, HR-B2, HR-B4, SH-01, SH-03, SH-04 y SH-05; HR-M1 y HR-M6 en la ERS, con definición vinculante en MNE-06 y MNE-05. Cerrados como criterio, sin validar: HR-A1, HR-M2 y SH-02. Vinculantes: HR-A2 (con IR-A1, OV-07-16), HR-M4 y HR-B3.

**024-A.8 (verificación HEPHAESTUS en sesión independiente, de solo lectura).** Su informe no está versionado; el dictamen se registra tal como lo comunicó el responsable (REPORTADO): ERS v0.8, APROBADO CON OBSERVACIONES; adenda temporal R2, APROBADO; UED, NO APROBADO como especificación de aceptación del selector por dos inconsistencias; inicio documental de MNEMOSYNE R0, APROBADO CON OBSERVACIONES. Integridad confirmada (124 identificadores, 73 en 84 filas, 18 + 9 huellas).

| ID | Inconsistencia | Corrección en 024-A.9 | Estado |
|---|---|---|---|
| VA-01 | PA-23 usaba V03 (actividad declarada) para la actividad derivada del selector | PA-23 distingue V03 declarada, actividad registrada derivada (identificador a cargo de MNE-06), V18, V19, V02/V16 y demás variables autorizadas; k = 10 sin presentarlo como garantía ni como autorización de publicación. Armonizado en UED §12 y caso 17 | **Verificado documentalmente en 024-A.11: satisfactorio** |
| VA-02 | PA-30 mezclaba catálogo institucional e instantánea científica y afirmaba que los registros técnicos solo contenían variables científicas | PA-30 separa (A) catálogo institucional del UED, (B) corpus e instantánea del dominio B y (C) registros técnicos, con verificación separada. Armonizado en UED caso 15 | **Verificado documentalmente en 024-A.11: satisfactorio** |

Las correcciones son **documentales**: ninguna protección de privacidad está implementada ni verificada en software.

**024-A.11 (HEPHAESTUS, CASA):** «APROBADO CON OBSERVACIONES — LISTO PARA ACTIVACIÓN CON CONDICIONES DOCUMENTADAS.» Dictamen de la revisión independiente de solo lectura, sin delegación, comunicado por el responsable en la solicitud de 024-A.12. Registra VA-01 y VA-02 satisfactorios, 18/18 huellas del acta y 9/9 históricas coincidentes, 124 identificadores únicos, las 84 filas literales de los 73 identificadores históricos y el cotejo del registro de decisiones. La observación sobre `n ≥ k` se formaliza en [DATA-GOVERNANCE §7.1](DATA-GOVERNANCE.md#71-control-de-divulgación) y en [TEST-PLAN §4.1](TEST-PLAN.md#41-aceptación-planificada-del-dominio-b).

## 6. Cláusulas vinculantes

- **C-01 (RNF-16).** RNF-16 regula la minimización del corpus científico y de las respuestas. El catálogo institucional se rige por RNF-25 y la privacidad de su consulta, por RNF-24.
- **C-02 (requisitos condicionados).** RF-43 a RF-46, RNF-24, RNF-25, RB-22, RB-23 y PA-27 a PA-30, y las precisiones de RB-19 y PA-23 sobre la organización empleadora, quedan **inactivos** hasta que se aprueben las decisiones y autorizaciones de su nivel (§1, §4; ERS §2.2). D-35 y D-36 los activan **solo para el diseño documental**.
- **C-03 (búsqueda).** La búsqueda institucional directa en el servidor queda **excluida** de la Modalidad 1 del dominio científico. La Modalidad 1 es una propuesta condicionada, no una privacidad demostrada; eliminar cookies o registros de aplicación no la demuestra. La descarga local completa es una alternativa futura, condicionada a viabilidad, autorización y pruebas sintéticas.
- **C-04 (niveles).** La aprobación documental, el diseño de R0, la implementación sintética y la habilitación de R1 se autorizan por separado. No se exigen decisiones exclusivas de R1 para autorizar diseño o pruebas sintéticas.
- **C-05 (observaciones).** Las observaciones del [registro vinculante](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) (OV-\*, incluidas las de §3.2 y las condiciones HR-A1, HR-M2 y HR-M4 de §4) son condiciones de cierre de los incrementos indicados.
- **C-06 (vinculación).** La Modalidad 2 permanece deshabilitada; la Modalidad 3 siempre disponible; no se transfieren datos entre expedientes y respuestas; no hay salidas, tasas ni rankings por organización.
- **C-07 (adenda).** La adenda temporal se incorpora como complemento normativo del paquete probatorio R2, sin modificar sus documentos aprobados; la siguiente revisión de la ERS la integrará. **N-02 sigue abierto** como condición de DIK-09.
- **C-08 (límites).** Ninguna decisión de esta acta autoriza implementación, datos reales, formularios publicados, contacto con participantes, importación de catálogos reales, cooperación o compromisos institucionales (IESS, SRI, Ministerio del Trabajo, INEC, Supercias, universidades), ni el cierre de las Puertas B o B-R.

## 7. Documentación derivada

Documentos derivados actualizados en 024-A.12 con la ERS v0.8 como base. La activación documental conserva los requisitos condicionados y no acredita funcionalidad de investigación implementada.

| Documento | Cambio | Naturaleza |
|---|---|---|
| AGENTS.md §2 | Estado actualizado (ATHENA v0.8; DIKE tras 023-C) | Corrección de estado |
| AGENTS.md §6 | Dominio B pendiente del ADR HER-04; UED en HERMES pendiente del ADR HER-07 | Requisitos y decisiones condicionadas |
| ROADMAP.md §3.1 | Líneas R0, R1 y OBS; UED y selector | Solo R0 documental autorizado, por incrementos separados |
| BACKLOG.md (MNEMOSYNE) | MNE-05 a MNE-07 planificados, pendientes de autorización individual | Sin nuevos incrementos operativos |
| TRACEABILITY-MATRIX.md §6 | Trazabilidad de RF-29 a RF-46 | Requisitos vigentes y condicionados |
| TEST-PLAN.md §4.1 | PA-16 a PA-30 planificadas y no ejecutadas; PA-27 a PA-30 inactivas para ejecución por C-02 | Aceptación planificada |
| DATA-GOVERNANCE.md §7 | Encuestas, almacenamiento, identificabilidad, precisión vinculante de OV-06-09, conservación y UED | Gobernanza documental |
| THEMIS-SAD-v0.1.md §10–§11 | Q-07, Q-08 y separación de dominios | Diseño de detalle pendiente |

## 8. Condiciones pendientes por nivel

- **Diseño de R0 (MNE-05 a MNE-07):** entrada en vigor cumplida (§11); sigue pendiente la autorización expresa de cada incremento. Catálogo territorial oficial aportado por el responsable; observaciones OV-\*, incluidas OV-05-11, OV-06-14 y OV-07-16 a OV-07-18. Contenido mínimo preparado en la §3.3 del registro vinculante. Trabajo documental, realizable sin Docker.
- **Implementación sintética:** D-17, D-18, ADR HER-04 y autorización expresa; con selector, D-32, D-37, D-41, el ADR de HER-07/D-41 y las condiciones HR-A1, HR-M2 y HR-M4.
- **Habilitación de R1:** CP-01 a CP-18; con selector, CP-19 a CP-22 y D-33, D-34, D-38 y D-40; designaciones de D-25 y D-26; fase cognitiva autorizada (CP-10). La Puerta B-R sigue **cerrada**.
- **Línea A (fuera de este paquete):** D-30, N-01, N-02 y OBS-02 antes de DIK-09.

## 9. Independencia de las revisiones

| Revisión | Ejecutor | Independencia |
|---|---|---|
| 024-A.3 | Sesión de TRABAJO que luego redactó 024-A.4, 024-A.5, 024-A.7 y 024-A.9 | Parcial respecto del paquete original de CASA |
| 024-A.6 | Misma sesión redactora | **Ninguna** (autorrevisión) |
| 024-A.6-R | Sesión hija lanzada por la sesión redactora, mismo modelo | **Limitada** |
| 024-A.8 | Sesión nueva, sin participación en la redacción ni delegación, de solo lectura (según el responsable) | **Independiente** (dictamen REPORTADO, informe no versionado) |
| 024-A.11 | Sesión de CASA sin participación en la redacción de 024-A.4 a 024-A.9, sin delegación y de solo lectura (según 024-A.11, comunicado por el responsable en 024-A.12) | **Independiente**; verificación puntual de VA-01, VA-02, integridad y autorización |

Las correcciones de 024-A.9 las redactó la misma sesión que redactó 024-A.4 a 024-A.7 y fueron verificadas independientemente en 024-A.11. Ninguna de estas revisiones documentales ejecutó pruebas de software, consultó fuentes institucionales ni verificó aspectos jurídicos.

## 10. Registro de autorización del responsable

**Fecha:** 15 de diciembre de 2026. **Procedencia:** declaración del responsable transmitida en la solicitud de PROMPT 024-A.9 (entorno TRABAJO). Texto conservado literalmente:

> «Autorizo las siguientes decisiones de THEMIS, condicionadas a la verificación de las correcciones de 024-A.9: D-14 — Aprobar ERS v0.8: Con las cláusulas C-01 a C-08 y los requisitos condicionados del selector.; D-15 — Aprobar adenda temporal R2: Mantener N-02 abierto.; D-16 — Autorizar la línea de investigación R0: Exclusivamente documental y sintética.; D-20 — Provincia y cantón opcionales: Con catálogo oficial y controles de divulgación.; D-21 — Excluir tamaño del lugar de trabajo: Durante la primera investigación.; D-22 — Excluir edad y género: Durante la primera investigación.; D-23 — Umbral inicial k = 10: Con supresión complementaria y evaluación de riesgo.; D-31 — Ratificar publicación anterior: Registrar formalmente el push ya realizado.; D-35 — Autorizar el diseño del selector: Sin habilitar su utilización con participantes reales.; D-36 — Contemplar organizaciones no encontradas: Con categorías alternativas y participación opcional.. No autorizo todavía implementación del selector, tratamiento de datos reales ni cierre de Puertas B o B-R.»

| Punto | Decisión del responsable | Fecha |
|---|---|---|
| D-14, D-15, D-16, D-20, D-21, D-22, D-23, D-31, D-35, D-36 | AUTORIZADAS el 15-12-2026 bajo condición; formalizadas al cumplirse §11 | 16-12-2026 |
| D-17, D-18, D-19, D-24 a D-30, D-32 a D-34, D-37 a D-41 | PENDIENTES | — |
| Autorización de MNE-05, MNE-06 y MNE-07 | PENDIENTE (separada) | — |
| Verificación final de 024-A.9 y entrada en vigor | CUMPLIDAS (024-A.11 y 024-A.12) | 16-12-2026 |

## 11. Condiciones de entrada en vigor

La ERS v0.8 y la adenda temporal entran en vigor, y las decisiones de la §10 dejan de estar condicionadas, solo cuando se cumplan **todas**:

1. **Verificación independiente y puntual satisfactoria** de la corrección de PA-23 (VA-01) y PA-30 (VA-02), de este registro de autorización y de la integridad del paquete (huellas de la §3), realizada por una sesión que no haya redactado 024-A.4 a 024-A.9.
2. **Ningún cambio posterior** en los documentos de la §3.2. Si la verificación exige correcciones, se aplican, se regeneran las huellas y se repite la verificación de los puntos afectados.
3. **Transición formal**, en un cambio separado y autorizado: actualizar el estado de esta acta a vigente, aplicar la §7 y, si el responsable lo autoriza, versionarla en Git. Este documento no autoriza commits ni publicaciones.

**Cumplimiento al 16 de diciembre de 2026:**

1. **Cumplido en 024-A.11:** verificación puntual independiente satisfactoria (§5).
2. **Cumplido en 024-A.12:** cotejo previo de las 18 huellas del acta y conservación intacta de los documentos de §§3.1–3.2.
3. **Cumplido en 024-A.12:** el responsable autorizó expresamente el paso 3 en la solicitud de este incremento. La edición separada de la ERS y la adenda por referencia son vigentes desde esa fecha; se aplica la §7. La transición es local y no autoriza commit ni push.

Las Puertas B y B-R permanecen cerradas. N-01, N-02, D-30 y OBS-02 continúan pendientes en la Línea A; DIK-09 y AFF-001 ejecutable siguen sin autorizar. APO-07 sigue pendiente y APO-08 sigue como propuesta. La cooperación con IESS, SRI, Ministerio del Trabajo, INEC, Supercias y universidades queda fuera del alcance funcional vigente.
