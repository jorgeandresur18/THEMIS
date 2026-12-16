# THEMIS — Registro de cumplimiento de MNE-06 (OV-06-01 a OV-06-14)

**Estado: MNE-06 CERRADO DOCUMENTALMENTE PARA R0, VARIANTE S0 (PROMPT 024-B.2.6).** Preparado en PROMPT 024-B.2, consolidado en PROMPT 024-B.2.2, **corregido en PROMPT 024-B.2.4** (16 de diciembre de 2026, entorno TRABAJO) tras la revisión independiente 024-B.2.3, verificado de forma focalizada en 024-B.2.5 (dictamen favorable) y **cerrado por autorización expresa del responsable en 024-B.2.6** (§14). Registra cómo atienden las observaciones OV-06-01 a OV-06-14 del [registro de observaciones vinculantes](MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) el [diccionario de variables](MNEMOSYNE-DATA-DICTIONARY-v0.1.md) y la [especificación del catálogo territorial](MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md), y la parte de MNE-06 de los traspasos autorizados en MNE-05. Trabajo exclusivamente documental y sintético. **Ninguna observación se declara cerrada**; los criterios vinculantes no se modifican.

| Acto | Estado |
|---|---|
| Corrección o redacción documental | 024-B.2 y 024-B.2.2 (sesión redactora original); **024-B.2.4** (sesión de remediación, que no hizo la revisión 024-B.2.3 y que actuó antes como verificadora independiente de MNE-05 en 024-B.1.2 y 024-B.1.4) |
| Revisión independiente 024-B.2.3 | **APROBADO CON CORRECCIONES** (comunicado por el responsable en la solicitud de 024-B.2.4; informe no versionado) |
| Decisiones del responsable incorporadas | 024-B.2.2 (§4.1) y 024-B.2.4 (§4.2, transcripción literal) |
| Comprobaciones de 024-B.2.4 | Cotejos de escritorio y de fuentes de la sesión de remediación; **no son revisión independiente** ni validación funcional |
| Verificación independiente focalizada del delta de 024-B.2.4 | **024-B.2.5: favorable**, con siete observaciones no bloqueantes (comunicado por el responsable en la solicitud de 024-B.2.6; informe no versionado) |
| Cierre | **Autorizado** por el responsable en 024-B.2.6, exclusivamente para R0 y la variante S0 |
| Validación funcional | No realizada: no hay implementación |
| Autorización de investigación real | No concedida: Puertas B y B-R cerradas |

## 1. Estados utilizados

| Estado | Significado |
|---|---|
| Atendida documentalmente | El texto exigido existe; pendiente de verificación independiente |
| Atendida parcialmente | Existe el diseño, pero el criterio exige un insumo o evidencia aún no disponible |
| Pendiente de decisión | El criterio exige una decisión del responsable |
| Pendiente de insumo | El criterio exige un insumo externo no aportado |
| Condicionada a S1 | Aplicable solo si se habilita S1; fuera del alcance S0 (PP-09 ratificada; traspaso de OV-05-10) |

## 2. Matriz de cumplimiento OV-06

| Observación | Documento y sección | Estado | Evidencia documental | Condición pendiente |
|---|---|---|---|---|
| **OV-06-01** Provincia y cantón opcionales del lugar de trabajo | Diccionario §2.1, §3 (V02, V16), §4.1, §6 | Atendida documentalmente | V02 y V16 opcionales (decisión 6 de 024-B.2.4), del lugar efectivo de trabajo y nunca del domicilio; V16 dependiente de V02 y solo con `fixed_site`; códigos de la DPA 2026 (24 provincias, 222 cantones regulares); `special_or_undetermined` distinto de NS, NA y PNR; ningún código especial en V02 ni V16 (RL-04 (h)) | Verificación independiente |
| **OV-06-02** Región derivada sin casos indefinidos | Diccionario §3 (V01), §6; especificación §2.3, §4, §9.3, §9.6 | Atendida documentalmente | Tabla provincia → región con fuente INEC (Costa 7, Sierra 10, Amazonía 6, Insular 1); `multi_province` → `region_multi`; `special_or_undetermined` y estados → `region_unknown`; provincia sin región → versión rechazada; correspondencia `R1`–`R4` ↔ `region_*` | Verificación independiente |
| **OV-06-03** Remoto, itinerante y sin lugar fijo | Diccionario §6, §7.2; especificación §4 | Atendida documentalmente | PP-13 ratificada: V02 opcional para `remote`, sin cantón y sin domicilio; riesgo residual provincial documentado | Revisión en PA-23 (MNE-10), según el criterio original |
| **OV-06-04** Catálogo territorial oficial | Especificación §1, §3, §6, §7, §9.1, §9.2, §9.5, §9.6 | Atendida documentalmente | DPA 2026 (principal) y CGE 2026 (complementaria); diez fuentes con huella completa; derivados locales con manifiesto completado; TC-01 a TC-13; discrepancias de Sinaí-Cuchaentza, `160167` y homonimia «MORONA» documentadas sin reasignación; Marco Maestro SIEH 2021 excluido como referencia normativa | Condiciones de reutilización sin verificar; cotejo integral con `cge2026.xls` pendiente; verificación independiente |
| **OV-06-05** Geografías equivalentes | Especificación §2.5, §5, §9.4, TS-10; diccionario §3 (V01), §6 | Atendida documentalmente | Lista estructural: Insular ↔ Galápagos; ninguna provincia con un solo cantón; equivalencias dinámicas por tabla con TS-10 completado con recuentos | Casos sintéticos ejecutables en MNE-08, según el criterio original |
| **OV-06-06** Ciudad frente a cantón | Diccionario §3 (V16); especificación §2.6, TC-11 | Atendida documentalmente | Búsqueda por nombres oficiales y cabeceras DPA 2026, filtrada por V02; proyección para el instrumento sin códigos parroquiales; no se almacenan alias, consultas, parroquias, direcciones ni coordenadas (TS-11, TS-14, TS-16, TS-17, DD-46) | Verificación independiente |
| **OV-06-07** Duplicados legítimos frente a técnicos | Diccionario §5.4 (RL-07), §2.2 (K02, K03), §8 | Atendida documentalmente | Solo duplicados técnicos por clave de envío o huella de lote y posición; respuestas idénticas de envíos distintos se conservan sin marca | Verificación independiente |
| **OV-06-08** Estados de desconocimiento y no respuesta | Diccionario §4, §4.1, §3 | Atendida documentalmente | Matriz completa para las 17 variables declaradas; regla SE/AB por condición de presentación contrastada con el protocolo cerrado (DD-49 a DD-54); NS en V07, V09 y V12; V05 sin NA; NA en V12 y V14_nn | Verificación independiente |
| **OV-06-09** Umbral y regla de agregación | Diccionario §3, §7.2, §11.2.1 | Atendida documentalmente | `k = 10` necesario, pero no suficiente (decisión 7); niveles máximos y colapsos preregistrados por variable; regla V03-AGG propuesta (PP-14) | Ratificación de PP-14 antes del depósito; verificación independiente |
| **OV-06-10** Variables excluidas | Diccionario §2.4 | Atendida documentalmente | V15, edad y género excluidos (D-21, D-22); pluriempleo omitido (PP-05); M02 excluida (decisión 2) | — |
| **OV-06-11** Rangos de remuneración | Diccionario §3 (V09), §11.3 | Atendida documentalmente | Múltiplos exactos del SBU autorizados (decisión 1); referencia sintética R0 = USD 482; marcador explícito: valor y año de R1 por verificar y congelar antes del piloto; `p1` nunca se lee como infracción | Verificación del valor y del año de R1 antes del piloto |
| **OV-06-12** V18 y V19 | Diccionario §2.4, §9 | **Condicionada a S1** | Identificadores reservados; excluidos en S0 (decisión 4) | Solo si se habilita S1 (D-38, D-41, C-02) |
| **OV-06-13** Catálogo del selector sintético | Diccionario §9 | **Condicionada a S1** | No se desarrolla el catálogo empresarial | Solo si se habilita S1 |
| **OV-06-14** Actividad declarada frente a registrada; procedencia individual | Diccionario §2.4, §3 (V03), §9, §11.2 | Atendida para S0 en lo aplicable; **condicionada a S1** el resto | V03 declarada sobre CIIU 4.1 V2 con agrupación THEMIS (no oficial del INEC); `act_g11` corregido; regla de no inferencia; `V20`, `P18` y `PAR` reservados | Definición de V20, P18 y PAR solo si se habilita S1 |

**No atendida:** ninguna.

### 2.1 Estado definitivo al cierre (024-B.2.6)

La matriz anterior conserva la evidencia de 024-B.2.4. Tras la verificación focalizada favorable 024-B.2.5 y la autorización de cierre, el estado definitivo para R0/S0 es:

| Estado definitivo | Observaciones | Verificación trasladada (sin cerrar el criterio original) |
|---|---|---|
| **Satisfecha documentalmente** | OV-06-01, OV-06-02, OV-06-06, OV-06-07, OV-06-08, OV-06-09, OV-06-10 | Casos ejecutables de estados, saltos y alias en MNE-08; PP-14 antes del depósito (OV-06-09) |
| **Satisfecha documentalmente, con verificación trasladada** | OV-06-03 | PA-23 en **MNE-10** (remotos; mantener o reducir el cantón) |
| | OV-06-04 | Condiciones de reutilización (antes de incorporar catálogos al repositorio); cotejo integral con `cge2026.xls` en **MNE-08** o verificación posterior; CP-12 del manifiesto |
| | OV-06-05 | Casos sintéticos ejecutables de equivalencias en **MNE-08** |
| | OV-06-11 | Valor y año del SBU de R1, verificados y congelados antes del piloto; presentación de límites en **MNE-07** |
| | OV-06-14 (parte S0) | Etiquetas de V03 sin términos jurídicos en **MNE-07** |
| **Condicionada a S1** | OV-06-12, OV-06-13, OV-06-14 (V20, P18, PAR) | Solo si se habilita S1 (D-38, D-41, C-02) |

Ninguna observación queda sin atender. Los criterios vinculantes del registro original no se modifican.

## 3. Revisión 024-B.2.3 y correcciones de 024-B.2.4

### 3.1 Resolución por hallazgo

Los hallazgos se toman de la solicitud de 024-B.2.4. Esa solicitud enumera ocho correcciones complementarias para H-05 a H-11 sin asignarlas una a una; la numeración de la tabla siguiente sigue su orden, la asignó la sesión de remediación y **no coincide** con la del informe original a partir de H-06. La correspondencia con los identificadores originales consta en §3.3.

| Hallazgo | Corrección realizada en 024-B.2.4 | Ubicación | Trasladado a etapas posteriores |
|---|---|---|---|
| **H-01** Actividad económica | `act_g11` = lugar de trabajo declarado en un hogar que actúa como empleador; no identifica la categoría jurídica de trabajo doméstico remunerado, su régimen ni una relación laboral; ninguna regla infiere modalidad, régimen ni afiliación desde V03; `act_g11` como indicador de riesgo de divulgación | Diccionario §3 V03, §7.2, §11.2; DD-42, DD-47, DD-48 | Etiqueta visible de `act_g11` sin términos jurídicos (MNE-07); riesgo de represalias en PA-23 (MNE-10) |
| **H-02** Catálogo territorial | Sinaí-Cuchaentza: discrepancia interna de la DPA (`9009`/`900951` en CODIGOS y CANTONES frente a `140190` en PARROQUIAS) y frente al CGE (`14 01 90`); `160167` SHUAR PASTAZA ausente de CODIGOS y presente en PARROQUIAS y en el CGE; homonimia «MORONA» `9009`/`1401`; recuentos 1 048 frente a 1 049; sin asignaciones automáticas (TC-12, TC-13) | Especificación §3, §9.2, §9.5; TS-15, TS-16, TS-19; diccionario §3 V16, §6 | Resolución por la fuente oficial o por decisión documentada en una versión nueva del catálogo |
| **H-03** Estados de respuesta | Regla SE/AB por condición de presentación (positiva o de exclusión); V16 = SE cuando V17 es AB; contraste con el protocolo cerrado sin conflicto normativo (§3.2) | Diccionario §4.1, §6; DD-49 a DD-54 | Implementación de las condiciones de presentación (MNE-07); casos ejecutables (MNE-08) |
| **H-04** Unidades especiales | Zonas 90 siempre `special`, no seleccionables y sin región; nunca en V02 ni V16 (RL-04 (h)); solo `special_or_undetermined`; DD-19 y TS-05 armonizados con la especificación §2.2, §4 y §9.2 | Diccionario §3 V02, V16, §5.4, §6; DD-19, DD-55; especificación §2.2, §4, §8, TS-05, TS-18 | — |
| **H-05** Procedencia parroquial del alias | `cabecera_parish_code` solo como procedencia local; proyección para el instrumento con cuatro columnas y solo cantones regulares (TC-11) | Especificación §2.6, §3, §9.1, §9.5; TS-17 | Generación de la proyección (MNE-08 o implementación sintética autorizada) |
| **H-06** Huellas | Huellas SHA-256 completas y bytes de las diez fuentes y de los diez archivos derivados, incluidos `MANIFIESTO_hashes.csv` y `verificaciones.csv`; recalculadas sin cambios | Especificación §9.1; diccionario §3 V03; §11 de este registro | — |
| **H-07** Marco Maestro SIEH 2021 | Excluido como referencia normativa; conservado solo como contexto, con huella | Especificación §1, §9.1, §9.7 | Cualquier uso futuro, sujeto a PP-08 |
| **H-08** Correspondencias de códigos | Tabla fuente → derivado → código analítico para provincia, cantón, CGE, unidades especiales, región y V03 | Especificación §9.6; diccionario §3 V01, V03 | — |
| **H-09** Referencias y etiquetas desfasadas | Estados de D-28, M02, V14_nn y PP; descripción de `9009`; cotejo nominal de zonas 90; DD-08, DD-09, DD-39; etiqueta de `act_g11`; estados de los documentos | Diccionario §2, §3, §7, §10, §11, anexo A; especificación §1, §7, §9.2; este registro | — |
| **H-10** Rutas personales absolutas | Sustituidas por `<FUENTES_LOCALES>`; ninguna ruta absoluta en los tres documentos | Especificación §9.1 | — |
| **H-11** Agrupación de V03 | Regla jerárquica V03-AGG (N0 a N3), elegida solo con bases de fila, aplicada a toda la tabla; **propuesta PP-14** | Diccionario §11.2.1; DD-56, DD-57 | Ratificación de PP-14 antes del depósito |
| **C-08** Manifiesto y TS-10 | Manifiesto de la versión local completado según la plantilla de §6; TS-10 con recuentos, supresión primaria, equivalencia dinámica y supresión complementaria | Especificación §9.1, §8.1 | Verificación por revisor distinto (CP-12) |

### 3.2 H-03: contraste con el protocolo cerrado

- **Protocolo cerrado.** §12.2: «Un ítem no presentado es SE si la regla de salto, aplicada a las respuestas anteriores guardadas, lo excluye; en otro caso es AB. Un ítem no presentado por abandono nunca se clasifica automáticamente como SE». §7.3.2: con V06a en NS, PNR, OM **o AB**, V06b y V06c son NAp (SE) y CD-4 es I. §7.2, regla 5: E3 y E4 son no aplicables si y solo si V06a no es Sí.
- **Aplicación en el diccionario (§4.1).** La regla de salto se evalúa como condición de presentación sobre los valores guardados. Una condición positiva (V16; V06b; V06c) no se cumple si el filtro es NS, PNR, OM o AB, y el ítem es SE. Una condición de exclusión (V02) se cumple si el filtro es OM o AB, y el ítem no alcanzado es AB.
- **Resultado (024-B.2.4; sin cambios en el cierre).** Coincide con §7.2 y §7.3.2. Respeta §12.2 porque el SE procede de la condición, no del abandono. **No se identifica conflicto normativo** y MNE-05 no se modifica. Se registra la alternativa: si se interpretara que §12.2 impide el SE cuando el filtro es AB, el conflicto estaría dentro del propio protocolo, entre §12.2 y §7.3.2, y requeriría una decisión expresa del responsable. MNE-06 no lo resuelve por sí mismo.

### 3.3 Correspondencia entre los hallazgos originales de 024-B.2.3 y las correcciones de 024-B.2.4 **[024-B.2.6]**

Correspondencia **aportada por el responsable** a partir del informe original de 024-B.2.3 (no versionado). La verificación 024-B.2.5 la había reconstruido por temas. No cambia ninguna corrección: solo vincula identificadores.

| Hallazgo original (024-B.2.3) | Corrección (numeración de §3.1) |
|---|---|
| H-01 a H-05 | H-01 a H-05, respectivamente |
| H-06 | H-06 y H-07 |
| H-07 | H-08 |
| H-08 | H-09 |
| H-09 | H-10 |
| H-10 | H-11 |
| H-11 | C-08 y precisiones informativas correspondientes |

### 3.4 Observaciones de la verificación focalizada 024-B.2.5 **[024-B.2.6]**

El responsable aceptó las siete observaciones como **no bloqueantes** y el traslado de las verificaciones pendientes. El informe no está versionado; se registran las observaciones identificadas en la solicitud de 024-B.2.6, sin ampliar el alcance ni alterar decisiones metodológicas.

| Observación | Tratamiento en 024-B.2.6 |
|---|---|
| Correspondencia de identificadores de 024-B.2.3 reconstruida por temas | Registrada con la correspondencia aportada por el responsable (§3.3) |
| Referencia de M02 al preregistro | **Errata corregida**: M02 figura en el preregistro §7, no en §12 (§5) |
| Rótulo de la tabla «Distinción de ausencias» | **Errata corregida**: «Distinción entre estados no sustantivos», propia de MNE-06 e inclusiva de NA y SE (diccionario §4) |
| Afirmación amplia sobre la reproducción literal de tablas | **Errata corregida**: se reproducen literalmente **diez** tablas identificadas; las demás de §§4–5 son propias de MNE-06 (diccionario, «Precedencia») |
| PP-14 (regla V03-AGG) | Registrada: **pendiente de aprobación** antes del depósito; no es decisión del responsable |
| CP-12 (verificación del manifiesto por revisor distinto del transcriptor) | Registrada: **pendiente de verificación formal**; manifiesto en estado `draft` |
| Demás contenido de las siete observaciones | Aceptado como no bloqueante y trasladado según §7. El texto completo del informe 024-B.2.5 no está disponible en el repositorio y no se transcribe |

## 4. Decisiones del responsable

### 4.1 Decisiones de 024-B.2.2 (sin cambios)

| ID | Decisión | Estado | Efecto |
|---|---|---|---|
| PP-04 | Solo conteos agregados de aperturas por canal | **Ratificada** | CNT-01c activo; sin canal por respuesta |
| PP-05 | Sin indicador de pluriempleo | **Ratificada** | Ninguna variable añadida |
| PP-06 | V11 y V08 como indicadores descriptivos, sin conclusión jurídica sobre subordinación | **Ratificada** | Sin variables nuevas |
| PP-13 | V02 opcional para `remote`, sin domicilio, sujeta a PA-23 | **Ratificada** | Ficha V02; §6 del diccionario |
| NS en V07 | Estado NS admitido | **Autorizado** | Ficha V07 |
| Regiones | Boletín Censo 2022 y presentación GAD Provinciales 2025 como fuentes | **Autorizado**; aplicado con el Boletín | V01; especificación §9.3 |
| Unidades 90 | Separadas; opción «ubicación especial o no determinada»; discrepancia DPA/CGE sin resolver | **Autorizado** | V02 `special_or_undetermined`; especificación §9.2 |
| Búsqueda territorial | Nombres oficiales y cabeceras como alias; normalización solo para buscar | **Autorizado** | V16; especificación §2.6 |
| V03 | CIIU 4.1 V2 con agrupación THEMIS de 12 grupos | **Autorizado** | Diccionario §11.2 |
| D-28 | USD con SBU versionado; 482 como referencia sintética 2026 | Criterios **autorizados** | Completada por la decisión 1 de §4.2 |

### 4.2 Decisiones de 024-B.2.4 (transcripción literal de la solicitud, §5)

> Autorizo para el diseño documental R0:
>
> 1. D-28: utilizar múltiplos exactos del SBU como fundamento de las bandas de remuneración. El valor y año definitivos de R1 deberán verificarse y congelarse antes del piloto.
> 2. Excluir M02 de las futuras respuestas científicas. Registrar el cambio metodológico sin alterar los documentos cerrados de MNE-05.
> 3. Conservar únicamente los ítems V14_nn con justificación y trazabilidad científica, sujetos a revisión jurídica.
> 4. Mantener S0 como variante básica.
> 5. Mantener los 12 grupos de actividad económica con las correcciones indicadas.
> 6. Mantener provincia y cantón como campos opcionales.
> 7. Mantener k = 10 como condición necesaria, pero no suficiente, de divulgación.
> 8. Conservar los originales y derivados de los catálogos fuera del repositorio público hasta verificar sus condiciones de reutilización.
>
> Conserva las decisiones PP previamente ratificadas. No atribuyas al responsable aprobaciones adicionales.

**Fecha:** 16 de diciembre de 2026. **Procedencia:** solicitud de PROMPT 024-B.2.4 (entorno TRABAJO). Son decisiones metodológicas para el diseño R0; no autorizan actividades reales.

**No atribuidas al responsable:** la regla V03-AGG (**PP-14**) es una propuesta de esta sesión, pendiente de ratificación antes del depósito; la interpretación de §3.2 es de esta sesión y queda sujeta a la verificación focalizada. **Se mantienen:** PP-03 = A′ provisional; PP-10 pendiente (CP-17); PP-11 pendiente para MNE-07; PP-12 pendiente antes del depósito; IR-A1 y HR-A2 abiertos hasta MNE-07; S1 condicionada.

## 5. Cambio metodológico: exclusión de M02

| Elemento | Contenido |
|---|---|
| Cambio | M02 (semana ISO de la respuesta) deja de existir en el diccionario y en las futuras respuestas; cualquier marca temporal por respuesta se rechaza (RL-04 (g)) |
| Decisión | Responsable, 024-B.2.4, decisión 2 |
| Textos cerrados afectados | Protocolo §8.6 (M02 en la tabla de períodos) y §12.1 («no se conservan marcas temporales más precisas que M02»); preregistro §7 (grupo «Metadatos»: «M01 (versión), M02 (semana ISO)»; referencia corregida en 024-B.2.6); PA-24 de la ERS. **No se modifican** |
| Compatibilidad | La exclusión es más restrictiva: cumple a fortiori el límite de precisión temporal de PA-24 y del protocolo. Ninguna PI, AD, AE, SA ni tabla T usa M02; T-14 y el control de versiones se apoyan en M01a y en contadores agregados |
| Registro para el depósito | El preregistro definitivo deberá declarar que M02 no se recoge (condición del depósito; no reabre MNE-05) |

## 6. Traspasos de MNE-05 dirigidos a MNE-06

| Observación | Parte de MNE-06 | Evidencia en MNE-06 | Estado | Pendiente |
|---|---|---|---|---|
| OV-05-02 | Evidencia por variable y período de referencia | Diccionario §2.1 (columna «Período») y §5.2 | Atendida documentalmente en la parte de MNE-06 | Parte de MNE-07: empleo y organización de referencia; IR-A1 y HR-A2 abiertos |
| OV-05-04 | Lista versionada de geografías equivalentes | Especificación §2.5, §5, §9.4 | Atendida documentalmente | Depósito en R1 (CP-04) |
| OV-05-08 | Diccionario de contadores agregados | Diccionario §8 (CNT-01 a CNT-15) | Atendida documentalmente | Verificación independiente |
| OV-05-10 | Variables del selector solo si se habilita S1 | Diccionario §9 | Condicionada a S1 | D-38, D-41, C-02 |

Los criterios originales de MNE-05 se conservan; el cierre de MNE-05 no se reabre.

## 7. Pendientes trasladables

| Destino | Pendiente | Origen |
|---|---|---|
| **MNE-07** | Resolver IR-A1 y HR-A2 conjuntamente; PP-01 y PP-11 | OV-07-01 a OV-07-04, OV-07-16 |
| **MNE-07** | Lista de ítems V14_nn con trazabilidad científica y revisión jurídica; revisión experta de V04 | Decisión 3; OV-07-11 |
| **MNE-07** | Etiquetas visibles de V03 (sin términos jurídicos en `act_g11`), de V09 (límites en USD) y de `special_or_undetermined` | H-01; decisión 1; H-04 |
| **MNE-07** | Condiciones de presentación de V02, V16, V06b y V06c conforme a §4.1 del diccionario; redacción de F2 | H-03; protocolo §8.3 |
| **MNE-08** | Casos sintéticos ejecutables de equivalencias (OV-06-05), de estados SE/AB, de unidades especiales y de discrepancias de fuente; proyección de alias (TC-11) | OV-06-05; H-03; H-04; H-05 |
| **MNE-08 o verificación posterior** | Cotejo integral DPA 2026 ↔ `cge2026.xls` | OV-06-04 |
| **MNE-10** | PA-23: remotos, cantones pequeños, `act_g11` y represalias, criterio de divulgación de atributos y decisión de mantener o reducir V16 | OV-06-03; H-01 |
| **Antes del depósito** | PP-10, PP-12, PP-14 y ratificación definitiva de PP-03; declaración de la exclusión de M02 | Protocolo §19; §5 |
| **Antes del piloto** | Valor y año del SBU de R1, verificados y congelados | Decisión 1 |
| **Antes de incorporar catálogos al repositorio** | Condiciones de reutilización de las fuentes INEC | Decisión 8; DATA-GOVERNANCE §3 |

## 8. Condiciones para cerrar MNE-06

1. ~~Catálogo territorial oficial aportado y verificado por la sesión redactora~~: cumplido en 024-B.2.2; discrepancias documentadas en 024-B.2.4.
2. ~~Tabla provincia → región y lista de equivalencias estructurales~~: cumplido en 024-B.2.2.
3. ~~Clasificación oficial y grupos de V03~~: cumplido en 024-B.2.2; corregido en 024-B.2.4.
4. ~~Ratificación de PP-04, PP-05, PP-06 y PP-13; decisiones sobre D-28, M02 y V14_nn~~: cumplido en 024-B.2.2 y 024-B.2.4.
5. ~~Corrección de H-01 a H-11~~: realizada en 024-B.2.4 (§3), sujeta a 6.
6. ~~Verificación independiente focalizada del delta de 024-B.2.4~~: cumplida en 024-B.2.5 (favorable, siete observaciones no bloqueantes).
7. ~~Autorización expresa de cierre del responsable~~: concedida en 024-B.2.6 (§14).

**MNE-06 está cerrado documentalmente para R0/S0.** Quedan registrados como pendientes, sin bloquear el cierre: PP-14 (antes del depósito), CP-12 del manifiesto, las condiciones de reutilización (bloquean la incorporación de catálogos al repositorio), el cotejo integral con `cge2026.xls`, el valor del SBU de R1 y los traslados de §7.

## 9. Validación estructural de Markdown

Método de solo lectura: tablas, separadores, número de celdas por fila frente al encabezado (barras fuera de código), barras dentro de código, finales de línea y cotejo de las 10 tablas reproducidas del protocolo cerrado. Ejecutado de nuevo tras las erratas y la actualización de cierre de 024-B.2.6.

| Comprobación | Diccionario | Especificación | Registro |
|---|---|---|---|
| Tablas | 50 | 21 | 16 |
| Filas comprobadas | 581 | 217 | 146 |
| Problemas estructurales | 0 | 0 | 0 |
| Saltos de línea CR | 0 | 0 | 0 |
| Rutas personales absolutas | 0 | 0 | 0 |
| Tablas idénticas a una del protocolo cerrado | 10 de 10 | — | — |

## 10. Comprobaciones sintéticas y de fuentes

| Conjunto | Casos | Resultado |
|---|---|---|
| Diccionario, anexo A | 58 casos: DD-01 a DD-58 (12 nuevos y 5 corregidos o actualizados en 024-B.2.4), más 81 oráculos heredados de MNE-05 | Conformes (cotejos de escritorio) |
| Especificación §8.1 | 19 casos: TS-01 a TS-19 (5 nuevos y 2 corregidos en 024-B.2.4) | Conformes (cotejos de escritorio) |
| Catálogos locales (`verificaciones.csv`) | CHK-T01 a CHK-T14 y CHK-C01 a CHK-C04 | 18 de 18 conformes (024-B.2.2; sin regenerar) |
| Cotejo de fuentes de 024-B.2.4 | Hojas CODIGOS, CANTONES y PARROQUIAS de la DPA 2026; págs. 33, 37 y 49 del CGE 2026; ausencia de `140190` y `160167` en los derivados; ningún alias de unidades 90 | Hechos registrados en la especificación §9.2 |
| Integridad de originales y derivados | 10 fuentes y 10 archivos derivados | Sin cambios (especificación §9.1) |

## 11. Huellas SHA-256

Archivos con LF. La huella de este registro se informa externamente. Huellas de fuentes y derivados locales: especificación §9.1.

| Documento | SHA-256 | Bytes |
|---|---|---|
| `docs/MNEMOSYNE-DATA-DICTIONARY-v0.1.md` (cierre, 024-B.2.6) | `B479B496BC904D37486FD3FC085AE6C90BC7C643C21E369F41C5B45D3C7BC48C` | 80 086 |
| `docs/MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md` (cierre, 024-B.2.6) | `A70607C6DAE146F02B3B333CA3074850A93DC09917B567A86B620E858720D5F4` | 36 762 |

Huellas sustituidas: 024-B.2.2 (diccionario `6F887578…DCD77`; especificación `9B40B724…A42A7`; registro `55D7D6D8…48319`) y 024-B.2.4, verificadas en 024-B.2.5 (diccionario `D4B1A7C7…2E02E`; especificación `36B66C37…EAE98`; registro `A1CD2B71…8784A`). Entre 024-B.2.4 y el cierre solo cambian las tres erratas de §3.4 y los rótulos de estado.

**Documentos cerrados o protegidos, comprobados sin cambios en 024-B.2.4:**

| Documento | SHA-256 |
|---|---|
| `docs/MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md` | `F645A96D0C6D544215791BA41471044E329D7A639940096186D7D0DFCEE8E948` |
| `docs/MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md` | `3AB378FD6BCB1CC540C7A632E4D314FE73E45C0A548F24920910EF50D2EEAAA9` |
| `docs/MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md` | `CA1901CC0380F7629B7A51C1A2555C45D37D8EF071CAA5B2E3D49F170BEAD592` |
| `docs/THEMIS-ERS-v0.8.md` | `07CB5C8BD6C19A605A3FBEFAF4A25B0BBB046BB74515C5DFCCD33CCB6DFAEA9C` |
| `docs/ATHENA-ERS-v0.8-APPROVAL.md` | `CD02E35EA499E97F5C4873C8ED1C28C744A023CFE70E7DBA5E172E9CF15B5E7F` |
| `docs/MNEMOSYNE-R0-BINDING-OBSERVATIONS.md` | `5D9B95A331DF37A380B4FF29A6FA7B7DB49801811109DB8E790F6DEA6A239B0B` |
| `docs/MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md` | `CA9EE0DEE63678C878E1F6E1A6C0E42EE02812B631C0FF38E3AEE9AED2DF9969` |
| `docs/MNEMOSYNE-QUESTIONNAIRE-DRAFT-v0.1.md` | `58EE2F7E159CED001AA1B35C55A47C0993BA58729CE064286740367694E05161` |
| `docs/DATA-GOVERNANCE.md` | `1279628FD21489EAD68880DF8D881AC4AFEAAA711FEEBAF92C916963B48540A4` |
| `docs/TEST-PLAN.md` | `CEE51AA7119DCA69733950B825769C960250EA309788A8D7C94B576026D5D46B` |

## 12. Inventario local para continuar desde CASA

Estos archivos **no** están en el repositorio (decisión 8). Para continuar en otro entorno deben copiarse por un medio personal autorizado y comprobarse con las huellas de la especificación §9.1 antes de usarlos; no deben versionarse ni publicarse.

| Carpeta | Archivos | Total |
|---|---|---|
| `<FUENTES_LOCALES>/` | `cdpa2026.xlsx`; `cge2026.pdf`; `cge2026.xls`; `INEC-Boletin-Nacional-Censo2022.pdf`; `Presentacion_GAD_Provinciales.pdf`; `ciiu 4.1 v2.xlsx`; `ciiu 4.1 v2.pdf`; `ACUERDO-MINISTERIAL-MDT-2025-195.pdf`; `Decreto_Ejecutivo_No._538_20261023221211.pdf`; `202101_SIEH_Marco-Maestro-de-Muestreo.pdf` | 10 fuentes |
| `<FUENTES_LOCALES>/derivados-MNE-06/` | `dpa2026_provincias_regiones.csv`; `dpa2026_cantones.csv`; `dpa2026_cabeceras_alias.csv`; `dpa2026_unidades_especiales_90.csv`; `dpa2026_notas_fuente.csv`; `ciiu41v2_secciones_grupos_v03.csv`; `transform_build.ps1`; `transform_check.ps1`; `MANIFIESTO_hashes.csv`; `verificaciones.csv` | 10 derivados |

## 13. Límites de este incremento

Sin código del producto, bases de datos, Docker, migraciones, instalaciones, consultas automatizadas a portales, datos reales, contacto con participantes ni depósito del preregistro. Las fuentes las aportó el responsable; los catálogos derivados siguen locales, fuera del repositorio, y no se regeneraron. Sin selector ni catálogo empresarial; S1 no se desarrolla. MNE-05 no se reabre ni se modifica; MNE-07 no se inicia. Las comprobaciones de 024-B.2.4 son de la sesión de remediación; la verificación independiente es la de 024-B.2.5. En 024-B.2.6 se autoriza un único commit local y documental con los siete archivos de MNE-06, sin fuentes oficiales ni catálogos derivados, y **sin push**.

## 14. Autorización de cierre (024-B.2.6)

**Fecha:** 16 de diciembre de 2026. **Procedencia:** solicitud de PROMPT 024-B.2.6 (entorno TRABAJO). Texto conservado literalmente:

> Como responsable de THEMIS, acepto el dictamen favorable de PROMPT 024-B.2.5 y autorizo el cierre documental de MNE-06 exclusivamente para R0, variante S0.
>
> Acepto las siete observaciones como no bloqueantes y el traslado de las verificaciones pendientes a sus incrementos correspondientes.

El cierre no autoriza MNE-07, S1, implementación, formularios, recopilación de datos reales, publicación de catálogos ni la apertura de las Puertas B o B-R. PP-14 permanece pendiente de aprobación y CP-12, pendiente de verificación formal.
