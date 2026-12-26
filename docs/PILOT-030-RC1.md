# THEMIS RC1: candidata a versión del piloto S1 sintético (030)

**Rama:** `work/her-11-sri`, sin integrar en `main`. **Ámbito:** solo R0/S0, con respuestas sintéticas. No despliega, no publica y no admite participantes reales. **Decisión:** [ADR-0032](adr/0032-instrumento-s1-v03-rc1.md), propuesto e implementado por autorización de 030. **Congelamiento:** tras RC1 no se añaden funciones nuevas; solo correcciones y lo que exijan las condiciones del §6.

## 1. Qué contiene RC1

| Área | Cambio |
|---|---|
| Instrumento | `SYN-INSTR-S1-v0.3`: S1 v0.2 más la ocupación (V21), la procedencia de V06a (V06a_P) y tres beneficios (V14_02 a V14_04). Huella `1e9f0c8c…3c29`, anclada con su diccionario `SYN-DICT-S1-v0.3` (`009233dc…061c`). S1 v0.1 y v0.2 no cambian |
| IESS | Q10 y Q11a simplificadas y sin encabezados de período confusos. Con Q10 = Sí, Q11a no se pregunta y V06a se guarda como «Sí» derivada (RL-04 (j)). Una afiliación por otro trabajo no cuenta |
| Beneficios | Una pantalla «Beneficios laborales» con vacaciones, décimo tercero, décimo cuarto y utilidades, cada uno por separado. Opciones: recibido, no recibido, todavía no correspondía, no aplica, no sé, prefiero no responder o en blanco. Sin saltos por la afiliación y sin deducir un beneficio de otro |
| Ocupación | Q4b opcional con la CIUO 08 del INEC (9 521 títulos). Solo se guarda el subgrupo de dos dígitos; el título y la búsqueda no se envían |
| Actividad | Q4 sigue en la CIIU 4.1 V2. Hay 36 términos de búsqueda nuevos, cada uno comprobado como exclusivo de su grupo (`ciiu_check.py`), y se retiraron dos que nombraban oficios |
| Mapa | Mapa de píxeles de 24 provincias, con Galápagos en un recuadro y 23 mapas cantonales, más el botón «Cambiar de provincia». La búsqueda por nombre se mantiene y es la vía accesible. La provincia 14 usa solo la lista |
| Directorio | Las 576 201 organizaciones del SRI, sin cambios de alcance. Cada resultado muestra el nombre y, en una segunda línea, el nombre comercial, la provincia y el estado. La confirmación enumera lo que se envía |
| Diseño | Identidad oscura con un único azul. Enunciados más legibles, opciones más aireadas, ayuda plegada y avisos esenciales visibles |
| Texto visible | P-v0.4, huella `ccb9eace…68ac` |
| Despliegue | `deploy/pilot-s1/`, deshabilitado por omisión (`THEMIS_PILOT_ENABLE=yes`). Incluye S1 v0.3, la comprobación de las huellas de custodia y las órdenes `check`, `backup`, `restore-check` y `update`. [Procedimiento único](../deploy/pilot-s1/README.md) |

**Sin cambios:** esquema (r0009), contrato OpenAPI, dependencias, ADR aceptados y datos de `main`.

## 2. Archivos de custodia (fuera del repositorio)

| Archivo | SHA-256 | Origen |
|---|---|---|
| `H11-UED-SEL-1.0.0.json` | `a28c224d…e4ee` | Directorio nacional del SRI (025-H) |
| `SYN-CAT-DPA2026.json` | `64f4b6af…8a9c` | `cdpa2026.xlsx` del INEC (029) |
| `SYN-CAT-CIUO08.json` | `240b3709…eb1` | `ciuo.xlsx` del INEC (`fbfa1deb…b00`), con `build_ciuo_catalog.py` |
| `SYN-MAP-DPA2026.json` | `c8aa50b6…53c0` | Polígonos DPA 2020 del INEC, con `build_pixel_map.py`. La descarga se hizo una sola vez, con autorización; su procedencia está en `cartografia/PROCEDENCIA.json` |

Ninguno se versiona ni se sube a GitHub, Drive ni OneDrive: las licencias del INEC no están declaradas para la DPA, la CIUO ni la cartografía.

## 3. Verificación integrada (25-12-2026, local)

Solo se ejecutaron las pruebas afectadas; no hubo auditorías completas nuevas.

| Comprobación | Resultado |
|---|---|
| API: 11 módulos de investigación, incluido `test_research_rc1.py` | 100 aprobadas; Ruff y mypy estricto sin errores |
| Web: `tsc`, ESLint y 112 pruebas Node, incluida `research-rc1.test.mjs` | Tipos y lint sin errores. 111 pruebas aprobadas en la copia del contenedor; la de medición H11 falla solo por los enlaces simbólicos de esa copia y pasa ejecutada sobre el repositorio (9/9) |
| Oráculo del backend sobre 400 recorridos aleatorios de S1 v0.3 generados por la web | 400 comprobados, 0 rechazados |
| `check_form.ps1 -Variant H11` (PostgreSQL 17, r0009, S1 v0.3, directorio nacional) | 0 fallos. Incluye V06a derivada y declarada, la ocupación, los beneficios, el territorio DPA, la referencia, la ruta de custodia (solo los bytes anclados; 404 para otros archivos), el corte de la base y el reintento con la misma K02 |
| Recorrido en Edge, escritorio y móvil (390 × 844, táctil) | Flujo completo: mapa → cantón → ocupación → Q10 = Sí (Q11a omitida, con su nota) → beneficios → organización → revisión → envío → código → retiro recibido. Un solo mapa por pantalla, 0 peticiones externas, 0 almacenamiento y 0 cookies; ni el título ni la búsqueda van en la carga útil. Único error de consola: `favicon.ico` 404, que ya existía |
| Consultas de privacidad (base de prueba) | 23 filas de v0.3; 0 secuencias de 13 dígitos en las respuestas; 0 textos libres en V21; 0 procedencias derivadas incoherentes; 0 palabras de ocupación; 11 referencias, todas bien formadas |
| Registros de `api`, `web` y el reenviador | 0 RUC, 0 títulos de ocupación, 0 códigos de retiro y 0 claves K02 |
| Despliegue: `sh -n` y recorrido en seco de `up.sh` con un `docker` simulado | Deshabilitado sin `THEMIS_PILOT_ENABLE`; se detiene sin el acta de publicación, con la custodia dentro del repositorio o con una huella distinta; `update` exige un `up` previo; secretos con permisos 600; `update` no vuelve a abrir la campaña; si falta el mapa, solo avisa |
| `docker compose config` del perfil de Internet | Válido. Solo Caddy publica 80 y 443; PostgreSQL no tiene puertos; las redes `backend` y `research-backend` son internas |
| Respaldo y restauración (órdenes de `up.sh backup` y `restore-check`, sobre la base de prueba) | `pg_dump` con `research_backup`; `pg_restore` en un PostgreSQL 17 desechable sin red, sin errores: 12 tablas y 15 respuestas, igual que en vivo |

**No verificado aquí (debe hacerse en el servidor):** HTTPS real y emisión del certificado; resolución del dominio; `up.sh check` contra el dominio; recorrido en un teléfono físico de gama baja; prueba con lector de pantalla; recuperación completa desde un respaldo en el servidor (§5 del procedimiento); fijación del digest de `caddy:2-alpine`.

## 4. Revisión local

`http://127.0.0.1:13250/research` (pila desechable `check_form.ps1 -Variant H11 -Tag test030`). Se retira con `scripts/research/check_form.ps1 -Phase Down`.

## 5. Limitaciones conocidas

- La búsqueda CIUO puede mostrar títulos homónimos, como «doctor» en sentido jurídico. Los sinónimos están pendientes de revisión metodológica.
- El mapa usa la geometría de 2020: no determina jurisdicciones y la provincia 14 no tiene mapa cantonal.
- El mapa no tiene manejo por teclado propio; la vía de teclado y de lector de pantalla es la búsqueda por nombre.
- S1 v0.3 no se analiza ni se publica. No hay intensidades, comparaciones ni rankings.

## 6. Condiciones pendientes de autorización (lista consolidada)

Reúne las de [028 §5](PILOT-028-S1.md) y [029 §5](PILOT-029-S1.md), más las de RC1. Ninguna la puede resolver un agente.

**A. Decisiones del responsable**
1. Aceptación formal de ADR-0030, ADR-0031 y ADR-0032.
2. Acta de publicación del catálogo H11 (`THEMIS_H11_PUBLICATION_ACT`) y atribución definitiva (L-1).
3. B-1: alojamiento y dominio. Evaluar el alojamiento de GitHub Education sin contratar nada.
4. Decisiones de 027: B-3, B-4, B-5 y B-6 (congelar el texto P-v0.4 o su sucesor). B-7 queda aplicada en RC1 y pendiente de ratificación.
5. Autorización de R1 (CP-09) y preregistro (CP-04).

**B. Revisiones externas**
6. Ética (D-25), con la hoja P-v0.4.
7. Jurídica (D-26, D-24, CP-18): responsable del tratamiento, base de licitud, plazos, transferencia internacional, identificador de organización vinculado a relatos de irregularidades, y publicación del catálogo.
8. Licencias del INEC para la DPA, la CIUO y la cartografía, o mantener los archivos externos con atribución.
9. Fase cognitiva CP-10, con la ocupación, las preguntas del IESS, los beneficios y la referencia; prueba con lector de pantalla (R-H6-4) y en un teléfono físico de gama baja (PIL-06).

**C. Instrumento y privacidad**
10. Congelamiento: versiones sin `SYN` del instrumento, el consentimiento, el diccionario y la campaña.
11. Perfil de datos reales (Puerta B): base y modo distintos de `themis_research_test` y `synthetic_test`, con su ADR.
12. PA-16-F, PA-23 y PP-14 sobre la versión congelada.
13. PIL-13: criterios de divulgación por organización, que también condicionan cualquier detalle de ocupación mayor que dos dígitos.
14. PIL-14: custodia, rotación y destrucción de `RESEARCH_FORM_ORG_KEY`.
15. Revisión metodológica de los sinónimos CIUO y de los términos CIIU.

**D. Técnico, tras las decisiones**
16. Pendientes de 028 §5 D (selector F29-M01, M04 y M05) y PIL-15 (r0008 → r0009 en un clúster existente).
17. En el servidor: las comprobaciones del §3 «No verificado aquí», el cifrado de los respaldos fuera del servidor y su plazo (MNE-12), y la custodia de `RESEARCH_FORM_CODE_SECRET`.

## 7. Refinamiento de redacción y experiencia de uso (031)

Solo cambian la presentación y el texto visible, que pasa a la versión **P-v0.5** (huella `a42af4df…191a`). No cambian el instrumento ni su huella (S1 v0.3), el esquema, el contrato ni las dependencias. Decisiones: D32-12 y D32-13 de [ADR-0032](adr/0032-instrumento-s1-v03-rc1.md). **Tras 031 se congelan el diseño y las funciones**, salvo los defectos que impidan usar el formulario o comprometan la calidad de la investigación.

| Problema encontrado | Corrección |
|---|---|
| Las preguntas daban por terminado el trabajo («¿A qué se dedicaba…?», «¿Le entregaba facturas…?»), aunque la persona puede seguir en él | La guía pregunta «¿Sigue en ese trabajo?». La respuesta es local y no se envía. Según ella, las preguntas, las opciones y el ítem de organización se formulan en presente o en pasado; sin respuesta, en forma neutral («¿A qué se dedica o se dedicaba…?», «¿Ha entregado facturas…?») |
| Q10 en pasado era confusa («¿Está afiliado…?» más una nota para quien ya terminó) | En presente, sin nota. En pasado, «Cuando terminó ese trabajo, ¿estaba afiliado al IESS por él?». En neutral, la redacción y la nota de 030. Mismo código y mismo significado (V05) |
| La nota de V06a derivada estaba siempre en presente | Tiene una versión por cada tiempo verbal |
| La pantalla de beneficios tenía cuatro recuadros con bordes, títulos y opciones a la vez | Un beneficio por pantalla, con el indicador «Beneficio n de 4», opciones verticales, «Volver» y «Dejar en blanco», y las respuestas conservadas al retroceder. La nota de independencia aparece solo en el primero |
| La definición de vacaciones pagadas alargaba el enunciado | El enunciado es breve y la definición (HARM-02) queda visible en la nota, con el mismo significado: «Sí» aunque todavía no las haya tomado |
| La aclaración «responder "No" no significa una irregularidad» estaba plegada en «Más ayuda» | Se ve bajo la pregunta de utilidades; la definición queda en «Más ayuda» |
| El aviso «En los últimos 12 meses…» repetía lo que ya dice cada pregunta | Se retira; el período sigue en cada enunciado |
| Q7 usaba la expresión técnica «esa parte» | «En parte: me fija algunos horarios y los demás los decido yo» |
| Las ayudas de Q4, Q4b y Q12 suponían el pasado («si trabajó como contador», «lo que ganaba») | Tienen una redacción válida en los dos casos |
| El buscador enfocado mostraba dos anillos de foco | Muestra uno solo; en modo de alto contraste se conserva el contorno |

**Verificación de 031:**

| Comprobación | Resultado |
|---|---|
| `tsc` y ESLint | Sin errores |
| `research-prototype.test.mjs` y `research-rc1.test.mjs`, con pruebas nuevas de la redacción por tiempo verbal y de los beneficios secuenciales | Todas aprobadas. En la batería web completa solo falla la prueba de medición H11, por los enlaces simbólicos de la copia del contenedor, igual que en 030; 031 no la toca |
| Oráculo del backend sobre 400 recorridos de S1 v0.3 generados por la web | 400 comprobados, 0 rechazados |
| Recorrido en Edge en escritorio (presente) y en móvil emulado (390 × 844, pasado) | Completos hasta el código y el retiro recibido. Enunciados correctos en cada tiempo verbal, también en la revisión. Los cuatro beneficios aparecen de uno en uno (17 a 20 de 21) y se conservan al retroceder. La carga útil no lleva el tiempo verbal, el título ni la búsqueda. 0 peticiones externas, 0 almacenamiento y 0 cookies. Único error de consola: `favicon.ico` 404 |

No se repitieron las pruebas de la API, PostgreSQL, E2, HERMES ni el análisis, porque sus componentes no cambiaron.

**Pendientes metodológicos que requieren una decisión del responsable** (para CP-10):
1. Ratificar la pregunta local «¿Sigue en ese trabajo?», o sustituirla por una variable registrada en una versión futura.
2. Q13 (pagos a tiempo) sigue siendo la pregunta más difícil. Su definición (HARM-01) no se tocó.
3. Las vacaciones (lo que incluye el trabajo) y los demás beneficios (lo recibido en los últimos 12 meses) tienen períodos distintos a propósito (HARM-02). Conviene comprobar en CP-10 que se entienden en la misma secuencia.

## 8. Interfaz pública del piloto (032)

Sin cambios en el cuestionario, el instrumento, el texto visible (P-v0.5), la API, el esquema ni las dependencias.

- **Portada nueva** (`/`): logotipo, presentación breve, «Participar en el estudio», «Retirar mis respuestas», el estudio, la privacidad, las fuentes de datos y el estado real («piloto en pruebas: solo respuestas sintéticas; el estudio todavía no recoge respuestas reales»). No lleva eslogan: el responsable mantuvo la decisión 023-B.
- **Perfil público** `THEMIS_PUBLIC_PROFILE=pilot`, activado solo en `deploy/pilot-s1/compose.caddy.yaml`. La web responde 404 a `/access`, `/directory`, `/workspace`, `/research-prototype` y la API salvo `/api/v1/research/`, y la portada no los enlaza. Fuera del piloto, los módulos internos siguen disponibles y la portada los agrupa en «Módulos internos». Caddy pasa a servir `/` (antes redirigía a `/research`).
- **Referencias corregidas:** el cuestionario ya no se presenta como S0 (antes, «Retiro S0» y «formulario S0»). El Catastro RUC del SRI figura como listado real y público, distinto de las respuestas sintéticas de prueba. El aviso dice «piloto en pruebas» o «entorno local de pruebas» según el perfil, sin afirmar que R1 esté activo.
- **Alojamiento con USD 0:** adaptaciones para una máquina virtual con créditos educativos, Railway o Vercel en `deploy/pilot-s1/README.md` §7. No se contrató nada.

**Verificación de 032:** `tsc` y ESLint sin errores, y pruebas Node con la nueva `public-profile.test.mjs`: solo falla la de medición H11, por los enlaces simbólicos de la copia, igual que antes. Peticiones HTTP a una web en perfil público: `/`, `/research` y `/research/retiro` dan 200; `/access`, `/directory`, `/workspace`, `/workspace/cases`, `/research-prototype`, `/api/v1/health` y `/api/v1/auth/session` dan 404. Recorrido en Edge de la portada (escritorio y móvil emulado, perfiles local y público): enlaces, foco del teclado, sin desbordamiento horizontal y navegación hasta el cuestionario y el retiro. La web pública aislada no tenía API, así que su cuestionario mostró «No disponible», como se esperaba; el cuestionario completo se comprobó en la pila local. 0 peticiones externas; el único error de consola es `favicon.ico` 404.
