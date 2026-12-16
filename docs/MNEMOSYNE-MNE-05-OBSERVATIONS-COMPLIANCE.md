# THEMIS — Registro de cumplimiento de MNE-05 (OV-05-01 a OV-05-11)

**Estado: MNE-05 CERRADO DOCUMENTALMENTE PARA R0, VARIANTE S0.** Preparado en PROMPT 024-B.1 y corregido en 024-B.1.1, 024-B.1.3 y 024-B.1.5 (16 de diciembre de 2026, entorno TRABAJO). Registra cómo atienden las observaciones vinculantes OV-05-01 a OV-05-11 del [registro de observaciones](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) el [protocolo científico v0.1](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) y el [borrador de preregistro R0](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md); transcribe las decisiones del responsable de 024-B.1.3 y registra el traspaso autorizado de la verificación pendiente.

El registro de observaciones vinculantes conserva íntegramente sus criterios. El cierre documental de MNE-05 no da por satisfechos los criterios pendientes ni las verificaciones trasladadas (§5).

**Distinción de actos.**

| Acto | Estado al cierre 024-B.1.5 |
|---|---|
| Corrección documental | Realizada por la sesión redactora (§4) |
| Autorización metodológica | Decisiones del responsable transcritas en §3; solo para el diseño R0 |
| Verificación independiente | **APROBADO CON OBSERVACIONES** en 024-B.1.4, según comunicación del autor (§1) |
| Cierre documental | Autorizado expresamente por el autor el 16 de diciembre de 2026 para R0/S0, condicionado a las precisiones registradas en §1 |
| Validación funcional | **No realizada**: no hay implementación; las comprobaciones del protocolo, anexo C, son de escritorio |
| Autorización de investigación real | **No concedida**: Puertas B y B-R cerradas |

## 1. Verificaciones independientes

| Revisión | Dictamen | Procedencia |
|---|---|---|
| 024-B.1-R | **NO APROBADO** | Comunicado por el responsable en la solicitud de 024-B.1.1; informe no versionado |
| 024-B.1.2 | **NO APROBADO**: integridad confirmada y correcciones principales de 024-B.1.1 satisfactorias, con inconsistencias analíticas específicas pendientes | Comunicado por el responsable en la solicitud de 024-B.1.3; informe no versionado; sin huella ni citas literales disponibles |
| 024-B.1.4 | **APROBADO CON OBSERVACIONES** | Dictamen comunicado y aceptado por el autor en 024-B.1.5; se registra la comunicación, sin atribuir huella ni versionado al informe original |

Esta sesión no realizó ninguna de esas revisiones.

**Precisiones de cierre:** recuento de 024-B.1.3 corregido de 77 a 80 filas y adición de `SYN-A-21` (CD-1 falso y jornada que no satisface el criterio → CD-2 falso); 81 casos finales y cobertura de las 24 combinaciones de CD-2. PI-1 reserva la coexistencia declarada para P3; PI-4 limita SA-03 a los resultados especificados. Se distinguen las tasas no calculables con `N_val = 0` de los conteos de flujo T-14, y la brecha entre consentimientos y guardados de un conteo de abandonos.

## 2. Hallazgos de 024-B.1.2 y correcciones (según la solicitud de 024-B.1.3)

| Hallazgo | Corrección | Protocolo | Preregistro |
|---|---|---|---|
| CD-2 incompleta; CD-1 indeterminado con jornada variable | Matriz exhaustiva de cuatro estados; «jornada variable» como indicador auxiliar, no quinto estado; precedencia F > NAp > I > V | §7.3, §7.3.1 | §7.2 |
| CD-4: desglose no exhaustivo | Matriz con P1 a P5, combinaciones imposibles justificadas y suma verificada | §7.3.2 | §7.2 |
| Denominadores nulos y abandonos | «n.c.»; estado AB; regla SE/AB; guardado por envío explícito (PP-11) | §12.2, §13.2 | §8.1 |
| SA-03, HE-2, HE-4 | SA-03 por resultado, tabla y variante, T-16 excluida, E3 y E4 condicionales; bandas B1 a B5; HE-4 con cuatro estados y base mínima (PP-12) | §6.1, §6.2, §13.5.1 | §3.1, §3.2, §8.4 |
| CD-3 | Vinculado a PI-2 como complementario; no mide subordinación | §4, §7.3, §13.3 | §2, §7.2, §8.2 |
| PI-5 y T-13 | T-13 solo E1; V04 nunca por cantón; PI-5 armonizada | §4, §9, §13.3 | §2, §8.2 |
| T-16 | Denominadores independientes T-16a a T-16d; solo S1 | §13.3 | §8.2 |
| V12 = NA | En nota, con fila «V12 sin valor sustantivo» | §6, §13.2, §13.3 | §3, §8.1, §8.2 |
| Barras verticales en matrices | Notación `N_apl(Y; X = x)`; validación estructural (§6) | Encabezado, §13.2 | Encabezado, §8.1 |
| Regla de parada | Alternativa A′ con reglas PA′-1 a PA′-13 | §10.3 | §6 |
| Fase cognitiva y secuencia | Texto armonizado; secuencia de 12 pasos | §10.4, §20 | §16 |
| Casos sintéticos | Grupos A a F | Anexo C | — |

## 3. Autorización del responsable (transcripción literal de la solicitud de 024-B.1.3, §3)

> ## 3. Ratificación expresa del autor
>
> Mediante el envío de este prompt, el autor ratifica las siguientes decisiones para el diseño documental R0 de THEMIS.
>
> ### PP-02 — APROBADA
>
> Incluir prácticas y pasantías remuneradas como categoría propia.
>
> Mantener excluidas las prácticas y pasantías no remuneradas.
>
> Aplicar SA-02 como análisis de sensibilidad.
>
> Esta inclusión no determina por sí misma la naturaleza jurídica de la relación.
>
> ### PP-07 — APROBADA
>
> Omitir:
>
> - Intervalos de confianza de interpretación poblacional.
> - Errores estándar de interpretación poblacional.
> - Medidas de precisión inferencial no justificadas.
> - Generalizaciones estadísticas a la población ecuatoriana.
>
> Mantener el análisis descriptivo y exploratorio de la muestra alcanzada.
>
> ### PP-08 — APROBADA
>
> Mantener SA-05 desactivado.
>
> Su eventual activación requerirá:
>
> - Fuente oficial verificable.
> - Comparabilidad de categorías.
> - Comparabilidad temporal.
> - Comparabilidad de población y universo.
> - Justificación metodológica.
> - Autorización expresa del autor antes del depósito.
>
> No consultar todavía fuentes externas ni aplicar ponderaciones.
>
> ### PP-09 — APROBADA
>
> Adoptar S0 como variante científica básica.
>
> S0 contempla exclusivamente la Modalidad 3.
>
> Excluir de S0:
>
> - V18.
> - V19.
> - Actividad económica registrada.
> - Selector institucional.
> - Identificadores empresariales asociados a respuestas.
>
> Mantener S1 como variante futura condicionada.
>
> La Modalidad 2 permanece deshabilitada.
>
> Esta decisión no elimina el UED ni el futuro desarrollo del selector institucional dentro de THEMIS.
>
> ### Traspaso de observaciones — APROBADO
>
> Autorizar el traspaso de la verificación pendiente de:
>
> - OV-05-02.
> - OV-05-04.
> - OV-05-06.
> - OV-05-07.
> - OV-05-08.
> - OV-05-10.
> - OV-05-11.
>
> El traspaso debe seguir los destinos establecidos en 024-B.1.2.
>
> Se preservan íntegramente los criterios vinculantes.
>
> El traspaso no equivale al cumplimiento ni al cierre de las observaciones.
>
> ### PP-03 — ADOPCIÓN PROVISIONAL
>
> El autor adopta provisionalmente la alternativa A′:
>
> - Objetivo operativo: 300 respuestas válidas.
> - Máximo estricto: 500 respuestas guardadas.
> - Duración máxima: 56 días naturales.
> - Sin ventana de gracia.
> - Sin reposición automática.
> - Sin extensión basada en los resultados obtenidos.
>
> Esta decisión deberá validarse y ratificarse definitivamente antes del depósito del preregistro y del cumplimiento de CP-06.
>
> No constituye autorización de captación real.
>
> ### Decisiones restantes
>
> - PP-01: mantener provisionalmente la regla de más horas acumuladas; resolver en MNE-07.
> - PP-04: mantener provisionalmente conteos agregados por canal; resolver en MNE-06.
> - PP-05: omitir provisionalmente el indicador de pluriempleo; resolver en MNE-06.
> - PP-06: mantener provisionalmente los indicadores actuales; resolver en MNE-06/MNE-07.
> - PP-10: mantener pendiente el criterio antiabuso definitivo hasta los incrementos y controles correspondientes.
>
> No modificar las decisiones D previamente formalizadas.
>
> Registrar literalmente la autorización del autor contenida en esta sección.

**Fecha:** 16 de diciembre de 2026. **Procedencia:** solicitud de PROMPT 024-B.1.3 (entorno TRABAJO). La solicitud precisa que la ratificación **no** autoriza ninguna actividad real. Los destinos del traspaso se toman de la §12 de esa solicitud, que los presenta conforme a 024-B.1.2; el informe de 024-B.1.2 no está disponible en el repositorio. PP-11 y PP-12 son propuestas nuevas de 024-B.1.3 y **no** están ratificadas.

## 4. Matriz de cumplimiento

| Observación | Documento y sección | Estado | Evidencia documental | Condiciones pendientes |
|---|---|---|---|---|
| **OV-05-01** Población objetivo | Protocolo §8.2, §8.3; preregistro §5 | Atendida documentalmente | Inclusión y exclusión explícitas; PP-02 ratificada (prácticas remuneradas incluidas, no remuneradas excluidas, SA-02) | Redacción de F2 en MNE-07; revisión jurídica de categorías; verificación independiente |
| **OV-05-02** Período de referencia | Protocolo §7.2, §8.4, §8.6; preregistro §5, §7.1 | Atendida parcialmente; **traspaso autorizado** | Período único; V05 último estado; trayectoria y duración como excepciones; tabla de períodos por variable | §5: MNE-06 y MNE-07; IR-A1 y HR-A2 abiertos |
| **OV-05-03** Muestreo | Protocolo §10.2, §10.3; preregistro §6 | Atendida documentalmente; **pendiente de decisión** definitiva | Canales declarados y fechados; A′ adoptada provisionalmente con reglas PA′-1 a PA′-13 | Ratificación definitiva de PP-03 antes del depósito y de CP-06; PP-04 y PP-10; CP-17 |
| **OV-05-04** Preregistro | Preregistro completo; RL-07 y geografías equivalentes en §10; condiciones en §16 | Atendida parcialmente; **traspaso autorizado** | Borrador R0 con huella (§7); reglas de duplicados y de geografías equivalentes; secuencia no circular | §5: MNE-06 y depósito previo a la primera respuesta sustantiva |
| **OV-05-05** Hipótesis descriptivas | Protocolo §5, §6, §6.1, §6.2; preregistro §3 | Atendida documentalmente | HE-1 a HE-3 no confirmatorias; HE-2 con bandas exhaustivas; HE-4 con cuatro estados | Verificación independiente; PP-12 antes del depósito |
| **OV-05-06** Análisis e intervalos | Protocolo §13.2 a §13.5, §13.7; preregistro §8 | Atendida documentalmente en MNE-05; **traspaso autorizado** de la verificación de salidas | RF-37 atendido documentalmente; PP-07 ratificada; bases nulas definidas | §5: MNE-09 y PA-21 |
| **OV-05-07** Sesgos y limitaciones | Protocolo §11, §18; preregistro §13 | Atendida parcialmente; **traspaso autorizado** | Matriz de amenazas y limitaciones | §5: MNE-09 |
| **OV-05-08** Tasa de participación | Protocolo §10.3, §12.3; preregistro §10 | Atendida parcialmente; **traspaso autorizado** | Eventos y respuestas solo en conteos agregados | §5: MNE-06 |
| **OV-05-09** Separación de resultados | Protocolo §13.1, §14; preregistro §3.2, §15 | Atendida documentalmente | RF-39 fuera hasta APO-07 y APO-08; T, I y F sin equipararlos con probabilidades | APO-07 pendiente; APO-08 propuesta |
| **OV-05-10** Organización empleadora | Protocolo §10.5, §19; preregistro §4 | Atendida documentalmente para S0; **condicionada a otro incremento** para S1; **traspaso autorizado** | S0 ratificada (PP-09); S1 condicionada; Modalidad 2 deshabilitada; regla de prioridad y análisis de V19 para S1 | §5: condiciones del selector |
| **OV-05-11** Valores derivados | Protocolo §10.5, §18; preregistro §4, §13 | **Condicionada a otro incremento** (solo S1); **traspaso autorizado** | Limitación declarada | §5: MNE-09 si se habilita S1 |

**No atendida:** ninguna.

## 5. Traspaso autorizado de verificación

Autorizado por el responsable en 024-B.1.3 (§3). No modifica los criterios normativos ni cierra ninguna observación. **Responsable** de cada traspaso: el responsable del proyecto, que autoriza el incremento de verificación; la ejecución corresponde al incremento indicado.

| Observación | Evidencia documental existente | Evidencia pendiente | Incremento de verificación | Condición de cierre | Autorización del traspaso |
|---|---|---|---|---|---|
| OV-05-02 | Período único y tabla por variable (protocolo §8.6); empleo y organización de referencia propuestos (§8.4) | **MNE-06:** evidencia por variable y período de referencia. **MNE-07:** empleo y organización de referencia, comprensión y aplicación temporal | MNE-06; MNE-07 | Cada variable del diccionario declara su período; IR-A1 y HR-A2 resueltos conjuntamente y validados | 024-B.1.3 (§3) |
| OV-05-04 | Borrador R0 con huella; RL-07; regla de geografías equivalentes; condiciones del depósito (preregistro §16) | **MNE-06:** lista versionada de geografías equivalentes. **R1:** depósito previo a la primera respuesta sustantiva, verificado mediante CP-04 | MNE-06; paso 8 y paso 9 de la secuencia (protocolo §20) | Lista en el diccionario; depósito con huella verificado como CP-04 | 024-B.1.3 (§3) |
| OV-05-06 | Cumplimiento documental de RF-37 en MNE-05: denominadores, bases nulas, matriz única y PP-07 | **MNE-09:** salidas reproducibles sin intervalos no preregistrados; PA-21 | MNE-09 | PA-21 verde con respuestas sintéticas | 024-B.1.3 (§3) |
| OV-05-07 | Matriz de sesgos y limitaciones | **MNE-09:** advertencias, población alcanzada, tamaño de muestra, fechas, sesgos y desviaciones en las salidas | MNE-09 | Plantillas de salida verificadas | 024-B.1.3 (§3) |
| OV-05-08 | Lista de eventos y respuestas agregados (protocolo §12.3) | **MNE-06:** diccionario de contadores agregados, sin registros individuales enlazables de filtros o consentimiento | MNE-06 | Diccionario de metadatos conforme | 024-B.1.3 (§3) |
| OV-05-10 | S0 ratificada como variante básica; condiciones de S1 (protocolo §10.5) | Mantener las condiciones de S1, C-02 y las decisiones aplicables (D-38, D-41); V18, P18, PAR y actividad registrada en el diccionario solo si se habilita S1 | MNE-06 (OV-06-12, OV-06-14) si se habilita S1; decisiones D-38 y D-41 | Variante declarada en el depósito; en S1, modalidad y regla de prioridad preregistradas | 024-B.1.3 (§3) |
| OV-05-11 | Limitación declarada (protocolo §10.5, §18) | **MNE-09, únicamente si se habilita S1:** advertencias sobre valores derivados y análisis de calidad | MNE-09 (solo S1) | Salidas verificadas | 024-B.1.3 (§3) |

**OV-05-01, OV-05-03, OV-05-05 y OV-05-09** no requieren traspaso: su evidencia es documental en MNE-05, sujeta a la verificación independiente y, en OV-05-03, a la ratificación definitiva de PP-03.

**IR-A1 y HR-A2 siguen abiertos** hasta su resolución coordinada en MNE-07 (OV-07-01 a OV-07-04 y OV-07-16), con validación en la fase cognitiva (CP-10).

| Condición trasladada | Verificación pendiente |
|---|---|
| T-16c y RL-08 | Armonizar el denominador y la exclusión de análisis de organización antes de habilitar S1. S1 queda fuera del cierre. |
| PP-03 (A′) | Sigue provisional. Definir el instante exacto de corte y el tratamiento atómico de lotes concurrentes antes del depósito y ratificar PP-03 antes del depósito y de CP-06. |
| PP-10 | Resolver el criterio antiabuso en CP-17 y cumplir las condiciones previas al depósito. |
| PP-11 | Resolver guardado y abandono en MNE-07. |
| PP-12 | Resolver la base metodológica mínima de HE-4 antes del depósito. |

## 6. Validación estructural de Markdown

**Método.** Script de PowerShell de solo lectura, ejecutado en el directorio temporal de la sesión (no forma parte del repositorio), sobre el protocolo y el preregistro leídos en UTF-8:

1. Agrupa las líneas consecutivas que empiezan por `|` en tablas.
2. Comprueba que la segunda fila sea un separador válido.
3. Cuenta en cada fila las barras verticales **no escapadas** y exige el mismo número que en el encabezado (mismo número de celdas).
4. Exige barra final en cada fila.
5. Detecta barras verticales dentro de bloques de código en celdas, que GFM interpretaría como separadores.
6. Compara cada tabla del preregistro, fila por fila, con las tablas del protocolo.

**Resultados sobre los textos finales de 024-B.1.5:**

| Comprobación | Protocolo | Preregistro |
|---|---|---|
| Tablas | 40 | 22 |
| Filas comprobadas | 419 | 202 |
| Separadores inválidos | 0 | 0 |
| Filas con número de celdas distinto del encabezado | 0 | 0 |
| Filas sin barra final | 0 | 0 |
| Barras verticales dentro de código | 0 | 0 |
| Tablas del preregistro idénticas a una del protocolo | — | 17 (bandas, HE-4, parámetros y magnitudes de A′, reglas PA′, componentes de afiliación, estados E1 a E4, CD, estados de jornada, matriz CD-2, matriz CD-4, estados de respuesta, denominadores, matriz única, sensibilidad, SA-03, secuencia) |
| Tablas propias del preregistro | — | 5 (información del estudio, hipótesis condensadas, grupos de variables, reglas RL condensadas, alcance por línea) |

La notación `N_apl(Y; X = x)` elimina las barras verticales de las fórmulas. Una búsqueda de texto adicional encontró filas con varios bloques de código en la misma celda o fila, que no contienen barras internas (confirmado por la comprobación 5).

## 7. Huellas SHA-256

Archivos con LF (sin CR). La huella de este registro se informa externamente en el informe de 024-B.1.5.

| Documento | SHA-256 | Bytes |
|---|---|---|
| `docs/MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md` (024-B.1.5) | `F645A96D0C6D544215791BA41471044E329D7A639940096186D7D0DFCEE8E948` | 88 165 |
| `docs/MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md` (024-B.1.5) | `3AB378FD6BCB1CC540C7A632E4D314FE73E45C0A548F24920910EF50D2EEAAA9` | 36 842 |

Huellas de 024-B.1.3 verificadas antes del cierre: protocolo `255786E919957F4FDC8CFC43D3D3D1F35D14CDC048CFA3E9E67327F2BA3DDBC2`; preregistro `A50B34067BBA1BC754909197DE2F84E89828F7D55DFF2F8C5420D8160A21DC86`; registro `B6AE4BE9F76E0172770E438A4F0C229F3232BB5530C20E9C93968B6CA7C14DCA`.

Huellas sustituidas: 024-B.1 (protocolo `FEBD44B9…E952`; preregistro `E944330C…9D9F`; registro `07BAA84C…9119`) y 024-B.1.1 (protocolo `1E6BF3A2…DEEC`; preregistro `36495C08…037A`; registro `72C38E80…D34E`).

**Documentos protegidos, comprobados sin cambios al cierre:**

| Documento | SHA-256 |
|---|---|
| `docs/THEMIS-ERS-v0.8.md` | `07CB5C8BD6C19A605A3FBEFAF4A25B0BBB046BB74515C5DFCCD33CCB6DFAEA9C` |
| `docs/ATHENA-ERS-v0.8-APPROVAL.md` | `CD02E35EA499E97F5C4873C8ED1C28C744A023CFE70E7DBA5E172E9CF15B5E7F` |
| `docs/THEMIS-ERS-v0.4.md` | `CAE5A9A73214FF340D01521343D5D98E924920A9FA88B8DB73706C16AF325D87` |
| `docs/THEMIS-ERS-v0.5.md` | `E32435FCBFE0B3C4473A7895F2A0738D848D437A22099781E2E69B58A8DF7E44` |
| `docs/THEMIS-ERS-v0.6.md` | `81193FE1746B68C081E4BAB99273792D73DC7427622267C915950D5FB45F88A3` |
| `docs/THEMIS-ERS-v0.7.md` | `8EF2BFDACC92598C76F8A8E5E74407F15927F29EB4F2247FA6688166068E2299` |
| `docs/THEMIS-ERS-v0.8-CANDIDATE.md` | `53F05E7FD043DE29D9DF9DCB968D75839EC5F8C753C90B58990F7237A8270E69` |
| `docs/R2-TEMPORAL-ADDENDUM-CANDIDATE.md` | `CDB35627C2AC7E1EF2D29E310F42EB40B19C9809A5382FA6292927B0C17F3D86` |
| `docs/MNEMOSYNE-R0-BINDING-OBSERVATIONS.md` | `5D9B95A331DF37A380B4FF29A6FA7B7DB49801811109DB8E790F6DEA6A239B0B` |
| `docs/THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md` | `9DDE13C7ECE90DA0179775C13AEC1CC3C530CA77C8822F04022544C78149F1F1` |
| `docs/MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md` | `CA9EE0DEE63678C878E1F6E1A6C0E42EE02812B631C0FF38E3AEE9AED2DF9969` |
| `docs/MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md` | `58EE2F7E159CED001AA1B35C55A47C0993BA58729CE064286740367694E05161` |
| `docs/DATA-GOVERNANCE.md` | `1279628FD21489EAD68880DF8D881AC4AFEAAA711FEEBAF92C916963B48540A4` |
| `docs/TEST-PLAN.md` | `CEE51AA7119DCA69733950B825769C960250EA309788A8D7C94B576026D5D46B` |

## 8. Límites de este incremento

- Sin código, bases de datos, migraciones, Docker, instalaciones, formularios, fase cognitiva, contacto con personas, catálogos reales ni consultas a sistemas institucionales o fuentes externas.
- Sin depósito del preregistro. Sin implementación del selector ni de AFF-001. DIK-09 sin cerrar. Puertas B y B-R cerradas. MNE-06 preparado, pendiente de autorización; MNE-07 no iniciado.
- Sin cambios en documentos protegidos. El autor autorizó el commit local de los siete archivos del cierre; no autorizó el push.
