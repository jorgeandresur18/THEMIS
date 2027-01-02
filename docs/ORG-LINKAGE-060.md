# 060: Vinculación organizacional científica controlada (PB-20 y PB-21)

- **Fecha:** 2027-01-02.
- **Alcance:** auditoría y diseño. Sin cambios de código, esquema, instrumento, consentimiento ni campaña. R1 sigue abierta con sus versiones congeladas.
- **Propuestas:** [ADR-0038](adr/0038-vinculacion-organizacional-fuera-de-linea.md), que es la arquitectura, y [ADR-0039](adr/0039-criterios-de-divulgacion-por-organizacion.md), que contiene los criterios PIL-13. Los dos están en estado *Propuesto*. Borrador de la hoja prospectiva: [CONSENT-P-v1.1-DRAFT](CONSENT-P-v1.1-DRAFT.md).
- **Naturaleza:** no es un dictamen jurídico ni ético externo, ni lo sustituye. Las referencias a la LOPDP son las que cita el [acta R1-ACTA-2026-01](R1-ACT-2026-01.md) §2; cualquier otra lectura jurídica está **pendiente de verificación**.

## 1. Fuentes auditadas

### 1.1 Lo que aceptaron las personas participantes (hoja P-v1.0, `THM-CONSENT-S1-v1.0`)

Texto literal (`apps/web/app/research-prototype/instrument.ts`, versión con referencia):

| # | Texto | Qué fija |
|---|---|---|
| C-1 | «Si confirma una organización de la lista, se envían su tipo, su actividad registrada y su RUC. THEMIS comprueba que el RUC pertenece a la lista y calcula de inmediato con él y con una clave secreta un código interno (HMAC). Es un cálculo de un solo sentido, no un cifrado que se pueda descifrar: con el código no se obtiene el RUC. THEMIS no guarda ni el RUC ni el nombre.» | Nada de RUC ni nombre guardados; el código por sí solo no revela el RUC |
| C-2 | «La misma organización tiene siempre el mismo código, de modo que se puedan estudiar juntas las respuestas sobre ella.» | Finalidad del código: **agrupar** |
| C-3 | «Con el código interno, las respuestas de varias personas sobre una misma organización pueden estudiarse juntas. Si participan muy pocas personas de una organización, sería más fácil reconocerlas: por eso no se publicarán resultados por organización sin controles de privacidad aprobados.» | Análisis por organización previsto; publicación condicionada |
| C-4 | «Solo el investigador responsable (Ing. Jorge Andrés Urgilés) puede ver las respuestas individuales.» | Acceso individual: solo el responsable |
| C-5 | «El código interno de la organización se guarda aparte de sus respuestas y ninguna cuenta de análisis puede leerlo. Saber a qué organización corresponde exige la clave secreta, que custodia solo el investigador responsable.» | Separación; las cuentas de análisis no leen el código; **el responsable, con la clave, puede saber a qué organización corresponde** |
| C-6 | «Los indicadores y las clasificaciones de organizaciones son un objetivo futuro del estudio: no se publicará ninguno sin una validación metodológica, ética, jurídica y de privacidad aprobada, ni con grupos tan pequeños que permitan reconocer a alguien.» | Indicadores por organización previstos a futuro, condicionados |
| C-7 | «El tipo y la actividad de la organización, junto con la provincia o el cantón, pueden hacer más reconocible una respuesta.» | Riesgo declarado |

El aviso LOPDP-1 no añade nada sobre la organización: «No se transfieren ni se comunican a terceros».

### 1.2 Normas del proyecto

| Fuente | Nivel (AGENTS.md §3) | Regla pertinente |
|---|---|---|
| ERS v0.8 RB-19 | 2 | «El dominio B no recoge, infiere ni agrega por empleador, RUC, establecimiento ni persona identificable; las salidas mínimas son agregados sobre el umbral aprobado.» |
| ERS v0.8 PA-30 (B), condicionada (024-A.7) | 2 | El corpus no contiene «identificador interno que permita reconstruir el vínculo con una organización» |
| ERS v0.8 RB-08 | 2 | Toda calificación pública exige moderación, rectificación y umbrales aprobados; ningún ranking de presuntos infractores |
| ADR-0031 D31-04 | 3, aceptado | Referencia `ORG-` estable con clave independiente, que no reciben la web, la base, los registros ni los respaldos |
| ADR-0031 D31-05 | 3, aceptado | Ningún rol lee `organisation_ref`; «no se añade ninguna función de vinculación, ningún rol ni ninguna publicación. Volver al RUC exige la clave y el catálogo» |
| ADR-0031 D31-06 | 3, aceptado | Ni publicaciones, ni rankings, ni listas, ni **análisis por organización** sin criterios de privacidad y divulgación aprobados |
| ADR-0031, consecuencias | 3 | «Con la clave y el catálogo público, cualquier referencia se puede volver a unir al RUC: **la clave es el control**» |
| ADR-0036 §2 | 3, propuesto | Los microdatos nunca sirven `organisation_ref` |
| R1-RESOLUTION-042 §1.5, R-14 | Decisión | `RESEARCH_FORM_ORG_KEY`: «Copia sin conexión, por el responsable; nunca en la web, en la base ni en los respaldos». No se rota entre campañas |
| R1-RESOLUTION-042 §1.2 | Decisión | Sigue abierta la «base de licitud del tratamiento del RUC en tránsito y de la referencia seudónima, y su uso futuro en indicadores» (V-02) |
| R1-DOSSIER-048 §5 | Propuesta | Nueve reglas de publicación por organización (k = 10, homogeneidad, sin cruces, incertidumbre, publicaciones sucesivas...) |
| PIL-13 (BACKLOG) | Pendiente | Criterios de privacidad y divulgación por organización «antes de cualquier análisis» |
| AGENTS.md §4.8 | Instrucción | Indicadores y rankings de organizaciones: autorización de fase, revisión de la ERS y ADR |
| Acta R1 §2, X-1 y X-2 | Acta | La consulta jurídica V-02 «queda como recomendación, no como condición». No se solicitó determinación ética |

## 2. Hallazgos

| Id | Hallazgo | Consecuencia |
|---|---|---|
| H-1 | **Conflicto normativo previo, no registrado.** ADR-0031 (aceptado en 042) guarda una referencia estable del RUC, reversible con la clave y el catálogo. RB-19 de la ERS v0.8 dice que el dominio B no «recoge» ni «agrega por empleador, RUC». La ERS está por encima de los ADR (AGENTS.md §3) y nunca se revisó para recoger ADR-0031. R1 recopila hoy bajo ADR-0031 y con una hoja que lo informa | Cualquier vinculación o agregación por organización exige antes una **revisión de la ERS (v0.9)** que concilie RB-19 y PA-30 con ADR-0031. Lo recopilado no queda invalidado: la hoja lo informó y el responsable ratificó ADR-0031 (R-02). Pero la norma superior no está alineada (§7, D-060-1) |
| H-2 | La clave está en el servidor: la usa el proceso `api` para calcular la referencia y vive en `.secrets-r1/`. R-14 se cumple en su letra: no está en la web, la base ni los respaldos. Aun así, quien administre el servidor puede leerla; hoy solo lo hace el responsable | La arquitectura no debe añadir ningún proceso con la clave. En el servidor, la clave y la posibilidad de leer la referencia nunca coinciden: la API escribe la referencia pero no la lee |
| H-3 | Los respaldos contienen `organisation_ref` (ADR-0031, consecuencias), pero no la clave | Un respaldo robado no revela organizaciones sin la clave |
| H-4 | La pregunta 2 de la consulta jurídica V-02 («Identificación indirecta por la organización... ¿Cómo debe custodiarse la clave ante una eventual solicitud de terceros?») sigue sin respuesta | Riesgo jurídico no cerrado, aunque el acta lo trate como recomendación |
| H-5 | El sistema ya puede demostrar sin la clave cuándo ninguna organización alcanza el umbral (059: máximo posible = vinculadas − distintas + 1). La función de r0011 ya cuenta organizaciones distintas sin servir ninguna referencia: es el precedente de `group_sizes`. Con los datos actuales no hay ningún análisis por organización posible ni útil | No hay urgencia. Se puede decidir con calma, antes de que alguna organización se acerque a 10 |

## 3. Dictamen: ¿puede el responsable conocer la organización de una respuesta individual?

Distingo cuatro facultades. La hoja trata de forma explícita a las «cuentas de análisis» y al «investigador responsable» como sujetos distintos (C-4 y C-5).

| Facultad | Cuenta de análisis | Investigador responsable, según P-v1.0 | Lo impide hoy |
|---|---|---|---|
| F-1. Leer el código `ORG-` | **Prohibida** (C-5) | No lo dice expresamente; el código es un medio para agrupar (C-2) | D31-05 |
| F-2. Agrupar respuestas por el código, sin saber qué organización es | Prohibida, porque exige leerlo | **Prevista** (C-2, C-3) | RB-19 («agrega por empleador»), D31-06 y PIL-13 |
| F-3. Saber qué organización es cada código, en el análisis por organización | Prohibida | **Prevista:** «saber a qué organización corresponde exige la clave secreta, que custodia solo el investigador responsable» (C-5), y los indicadores por organización (C-6) la presuponen | RB-19 («infiere»), D31-05, D31-06 y PIL-13 |
| F-4. Saber qué organización eligió **una respuesta concreta** | Prohibida | **Compatible, con reservas.** C-4 más C-5 permiten que el responsable la conozca. Pero C-1 («un solo sentido», «con el código no se obtiene el RUC») puede llevar a una persona razonable a creer que nadie podrá saberlo | Lo mismo, más la duda de expectativa razonable |

**Conclusión:**
1. **La hoja P-v1.0 no prohíbe al responsable conocer la organización** de un código (F-3) y la prevé para el análisis por organización. La facultad individual (F-4) es una lectura razonable, pero **no inequívoca**.
2. **Hoy no existe autorización suficiente para implementar ninguna de ellas.** Lo impiden normas vigentes que un agente no puede cambiar: RB-19 (ERS v0.8), ADR-0031 D31-05 y D31-06, y la falta de criterios PIL-13. Hace falta una decisión del responsable, una revisión de la ERS y la aceptación de ADR-0038 y ADR-0039.
3. **Nada de esto exige ni permite cambiar retroactivamente P-v1.0.** La decisión es cómo interpretarla para las respuestas ya recibidas. La hoja prospectiva P-v1.1 elimina la duda para quienes participen después.

## 4. Implicaciones

### 4.1 Jurídicas (pendiente de verificación externa)
- **Finalidad y minimización.** El acta cita el consentimiento (LOPDP, arts. 7 y 8) y la información (art. 12) como base. El fin informado es la investigación y el estudio conjunto por organización (C-2, C-3).
  - **F-3**, identificar organizaciones en el análisis por organización, encaja en ese fin.
  - **F-4**, la consulta individual, solo se justifica si es necesaria: por ejemplo, para verificar la calidad de un dato. El análisis por organización no necesita saber qué persona eligió qué organización.
- **Expectativa razonable.** C-1 insiste en que el código no revela el RUC. Usar F-4 sobre respuestas de R1 sin una hoja que lo diga expresamente es el punto de mayor riesgo jurídico y ético.
- **Solicitudes de terceros.** Con la clave, el responsable podría verse obligado a revelar la organización de una respuesta. Cuanto más fácil sea la consulta individual, mayor es ese riesgo (pregunta 2 de V-02). Un diseño en el que la resolución solo existe fuera de línea y no se conserva lo reduce, pero no lo elimina.
- **Datos de la organización.** El RUC y la razón social de una sociedad son públicos (catastro del SRI, CC BY). El dato protegido es el **vínculo** entre una persona participante y su organización, que puede hacerla reconocible ante quien conoce la organización (C-7).

### 4.2 Éticas
- El riesgo principal es la represalia: que la organización, o alguien de ella, reconozca a una persona. Por eso:
  - nunca se comunica a nadie la organización de una respuesta concreta;
  - nunca se publica nada por organización con pocas personas;
  - las respuestas unánimes se publican con intervalos (ADR-0039).
- La determinación ética no se solicitó (acta, X-2). Antes de la **primera publicación por organización** se recomienda una revisión ética independiente, que ya exigen C-6 y RB-08.

### 4.3 Privacidad
- Hoy, en el servidor, **la clave y la capacidad de leer la referencia nunca coinciden en un mismo proceso**. Es la garantía técnica de C-5 y debe conservarse.
- Cualquier tabla que guarde la correspondencia entre referencia y RUC, o entre referencia y nombre, incumpliría C-1 («THEMIS no guarda ni el RUC ni el nombre»). Por eso la resolución se hace fuera de THEMIS y no se conserva en el servidor.

## 5. Arquitectura propuesta (resumen de ADR-0038)

- **En el servidor**, la clave nunca se usa para resolver referencias. El panel web nunca la recibe, ni la referencia, ni el nombre.
- **Rol `research_linkage`**, migración aditiva `r0014_linkage`, sin privilegios sobre tablas. Solo ejecuta tres funciones:
  - `linkage.group_sizes()`: sin clave ni nombres, cuántas organizaciones tienen 1, de 2 a 4, de 5 a 9 y 10 o más respuestas;
  - `linkage.org_aggregates(cuenta)`, para `org-analysis`: **solo agregados por organización**. Por cada referencia con al menos k_int respuestas (ADR-0039), sirve `n` y los recuentos marginales de cada variable cerrada; por debajo, nada. **Nunca filas individuales ni seudónimos**, para que no puedan cruzarse con la exportación de microdatos y reconstruir la facultad individual F-4;
  - `linkage.one(cuenta, seudónimo, motivo)`, para `quality-check`: la referencia de **una** respuesta, solo si su hoja informa de F-4 (P-v1.1). Con P-v1.0 no devuelve nada, salvo la decisión D-060-3 C.
- **Exportación por SSH** (`up.sh linkage-export <propósito>`):
  - cifrada con gpg y una frase que no se guarda;
  - sellada con su SHA-256 y registrada en `linkage.access_log`, que solo admite inserciones;
  - queda obsoleta cuando después se aplica un retiro, como en ADR-0036.
- **Resolución fuera de línea**, en la computadora del responsable:
  - un guion con solo la biblioteca estándar lee la exportación, pide la clave (nunca de un archivo) y recalcula el HMAC de cada RUC del catálogo público H11 fijado por la campaña;
  - produce localmente un informe cifrado con la razón social, el RUC, el tipo, la actividad, la provincia y el enlace a la ficha pública de `/directorio`;
  - nada vuelve al servidor.
- **Propósitos cerrados:**
  - `org-analysis` (F-2 y F-3): agregados por organización con al menos k_int respuestas, sin filas;
  - `quality-check` (F-4): una respuesta concreta, con motivo registrado. Solo se habilita para respuestas con una hoja que lo informe expresamente (P-v1.1), salvo decisión D-060-3.
- **Panel:** muestra las exportaciones de vinculación (sello, propósito, obsoleta o vigente) y los tamaños de grupo de `group_sizes()`, con supresión. Nunca nombres.
- **Por qué no en el panel:** mostrar el nombre en el panel obliga a dar la clave al panel o a guardar la correspondencia. Lo primero amplía la exposición de la clave; lo segundo incumple C-1.

## 6. Procedimiento autorizado (cuando se acepten ADR-0038 y ADR-0039)

1. **Registro previo** (fuera del repositorio, en el cuaderno del estudio): fecha, propósito (`org-analysis` o `quality-check`), motivo y, en `quality-check`, el seudónimo.
2. `up.sh linkage-export <propósito> [seudónimo]` por SSH. Queda en `linkage.access_log` y en el registro del servidor, sin contenido.
3. Copiar el archivo cifrado a la computadora del responsable. Borrarlo del servidor (`up.sh linkage-purge`).
4. Resolver fuera de línea con la clave de su gestor de contraseñas. El informe resultante se cifra y no se sincroniza con servicios en la nube.
5. **Análisis por organización:** solo con los criterios internos de ADR-0039. Cualquier salida que vaya a salir del cuaderno del responsable sigue los criterios de publicación y exige su validación previa.
6. **Destrucción:**
   - al terminar el análisis;
   - en cuanto `up.sh linkage-status` marque la exportación como obsoleta por un retiro;
   - y siempre antes del plazo de conservación que fije V-02.
7. **Nunca:** comunicar a nadie, ni a la organización, la organización de una respuesta concreta; usar la vinculación para contactar personas u organizaciones; combinar la organización con el cantón o la ocupación en una salida.

## 7. Cambios que requieren su aprobación

| Id | Decisión | Opciones | Recomendación |
|---|---|---|---|
| **D-060-1** | Revisión de la ERS (v0.9) para conciliar RB-19 y PA-30 (B) con ADR-0031 y permitir, en el dominio B y solo para el responsable, agrupar por la referencia e identificar organizaciones en el análisis, con los criterios de ADR-0039 | a) Autorizar la revisión; b) no autorizarla, y todo sigue cerrado | **a)** Texto propuesto en el §8 |
| **D-060-2** | Aceptar ADR-0038 (arquitectura fuera de línea) y autorizar su implementación: `r0014_linkage` ensayada en perfiles desechables, `up.sh linkage-export`, el guion fuera de línea y la vista de exportaciones del panel | Aceptar, modificar o rechazar | Aceptar, después de D-060-1 |
| **D-060-3** | Alcance sobre las respuestas ya recibidas con P-v1.0 | A) Nada (se conserva el cierre actual); **B) solo F-2 y F-3** (análisis por organización, sin consulta individual); C) también F-4 | **B).** C-2, C-3, C-5 y C-6 cubren el análisis por organización. La consulta individual sobre R1 depende de una lectura no inequívoca de C-1 y no es necesaria para el análisis |
| **D-060-4** | Aceptar ADR-0039 (criterios PIL-13) como criterios provisionales, pendientes de la revisión metodológica V-05 antes de la primera publicación | Aceptar, modificar o rechazar | Aceptar |
| **D-060-5** | Hoja prospectiva P-v1.1 (borrador) que informe expresamente de F-4 | a) Para la próxima campaña; b) cambiar de versión durante R1 | **a).** Cambiar la hoja durante R1 exige congelar versiones nuevas, anclajes y un acta, y mezcla dos hojas en una misma campaña |
| **D-060-6** | Enviar la pregunta 2 de V-02, ampliada con F-3 y F-4, antes de la primera exportación de vinculación | Enviar o no | Enviar |
| **D-060-7** | Indicadores laborales por organización (AGENTS.md §4.8) | Autorización de fase después de D-060-1, con una revisión de RB-08 | Aplazar hasta tener datos suficientes y la revisión V-05 |

## 8. Texto propuesto para la ERS v0.9 (D-060-1; un agente no edita la ERS)

- **RB-19 (propuesta):** «El dominio B no recoge el RUC ni el nombre de ninguna organización ni persona identificable. Puede guardar una referencia seudónima de la organización elegida (ADR-0031), que solo el investigador responsable puede resolver fuera de línea con la clave que custodia, para el análisis por organización (ADR-0038), y nunca para una respuesta concreta sin una hoja que lo informe. Las salidas por organización cumplen los criterios aprobados de divulgación (ADR-0039). No se elaboran rankings ni perfiles sin cumplir RB-08.»
- **PA-30 (B), precisión:** sustituir «ni identificador interno que permita reconstruir el vínculo con una organización» por «ni el RUC ni el nombre; la referencia seudónima de ADR-0031 solo se resuelve fuera de línea (ADR-0038)».
- **RB-08:** sin cambios, y sigue siendo condición de cualquier clasificación pública.

## 9. Lo hecho en 060

- Este documento, ADR-0038 y ADR-0039 (propuestos) y el borrador de P-v1.1.
- BACKLOG (PB-20 y PB-21 pasan a D-060-1 a D-060-7), índice de ADR y matriz de trazabilidad.
- **Sin código, migraciones ni despliegue.** El panel sigue como en 059, con todo lo bloqueado. No se leyó ninguna referencia ni se usó la clave.
