# ADR-0031: Referencia empresarial interna estable y catálogo territorial DPA 2026 en S1 v0.2

- **Estado:** Aceptado (042, 26-12-2026; ratificación R-02, con las cuestiones abiertas de [R1-RESOLUTION-042 §1.2](../R1-RESOLUTION-042.md), que no quedan aprobadas). El responsable aceptó el diseño y autorizó su implementación en la solicitud 029: clave criptográfica independiente, referencias estables, RUC validado por su pertenencia al catálogo autorizado del SRI.
- **Fecha:** 2026-12-25.
- **Sustituye parcialmente:**
  - **ADR-0028 D28-07:** «la organización elegida no sale del navegador». Solo para S1 v0.2 con una instantánea H11 y la ruta «seleccionada»;
  - el diseño HER-07 §6 y OV-06-14 («nunca un identificador»), en el mismo alcance.
- **Se mantienen:** ADR-0021, ADR-0027, ADR-0029 y ADR-0030. S1 v0.1 sigue sin cambios.

## Contexto

THEMIS se propone estudiar patrones de irregularidades laborales por organización. S1 v0.1 solo registra el tipo (V18) y la actividad registrada (V20) de la organización elegida, así que no permite agrupar las respuestas sobre una misma organización.

Además, el piloto usaba provincias y cantones sintéticos.

## Decisión

| Id | Decisión |
|---|---|
| D31-01 | **Versión nueva `SYN-INSTR-S1-v0.2`**, con los mismos ítems y diccionario que S1 v0.1 y el catálogo **`SYN-CAT-DPA2026`**. Huella `c3fc5cfc…bf73`, anclada (PA-16) |
| D31-02 | **Catálogo DPA 2026 externo.** Las condiciones de reutilización del INEC no están declaradas para la DPA (especificación territorial §1). Sus políticas cartográficas permiten la comunicación pública gratuita citando la fuente, pero prohíben distribuir sin autorización. Por eso, y por la decisión 8 de 024-B.2.4, el catálogo **no entra en el repositorio**. Se genera, solo con la biblioteca estándar, con `scripts/research/build_dpa_catalog.py` a partir de `cdpa2026.xlsx`, cuya huella es la de MNE-06. Queda un JSON en la carpeta de custodia, con el SHA-256 `64f4b6af…8a9c` anclado en el código y en el artefacto de inventario. Contiene solo provincias y cantones: 24, más 222, más las 3 unidades 90, que son especiales, nunca se pueden elegir y no tienen región. Las regiones siguen §9.3 (7, 10, 6 y 1). La API y la página `/research` lo leen de la misma carpeta y por la misma vía que la instantánea H11, y lo comprueban por su huella. Si falta, S1 v0.2 no arranca |
| D31-03 | **El RUC viaja, no se guarda.** Solo con la ruta «seleccionada» (`P18 = derived`), el navegador envía `organisation`, el RUC de la entrada confirmada, fuera de `answers`. La API lo acepta solo si pertenece a la instantánea H11 fijada por la campaña y su tercer dígito es 6 o 9: nunca el de una persona natural. La pertenencia se comprueba con los identificadores de esa instantánea, leídos por bloques del archivo de custodia, cuyo SHA-256 debe coincidir con el de la campaña. Con otra ruta, o sin él cuando es obligatorio, el envío es `invalid` (CNT-09) |
| D31-04 | **Referencia estable con clave independiente.** `ORG-` más 128 bits de HMAC-SHA-256(`RESEARCH_FORM_ORG_KEY`, etiqueta + RUC). Es la misma para una organización en cualquier campaña, versión o instantánea mientras la clave no cambie. La clave es distinta de la de los códigos de retiro. No la reciben la web, la base, los registros ni los respaldos |
| D31-05 | **Vinculación protegida.** La migración `r0009_organisation_ref` añade `corpus.responses.organisation_ref`:<br>- con la forma `^ORG-[0-9a-f]{32}$`;<br>- solo con `P18 = derived` (CHECK);<br>- fuera de las respuestas.<br>Ningún rol tiene permisos concedidos sobre la tabla, salvo su propietario: no la leen la aplicación, el análisis, el operador, el aprobador ni el importador. Solo llegan a ella los roles que ya leen todo el corpus: el superusuario de arranque, el migrador (miembro del propietario) y esearch_backup (pg_read_all_data, para los respaldos). Las instantáneas científicas copian solo las respuestas. El retiro o la purga la borran con la fila. No se añade ninguna función de vinculación, ningún rol ni ninguna publicación. Volver al RUC exige la clave y el catálogo |
| D31-06 | **Sin uso identificable.** No se habilitan publicaciones por organización, rankings, listas ni análisis por organización mientras no existan criterios de privacidad y divulgación aprobados. S1 sigue sin analizarse ni publicarse |
| D31-07 | **Hoja de información P-v0.3** (huella `1648881e…a2ac`). Con la referencia, la hoja explica:<br>- que se envían el tipo, la actividad y el RUC;<br>- que el RUC se convierte en una referencia interna cifrada y no se guarda, igual que el nombre;<br>- para qué sirve la referencia y quién custodia la clave (marcador D-26);<br>- el riesgo de reconocimiento si participan pocas personas de una organización;<br>- que no habrá resultados ni rankings por organización sin controles aprobados.<br>Las demás rutas no guardan referencia |
| D31-08 | **Caducidad.** Vale para el piloto sintético R0/S0. Con participantes reales se exigen las condiciones de `docs/PILOT-029-S1.md` §5 |

## Consecuencias

- La API lee el catálogo H11 en memoria (unos 576 000 identificadores). Sus redes (`backend`, `research-backend`) son internas, así que no tiene salida, igual que la web (D29-03 f).
- Con la clave y el catálogo público, cualquier referencia se puede volver a unir al RUC: **la clave es el control**. Su custodia, rotación y destrucción quedan para D-24, D-26 y MNE-12.
- Los respaldos (`research_backup`, `pg_read_all_data`) contienen la referencia, igual que las respuestas.
- Dos identificadores del catálogo tienen tercer dígito 0 y se rechazan aunque estén en la lista; esas personas pueden usar las otras rutas.
- **Alternativas descartadas:**
  - un hash sin clave del RUC, que se invierte con el catálogo público;
  - una tabla de enlace referencia-RUC, que guardaría el RUC;
  - copiar el catálogo DPA en el repositorio, porque la reutilización no está confirmada.
