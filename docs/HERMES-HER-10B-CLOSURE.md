# THEMIS — Cierre técnico de HER-10b para R0/S0

**Estado: ACEPTADA.** El Ing. Jorge Andrés Urgilés la aceptó formalmente en 024-F.21, manteniendo todos los riesgos, observaciones y requisitos pendientes antes de R1.

**024-F.20 · 2026-12-23 · CASA.**

- En 024-F.20, el responsable aceptó los resultados técnicos de 024-F.19 y pidió preparar esta acta.
- La base es `95cb5be`, en la rama `work/her-07-design`, sin integrar en `main`.
- **HER-10b queda cerrado técnicamente, exclusivamente para R0/S0** (024-F.21).

Base normativa:

- [ERS v0.8](THEMIS-ERS-v0.8.md);
- [ADR-0028](adr/0028-directorio-unificado-empleadores.md), aceptado parcialmente solo para R0/S0. D-35, D-36, D-41 (opción L, provisional), D28-07 y D28-08 se autorizaron en 024-F.15;
- [registro de HER-10b](HERMES-HER-10B-RECORD.md) y [auditoría de usabilidad](MNEMOSYNE-S1-USABILITY-AUDIT.md).

El registro conserva su redacción. **Esta acta prevalece sobre él.**

## 1. Declaraciones

1. **Solo R0/S0 y solo datos sintéticos.** Sin fuentes reales, sin red externa y sin consultas a servicios del Estado.
2. **S1 es solo admisión.** No se analiza ni se publica (AC28-28, cumplido por rechazo).
3. **S1 no se ofrece a personas**, ni siquiera en la revisión cognitiva (CP-10), hasta que se apruebe su propia hoja de información (UX-05, §5).
4. **PA-16 sigue sin acreditar**, el instrumento no está congelado para R1 y **R1 no está autorizado**. Puertas B y B-R cerradas. RF-42 parcial.
5. **Sin migraciones en DEV ni DEMO.** `r0005_campaign_selector` solo se aplicó en perfiles científicos desechables. `main` sigue en `r0004`. Integrar requiere una autorización aparte y, antes, la reconciliación de §7.

## 2. Alcance que se cierra

- **Variante S1 sintética:** `SYN-INSTR-S1-v0.1` y `SYN-DICT-S1-v0.1`, con huellas ancladas sin cambios (instrumento `3897c913…a2b`). Son los ítems de S0 v0.2 más Q16.
- **Q16 y el selector local:**
  - descarga única de la instantánea `SYN-UED-SEL-1.0.0`, comprobada con la huella que fija la campaña (`df3bf826…f5f`);
  - búsqueda solo en memoria, con confirmación expresa;
  - seis rutas;
  - solo se envían V18, P18, V20 y PAR (RL-04 (i)).
- **Migración `r0005_campaign_selector`:** una fijación inmutable por campaña, `register_selector` y `selector_pin`, y `register_version` con P18 y PAR.
- **Admisión:** solo se validan respuestas de la versión que sirve el proceso y, en S1, con la instantánea fijada (R10B-01).
- **Usabilidad (024-F.18 y 024-F.19), solo presentación y búsqueda:**
  - el desplegable ya no tapa los botones;
  - aviso del límite de 20 resultados;
  - ejemplos de búsqueda solo con instantáneas `SYN-`;
  - identificadores con separadores.

## 3. Evidencia

| Momento | Evidencia | Resultado |
|---|---|---|
| Implementación (`d2cebe3`) | pytest, Node, ESLint, `tsc`, `check_form.ps1` S1 y S0 en PostgreSQL 17, sondas de la base ([registro §6](HERMES-HER-10B-RECORD.md#6-pruebas-y-resultados)) | `failures=0`; 1 056 combinaciones con el oráculo del backend |
| Revisión independiente 024-F.16 | Dictamen **FAVORABLE CON OBSERVACIONES** | 3 bloqueantes (R10B-01 a R10B-03) |
| Correcciones 024-F.17 (`7981cc2`) | R10B-01, R10B-03, R10B-04, R10B-05 y R10B-09. Baterías de R10B-02 con la cabecera r0005 ([registro §11.2](HERMES-HER-10B-RECORD.md#112-baterías-de-r10b-02)) | Compuerta 18 de 18, lotes 24 de 24, instantáneas 11 de 11, archivo y servicio de retiro OK. Tras corregir dos expectativas del arnés: retiro 12 de 12 (1 omitida, la pesada) y ampliada 55 de 55 |
| Recorrido del responsable en Edge (024-F.18) | Formulario S1 con PostgreSQL, envío admitido | `Finish` con `failures=0` sobre sus registros |
| Sondas en Edge 159 (024-F.18 y 024-F.19) | [Auditoría §3.1, §7 y §9](MNEMOSYNE-S1-USABILITY-AUDIT.md) | Una descarga sin cookie ni referer; huella alterada sin listado; ninguna petición al escribir; envío sin nombre ni identificador; almacenamiento vacío; 320 px sin desbordamiento |
| Mejoras de 024-F.19 (`95cb5be`) | `node --test`, ESLint y `tsc`; sonda en Edge | 54 de 54; sin errores; aviso, ejemplos y separadores verificados |
| **Consolidación final (024-F.20)** | `check_form.ps1 -Phase Finish` y `-Phase Down` sobre el último entorno S1 | **`failures=0`** en las dos fases. AC-17 (`api` solo con `research_app` y las variables del formulario; `web` sin `RESEARCH_*`), prueba 9 (tres roles rechazados) y AC-18 sin patrones prohibidos en `api` (184 líneas), `web` (9) y el clúster (103). No quedan contenedores, volúmenes ni estado |

No se repitió ninguna batería ya aprobada: los cambios posteriores a 024-F.17 son de presentación y búsqueda en el cliente, y no tocan el esquema ni la admisión.

## 4. Criterios de aceptación

### 4.1 Verificados (solo R0/S0, sintético)

| AC | Evidencia |
|---|---|
| AC28-06 | Node (vectores compartidos con HERMES) y Edge: búsquedas sin tildes y con tildes («sintetica», «páramo costa») |
| AC28-14 | Una sola fijación inmutable por campaña; la respuesta no lleva la versión, el identificador ni el nombre de la instantánea |
| AC28-15 | Cada ruta termina en códigos y permite enviar (Node, PostgreSQL y `check_form_http.py`) |
| AC28-16 | Toda elección, también la coincidencia única por identificador, pide confirmación (componente). En Edge se comprobó que elegir un resultado abre la confirmación y que «No, volver a buscar» devuelve el foco al buscador |
| AC28-17 | V18 y V20 salen de la entrada, nunca del nombre |
| AC28-18 | Sin credenciales, sin referer y sin K02, por una ruta estática distinta de la de envío (Node, HTTP y Edge) |
| AC28-19 | Una descarga por carga de página (Edge). Que se hace al mostrar Q16 se verificó en el código: el componente solo se monta en ese ítem |
| AC28-20 | `autocomplete="off"`, `spellcheck="false"` y sin `name`, en el código. Sin *service worker* ni almacenamiento, en Edge |
| AC28-21 | La fila solo tiene las cuatro variables (Node y la carga capturada en Edge); nada en el almacenamiento. La entrada candidata solo vive en la memoria del componente (código) |
| AC28-22 | `scan_logs.py` con los patrones nuevos, sin hallazgos (también en 024-F.20) |
| AC28-23 y AC28-24 | 1 056 combinaciones; los campos de identificador o nombre y la Modalidad 2 se rechazan |
| AC28-25 | Ante cualquier fallo, incluida la huella alterada en Edge, las demás rutas siguen disponibles y no se envía nada |
| AC28-26 | La apertura lee la instantánea como bytes, sin importar HERMES |
| AC28-40 | Un formato desconocido no se registra y la campaña no abre |
| AC28-42 | Ninguna ruta nueva; solo el campo `selector` en la apertura |

**No aplican:** AC28-27 (opción L) y AC28-28 (cumplido por rechazo).

### 4.2 Pendientes, fuera del cierre R0/S0

Antes de adoptar un instrumento definitivo o de ofrecer S1 a personas:

1. **Verificación CIIU** de los términos de búsqueda y de los ejemplos de actividad, contra la CIIU 4.1 V2 que el responsable aportó en MNE-06. **Aplazada por el responsable en 024-F.19**: no se añadió ningún término.
2. **Revisión cognitiva (CP-10)**, con medición del tiempo y el objetivo provisional de 5 a 7 minutos.
3. **Revisión metodológica**, y **revisión jurídica o laboral** de las categorías de V18 (OV-06-12), de los textos de Q16 y de las preguntas señaladas en la propuesta P-v0.1.
4. **Versionado del texto visible.** La huella SYN-FP-2 no lo cubre.
5. **Aprobación de la hoja de información de S1** (UX-05) y de una versión nueva del texto. Las dos se publicarán en documentos nuevos con su propia huella.

## 5. Documentos aceptados solo como propuestas

En 024-F.20 el responsable aceptó como **propuestas documentales** los documentos siguientes. **No son textos definitivos ni están autorizados para participantes reales:**

- [Hoja de información de S1, v0.1](MNEMOSYNE-CONSENT-S1-v0.1-PROPOSAL.md);
- [Redacción simplificada P-v0.1](MNEMOSYNE-S1-WORDING-PROPOSAL-v0.1.md);
- [Auditoría de usabilidad](MNEMOSYNE-S1-USABILITY-AUDIT.md).

El formulario sigue mostrando la redacción vigente y el consentimiento `SYN-CONSENT-S0-v0.1`. No se modificó ningún instrumento, categoría, huella ni documento aceptado.

## 6. Hallazgos y riesgos que siguen abiertos

| ID | Estado |
|---|---|
| R10B-06 | **Para la reconciliación (§7):** falta la protección contra `TRUNCATE` de `admission.campaign_selectors` |
| R10B-07 | **Para la auditoría integral:** `register_selector` no comprueba que la campaña sea S1 |
| R10B-10 | **Para la auditoría integral:** trazar RL-04 (i) en la ERS siguiente y alinear `SYN-V18-OTR` |
| R10B-08 | **Resuelto en 024-F.19** |
| UX-05 | **Abierto:** S1 no se ofrece a personas hasta aprobar su hoja de información |
| R-H10-1 | Integridad, no autenticidad: la huella fijada no es una firma |
| R-H10-2 | Observación local de la búsqueda, rendimiento en dispositivos modestos, V18 sin revisión jurídica y textos sin validación cognitiva |
| Registro §9 | La caché de descarga es por página; `/research` no tiene política de seguridad de contenido (CSP), igual que en HER-06 |

**No hay bloqueantes técnicos en R0/S0.**

## 7. Relevo para consolidar E2

### 7.1 Estado del repositorio (verificado en 024-F.20)

| Elemento | Estado |
|---|---|
| `work/her-07-design` | `95cb5be`, igual que `origin`, árbol limpio. 17 commits por delante de `origin/main` y ninguno por detrás. *Worktree* `D:\THEMIS-HER-09` |
| `origin/main` | `8849947`, sin cambios en toda la serie 024-F (cierre de MNE-11). El `main` local está en `5580b50`, un antecesor que se adelanta sin conflictos |
| `origin/work/r1-preparation-e0` (E2) | `13f593c`, 3 commits sobre `8849947` (E0, E1 y E2-a). Sin *worktree* local |
| *Worktree* `D:\THEMIS` | `work/mne-11-r0` en `98adf9c`, por detrás de su `origin`. No se tocó |
| Pila de *stash* | Vacía |
| Entorno desechable S1 | Retirado (`Down`): sin contenedores, volúmenes ni `.verify/her06-state.json` |

Las dos ramas parten de `8849947`. **26 archivos se modifican en ambas**: la admisión, el esquema, el formulario, los scripts de verificación, el contrato OpenAPI y la documentación común.

### 7.2 Qué falta para cerrar E2

Según su [registro §5](https://github.com/jorgeandresur18/THEMIS/blob/work/r1-preparation-e0/docs/R1-PREPARATION-E2-RECORD.md), en la rama de E2:

1. `check_form.ps1` completo, con `check_form_http.py`, AC-17, AC-18 y AC27-01 sobre los contenedores reales;
2. el recorrido integral en Edge con la API real:
   - envío admitido;
   - recarga durante un resultado incierto y «Comprobar mi envío anterior»;
   - reintento con el mismo código;
   - retiro;
   - sin violaciones de CSP;
3. `check_history.ps1 -E1Commit 004b7bf -E1Revision r0004_withdrawal`;
4. `check_archive.ps1` con la cabecera `r0005`;
5. ESLint, `tsc` y la compilación de la web.

Después: verificación independiente focalizada, aceptación definitiva de ADR-0027 y ratificación de PP-10.

### 7.3 Secuencia propuesta (cada paso requiere su autorización)

1. **Aceptar esta acta** y hacer su commit en `work/her-07-design`.
2. **Ejecutar los pendientes 1 a 5 de E2 en CASA**, en un *worktree* nuevo de `origin/work/r1-preparation-e0`, sin tocar `D:\THEMIS-HER-09` ni `D:\THEMIS`. CASA ya tiene `themis-web:test` y Python, que faltaban en TRABAJO.
   - **Precaución:** `check_form.ps1` de las dos ramas usa el mismo puerto (`13250`) y el mismo archivo de estado. Solo puede haber un entorno a la vez; el de HER-10b ya está retirado.
   - Las imágenes deben llevar etiquetas propias de E2, para no reutilizar `testher10b`.
3. **Verificación independiente de E2** y decisión sobre ADR-0027.
4. **Reconciliación**, en una rama nueva desde `main`, cuando las dos ramas estén aceptadas y haya autorización para integrar. Estrategia lineal aceptada provisionalmente ([registro §11.3](HERMES-HER-10B-RECORD.md#113-reconciliación-con-workr1-preparation-e0-aceptada-provisionalmente-sin-ejecutar)):
   - primero `r0005_robust_submission`;
   - HER-10b pasa a `r0006_campaign_selector`, con la protección contra `TRUNCATE` de R10B-06;
   - la lista AC-17 queda con cinco nombres;
   - `submit` combina los códigos derivados con la comprobación de R10B-01;
   - el contrato y los tipos se regeneran una sola vez;
   - se repiten las baterías de compuerta, lotes, instantáneas, retiro y formulario S0 y S1.

## 8. Aceptación

- [x] **024-F.21:** el responsable acepta esta acta y el cierre técnico de HER-10b, exclusivamente para R0/S0, manteniendo todos los riesgos, observaciones y requisitos pendientes antes de R1.

En el mismo cambio se actualizaron el BACKLOG y AGENTS.md §2. En 024-F.21 se autorizó además ejecutar los pendientes 1 a 5 de E2 en un *worktree* nuevo (`D:\THEMIS-E2`), sin reconciliar las migraciones. Integrar en `main` sigue requiriendo una autorización aparte.
