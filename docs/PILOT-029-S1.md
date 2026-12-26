# THEMIS — Piloto S1: referencia empresarial interna y catálogo territorial DPA 2026 (029)

**Estado:** rama `work/her-11-sri`, sin integrar en `main`, **solo para R0/S0**. Las respuestas siguen siendo **sintéticas**: perfil desechable, `RESEARCH_FORM_MODE=synthetic_test` y códigos `SYN`. No hay recopilación real, ni publicación del catálogo H11, ni análisis, publicaciones o rankings por organización.

**Decisión:** [ADR-0031](adr/0031-referencia-empresarial-y-catalogo-dpa.md), propuesto. El responsable aceptó el diseño en 029. Sigue a [028](PILOT-028-S1.md).

## 1. Qué cambió (un solo incremento)

| # | Cambio | Detalle |
|---|---|---|
| 1 | Versión `SYN-INSTR-S1-v0.2` | Mismos ítems y diccionario que S1 v0.1 y catálogo `SYN-CAT-DPA2026`. Huella `c3fc5cfc…bf73`, anclada en `docs/HERMES-RESEARCH-ANCHORS.json`. S1 v0.1 y S0 v0.2 siguen sin cambios |
| 2 | Catálogo territorial oficial | `scripts/research/build_dpa_catalog.py` genera, solo con la biblioteca estándar, un JSON desde `cdpa2026.xlsx`, cuya huella es la de MNE-06:<br>- solo provincias y cantones: 24, más 222, más 3 unidades 90 especiales y no elegibles;<br>- códigos como texto, padre derivado del código, regiones según §9.3 (7, 10, 6 y 1).<br>**Fuera del repositorio:** el INEC no confirma la reutilización de la DPA (§3). El archivo queda en la carpeta de custodia (`SYN-CAT-DPA2026.json`, SHA-256 `64f4b6af…8a9c`) y se carga por la misma vía que la instantánea H11. Cada pregunta conserva su definición: Q2/V02 es la provincia del lugar de trabajo, con «varias provincias» y «ubicación especial o no determinada»; Q3/V16 es el cantón de esa provincia |
| 3 | Referencia empresarial | Solo en la ruta «seleccionada» y con una instantánea H11, la API recibe el RUC fuera de las respuestas. Lo acepta solo si pertenece a la instantánea fijada (SHA-256 de la campaña) y su tercer dígito es 6 o 9. Guarda `ORG-` más HMAC-SHA-256 con la clave independiente `RESEARCH_FORM_ORG_KEY`, en `corpus.responses.organisation_ref` (migración `r0009_organisation_ref`). Nunca guarda, registra ni devuelve el RUC. Las demás rutas opcionales no cambian y no guardan ninguna referencia |
| 4 | Control de acceso | Ningún rol tiene permisos concedidos sobre la tabla salvo su propietario. La aplicación, el análisis, el operador, el aprobador y el importador no leen la referencia. Solo llegan a ella los roles que ya leen todo el corpus: el superusuario de arranque, el migrador y el de respaldos. Las instantáneas científicas copian solo las respuestas, y el retiro o la purga la borran con la fila. No hay función de vinculación, publicación ni ranking |
| 5 | Despliegue | `scripts/research/compose.h11-web.yaml` monta la carpeta de custodia en solo lectura también en la API, cuyas redes son internas. `deploy/pilot-s1/up.sh` sirve S1 v0.2, genera la clave y exige el archivo DPA |

## 2. Cambio del contrato (imprescindible)

`POST /v1/research/s0/submissions` admite el campo opcional `organisation`: 13 dígitos, fuera de `answers`.
- **Obligatorio** con S1 v0.2, una instantánea H11 y `P18 = derived`; **prohibido** en cualquier otro caso.
- Un valor fuera de la lista, con tercer dígito distinto de 6 o 9, o con otra ruta, da `invalid` (CNT-09). Uno mal formado da 422.
- La apertura puede servir `SYN-INSTR-S1-v0.2`.

`openapi.json` y `api-types.ts` se regeneraron. Detalle en [API-SPEC](API-SPEC.md).

## 3. Cambio del consentimiento (imprescindible)

**Versión:** texto **P-v0.3**, huella `1648881e…a2ac`. Con la referencia, la hoja y el ítem dicen:
- que se envían el tipo, la actividad registrada y el RUC;
- que THEMIS comprueba el RUC en la lista y lo convierte de inmediato en una referencia interna cifrada con una clave secreta, sin guardar el RUC ni el nombre;
- que la referencia es estable, para estudiar juntas las respuestas sobre una organización;
- que con pocas participantes de una organización sería más fácil reconocerlas;
- que la referencia se guarda aparte, ninguna cuenta de análisis la lee y la clave la custodia [persona o función autorizada, D-26];
- que no habrá resultados, listas ni rankings por organización sin criterios aprobados;
- que las demás rutas no guardan referencia.

**Sin la referencia** (S1 v0.1 o un listado sintético), se muestra el texto anterior.

**Siguen pendientes:** los marcadores jurídicos (D-19, D-24 y D-26).

**Condiciones de reutilización:** las políticas del INEC para su información geográfica permiten la comunicación pública gratuita y las obras derivadas citando la fuente, pero prohíben distribuir o ceder la información sin autorización. No hay condiciones declaradas para la DPA. Por eso el catálogo no se versiona, aunque la página cita la fuente: «INSTITUTO NACIONAL DE ESTADÍSTICA Y CENSOS (INEC), División Político-Administrativa 2026, Quito, Ecuador».

## 4. Pruebas afectadas (una ejecución integral, respuestas sintéticas)

- **`check_form.ps1 -Variant H11`** sobre PostgreSQL 17, en proyectos nuevos, migrado hasta `r0009_organisation_ref`. 0 fallos:
  - **fase `main`:** 31 comprobaciones;
  - **fase `s1`:**
    - 7 rutas admitidas, con la «seleccionada» acompañada de un RUC de la lista;
    - 9 combinaciones incoherentes rechazadas;
    - **territorio DPA:** provincia `17` con cantón `1701` admitida; provincia sintética, cantón de otra provincia y unidad `90` rechazados;
    - **organización:** rechazos cuando falta con la ruta seleccionada, está fuera de la lista, acompaña otra ruta o es un miembro que no es RUC de sociedad; 422 si está mal formada;
  - **caída de la base y reintento:** correctos.
- **Privacidad, consultada sin pausar la campaña** para dejarla disponible:
  - 11 respuestas y 2 referencias, ambas con forma válida y solo con `P18 = derived`;
  - 0 valores de 13 dígitos en las respuestas o las referencias;
  - 0 roles de aplicación o análisis con lectura de la referencia, y 0 columnas de referencia en las instantáneas;
  - la API solo tiene `research_app`, la campaña, la clave de códigos, la clave de referencias, la carpeta, la variante y el modo; la web no tiene ninguna variable `RESEARCH_*`;
  - API y web sin puertos y solo en redes internas;
  - 145 líneas de registro sin ningún número de 13 dígitos, referencia, K02 ni código de retiro.
- **Recorrido en Edge, escritorio y móvil emulado:**
  - la hoja explica la referencia y que no habrá rankings;
  - catálogo H11 listo (8 s en móvil), búsqueda, confirmación, envío admitido, código mostrado y retiro recibido;
  - el RUC viajó fuera de las respuestas; 0 peticiones a otros orígenes; sin almacenamiento ni cookies.
- **Unitarias:**
  - API: 95 pruebas de Python (nuevas en `test_research_organisation.py`), Ruff y mypy estricto;
  - web: 102 de 102 en Node (nuevas en `research-organisation.test.mjs`), lint y typecheck.

**No verificado:**
- la actualización de un clúster r0008 existente a r0009;
- las baterías históricas (`check_gate`, `check_withdrawal` y otras), en las que solo cambió la cabeza esperada.

## 5. Condiciones pendientes para participantes reales

> **033:** registro histórico. La lista vigente es [R1-LAUNCH-CONDITIONS.md](R1-LAUNCH-CONDITIONS.md).

Además de las de [028 §5](PILOT-028-S1.md):
1. **Aceptación formal de ADR-0031.**
2. **Criterios de privacidad y divulgación por organización:** umbral mínimo de participantes por referencia, supresión y prohibición de rankings. Sin ellos no hay análisis ni publicación por organización.
3. **Custodia de `RESEARCH_FORM_ORG_KEY`:**
   - quién la guarda (D-26);
   - rotación, sabiendo que rotarla rompe la estabilidad;
   - destrucción con el plazo de D-24;
   - procedimiento y acta para cualquier vinculación con el SRI.
4. **Revisión jurídica** de tratar un identificador de organización vinculado a relatos de irregularidades, y **revisión ética** de la hoja P-v0.3.
5. **Reutilización de la DPA:** confirmar con el INEC o mantener el archivo externo; registrar la fuente según DATA-GOVERNANCE §3.
6. **Respaldos:** contienen la referencia; cifrado y plazo (MNE-12).
7. **Prueba cognitiva** (CP-10) de la explicación de la referencia.
