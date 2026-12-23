# THEMIS — Registro de la etapa E0 de preparación de R1 (024-F.1, R0/S0)

**Autorización:** el responsable, Ing. Jorge Andrés Urgilés, autorizó la etapa E0 **exclusivamente para R0/S0** el 2026-12-23 (PROMPT 024-F.1), en la rama `work/r1-preparation-e0` creada desde `8849947`. Plan y diagnóstico en [R1-PREPARATION-PLAN](R1-PREPARATION-PLAN.md).

**Alcance y límites:** solo datos sintéticos (`SYN`). Sin migraciones, sin cambios de esquema ni de contrato OpenAPI, sin dependencias nuevas y sin tocar DEV, DEMO ni evidencias anteriores. No se modifica ningún ADR aceptado ni revisión de la ERS. **No se acredita ningún criterio PA ni CP**: este registro reúne evidencia y propone estados; las declaraciones corresponden al responsable. R1 y la recopilación real no se habilitan. Puertas B y B-R cerradas. Máximo de dos publicaciones por campaña sin cambios.

## 1. Resumen

| Ítem | Resultado |
|---|---|
| E0.1 | Consolidación documental de PA-16 (mecanismo) y PA-17 a PA-22 (§2). Ninguna se declara acreditada |
| E0.2 | Estudio con 300, 400 y 500 respuestas, con y sin cantón: el motor publica en los seis escenarios, sin fugas según el verificador independiente; 274 s en total (§3) |
| E0.3 | Reintento con `Retry-After` (R-H6-2), región viva persistente y CSP con nonce en `/research` y `/research/retiro` (R-H6-4, parcial) (§4) |
| E0.4 | O-R3-1 corregida (reserva liberada en `finally`) y prueba de códigos determinista, con el mismo umbral y dos comprobaciones más estrictas (§5) |

## 2. E0.1 Consolidación documental: PA-16 (mecanismo) y PA-17 a PA-22

Estados **propuestos**, a efectos de CP-02. «Mecanismo R0/S0» significa que la evidencia sintética existe y está cerrada en un acta, pero no basta para R1.

| PA | Requisito (ERS v0.8 §14) | Evidencia existente | Lo que falta | Estado propuesto |
|---|---|---|---|---|
| **PA-16-M** | Instrumento y diccionario versionados; versión aprobada inmutable; NS, NA, PNR y omisión distintos de los valores y nunca imputados sin regla preregistrada | MNE-08: generador, oráculos y ocho mutaciones, entre ellas «desconocimiento convertido en NA» ([acta](MNEMOSYNE-MNE-08-CLOSURE.md)). HER-04: inventario anclado, compuerta de arranque y validación por la versión anclada sin recurrir a S0 v0.2 (AC-19, R-AC19-01; `version_gate.py`, `versions.py`, `test_research_version_rules.py`, `check_gate.ps1`) ([acta](HERMES-HER-04-CLOSURE.md)) | No existe una versión **aprobada para R1**: el instrumento no está congelado. PA-16-F se repite sobre la versión congelada (paso 6 del protocolo §20) | Mecanismo con evidencia R0/S0; **sin acreditar** (todas las actas lo declaran así) |
| **PA-17** | Sin consentimiento de la versión vigente no se guarda respuesta; consentimiento separado del corpus | Admisión: `consent_affirmed` y versión de consentimiento exigidos (`test_research_submissions.py`, `test_research_intake.py`, `test_research_form.py`); el corpus guarda la versión M01b, nunca la identidad | La separación entre registro mínimo de consentimiento y corpus está condicionada a la armonización jurídica con RF-31 (OV-07-07); el texto carece de aprobación jurídica y ética | Mecanismo de guardado condicionado verificado R0/S0; separación pendiente de revisión jurídica |
| **PA-18** | Importación sintética: columnas identificativas o ajenas al diccionario rechazan el lote; reimportación idempotente; exclusiones trazadas | HER-05: L0 a N3, DV-01 a DV-13, `check_batches.py`, `build_reference_batch.py` (huella de oro), `test_research_intake.py` ([acta](HERMES-HER-05-CLOSURE.md): «PA-18 (mecanismo)») | Canal C real y su revisión (D-17 lo limita a lo sintético) | Mecanismo R0/S0 |
| **PA-19** | Separación de accesos entre dominios; ninguna ruta convierte respuestas en evidencia; sin recursos de terceros, IP, agente de usuario ni huella | HER-04: AC-01 a AC-04, AC-10, `check_domain_separation.ps1`, `test_research_architecture.py`; HER-06: AC-17, AC-18 (aplicación), prueba 9 y separación OpenAPI ([acta](HERMES-HER-06-CLOSURE.md)); E0.3: CSP sin terceros (§4) | R-H6-3 (hora exacta en el registro de la API); RLS definitivo antes de R1 (RNF-18); verificación en el canal real | Mecanismo R0/S0 con un riesgo residual abierto (R-H6-3) |
| **PA-20** | Supresión primaria y complementaria; sin salidas por empleador; sin reconstrucción entre geografías ni publicaciones | MNE-09 y MNE-10: `disclosure.py`, INT-1 con certificados, auditoría conjunta, `check_disclosure.py` independiente ([acta MNE-10](MNEMOSYNE-MNE-10-CLOSURE.md): «PA-20 en su mecanismo»); E0.2 sin fugas en seis escenarios nuevos | LIM-M10-5 (independencia parcial del verificador), LIM-M10-6, RR-M11-5; T-12 y T-13 omitidas | Mecanismo R0/S0 |
| **PA-21** | Mismos bytes con la misma instantánea y versión; desviaciones registradas; declaración de población, tamaño, fechas y sesgos | MNE-09 (`check_analysis.py`, huellas idénticas en 3.12 y 3.13) y MNE-10 (RB-17 satisfecha para R0/S0); E0.2 reproduce byte a byte los documentos de 300 respuestas (§3.4) | Preregistro depositado (CP-04) y registro de desviaciones sobre datos reales | Mecanismo R0/S0 |
| **PA-22** | Retiro con código sintético antes y después del congelamiento | MNE-11: `r0004_withdrawal`, `test_research_withdrawal.py`, `check_withdrawal.py`, congelamiento negado con retiros pendientes ([acta](MNEMOSYNE-MNE-11-CLOSURE.md): «PA-22 solo en su mecanismo sintético») | RR-M11-1 a RR-M11-4; D-19 para uso real; canal y plazo aprobados | Mecanismo R0/S0 |

**PA-24** (fuera de E0.1) gana la CSP y el reintento de E0.3, pero sigue sin acreditar: su verificación en el canal real corresponde a CP-05 y CP-17.

## 3. E0.2 Estudio de utilidad estadística

### 3.1 Método

- **Script:** [`scripts/research/study_utility.py`](../scripts/research/study_utility.py). Solo biblioteca estándar; sin base de datos, red ni persistencia.
- **Datos:** generador MNE-08 con la semilla 20261216 y 640 sesiones, que dan 558 respuestas sintéticas (huella de los registros `d43f8f64496f1f924f65be95972b71c5f84438a6747f5157f2f2833446e6abf3`). Los tamaños 300, 400 y 500 son prefijos anidados de esa campaña.
- **Motor y garantías:** se usa sin cambios el motor de MNE-09 a MNE-11, con k = 10, supresión complementaria, identidades completas, INT-1, fallo cerrado y `MAX_AUDIT_WORK`. Cada documento se somete al verificador independiente (`check_disclosure.single` y `check`), y cualquier fuga detiene el estudio con código 1.
- **«Sin cantón»:** es una **aproximación**. Todo cantón sustantivo de V16 se sustituye por PNR (nadie informa el cantón); los saltos y demás estados se conservan. No se modifica el instrumento. Un instrumento sin V16 eliminaría además la fila de V16; por eso esta variante es una cota pesimista de la utilidad sin cantón.
- **Métricas:** posiciones de conteo del documento (1 015, incluida la declaración de N_val) publicadas o suprimidas; proporciones publicadas, suprimidas o no calculables (419); proporciones «principales» publicadas (de 67); N_val; tablas sin ninguna supresión; certificados INT-1 verificados por el verificador independiente.
- **Ejecución:** un solo proceso, con Python 3.13.17 en TRABAJO, con límite de 2 h y progreso registrado por escenario.

### 3.2 Resultados

| Escenario | Análisis (s) | Verificación (s) | Conteos publicados / 1 015 | Proporciones publicadas / 419 | Principales / 67 | N_val | Certificados INT-1 | Fugas |
|---|---|---|---|---|---|---|---|---|
| 300 con cantón | 23,9 | 28,1 | 258 (25,4 %) | 54 | 9 | 300 | 421 | 0 |
| 300 sin cantón | 18,3 | 28,1 | 258 (25,4 %) | 54 | 9 | 300 | 421 | 0 |
| 400 con cantón | 15,5 | 28,8 | 342 (33,7 %) | 82 | 13 | 400 | 378 | 0 |
| 400 sin cantón | 15,6 | 28,2 | 332 (32,7 %) | 81 | 13 | 400 | 378 | 0 |
| 500 con cantón | 15,0 | 29,2 | 353 (34,8 %) | 88 | 14 | 500 | 358 | 0 |
| 500 sin cantón | 14,7 | 28,2 | 343 (33,8 %) | 83 | 13 | 500 | 358 | 0 |

En todos los escenarios se publican 4 ceros estructurales. Solo un bloque de los 17 (la declaración de N_val) carece de supresión. Como contraste, la referencia de MNE-10 (433 respuestas) publicó 341 cifras, 82 proporciones y 12 principales; los valores encajan entre 400 y 500.

Publicadas por tabla (con cantón; sin cantón entre paréntesis cuando difiere):

| Tabla | 300 | 400 | 500 |
|---|---|---|---|
| T-01 | 95/169 | 121/169 (119) | 124/169 (122) |
| T-02 | 2/46 | 2/46 | 2/46 |
| T-03 | 1/77 | 1/77 | 1/77 |
| T-04 | 19/154 | 32/154 | 34/154 |
| T-05 | 19/88 | 25/88 | 29/88 |
| T-06 | 18/77 | 31/77 | 29/77 |
| T-07a | 2/55 | 4/55 (2) | 10/55 (2) |
| T-07b | 8/95 | 14/95 | 16/95 |
| T-08 | 20/42 | 20/42 | 20/42 |
| T-09a | 8/99 | 10/99 | 8/99 |
| T-09b | 6/117 | 6/117 | 9/117 |
| T-09c | 4/117 | 4/117 | 4/117 |
| T-10 | 16/89 | 33/89 | 32/89 |
| T-11 | 75/141 | 100/141 (95) | 102/141 (97) |
| T-14 | 10/57 | 12/57 (10) | 12/57 |
| T-15 | 8/10 | 8/10 | 8/10 |

### 3.3 Lectura (insumo para E1; sin decisión)

1. **Con 300 respuestas el motor publica.** Publica una cuarta parte de los conteos, N_val y 9 de 67 proporciones principales. El fallo cerrado no se activó en ningún escenario.
2. **De 300 a 400 respuestas la utilidad sube claramente** (conteos de 258 a 342, proporciones de 54 a 82, principales de 9 a 13). **De 400 a 500 la ganancia es marginal** (353, 88, 14).
3. **El tamaño no mejora varias tablas.** T-02, T-03, T-08, T-09c y T-15 quedan iguales con cualquier tamaño, y T-02, T-03 y T-09c casi enteramente suprimidas. Es un efecto del diseño de los cruces y de la supresión complementaria, no del tamaño. La agregación (PP-14) y la definición de las tablas pesan más que la meta de respuestas.
4. **El cantón no se publica en ninguna tabla**: T-12 y T-13 están omitidas en S0 desde MNE-10. Con la aproximación usada, retirar el cantón no mejora la utilidad: la reduce ligeramente en T-01, T-07a, T-11 y T-14 a partir de 400 respuestas, porque la sustitución por PNR añade celdas que deben protegerse. El efecto de un instrumento sin V16 solo puede medirse con una versión nueva del instrumento, que no está autorizada. Recoger el cantón no aporta salidas en el piloto y sí riesgo de custodia (RNF-16).
5. **Coste:** unos 15 a 24 s de análisis y 28 a 29 s de verificación por escenario. No hay riesgo de rendimiento a estos tamaños (LIM-M10-3 no se activa).

### 3.4 Reproducibilidad

Una segunda ejecución de los escenarios de 300 respuestas reprodujo byte a byte los documentos:

- con cantón: `f510560dfcf99669209b702b4a724dfc88f2c3714adcf92de365c6895dca3a7b`;
- sin cantón: `6ac4a8626e4d04311174c829e904955d6ca2af8fc09ce86154818e77a490528a`.

Huellas de la primera ejecución para 400 y 500 respuestas (con y sin cantón): `cd730bee…f289`, `6b9f40ee…3e01`, `f1d2100c…3b19` y `3cd42556…3f80`. La salida JSON completa se regenera con el script y no se versiona.

## 4. E0.3 Formulario: `Retry-After`, región viva y CSP

| Cambio | Archivos | Detalle |
|---|---|---|
| Reintento con `Retry-After` (R-H6-2) | `apps/web/app/research-prototype/research-service.ts` | Solo ante 429, que la API emite antes de tocar la base (`routes.py`, `Retry-After: 2`). Se repite la misma petición, con la misma K02, como máximo dos veces, con una espera de 1 a 10 s. Se aplica a la apertura, los eventos, el envío y el retiro. No se reintentan 5xx, errores de red ni el `throttled` horario de la base (RR-M11-2 sigue abierto). Si se agotan los intentos, el envío sigue «sin confirmar» y ofrece reintentar. Parámetros sujetos a PP-10 |
| Región viva persistente (R-H6-4, CP-15) | `announcement.ts`, `form.tsx`, `withdrawal-form.tsx` | Un único `role="status"` (`aria-live="polite"`, `aria-atomic`) como primer hijo de la raíz común, conservado entre vistas. Nunca lee en voz alta el código de retiro: solo indica que está en pantalla. En el retiro, la región existe antes del resultado y se vacía antes de cada solicitud, para que un resultado repetido vuelva a anunciarse |
| CSP (R-H6-4, CP-17) | `apps/web/lib/research-csp.ts`, `apps/web/proxy.ts` | Solo en `/research` y `/research/retiro` (dinámicas). Nonce de 128 bits por petición; `default-src 'self'`; `script-src 'self' 'nonce-…' 'strict-dynamic'`; `style-src 'self' 'nonce-…'`; `style-src-attr 'unsafe-inline'` (propiedades CSS del texto pixelado y de la barra de progreso, que no ejecutan código); `connect-src 'self'`; `object-src`, `base-uri`, `frame-ancestors`, `frame-src` y `worker-src` en `'none'`. En `next dev` se añaden `'unsafe-eval'` y `ws:`. La comprobación de origen sigue antes que la CSP. El prototipo aislado `/research-prototype` es estático y queda fuera. `upgrade-insecure-requests` y HSTS se aplazan al despliegue con HTTPS (D-29) |

**Pendiente de R-H6-4:** la prueba con un lector de pantalla real, la aprobación jurídica y ética del texto y la purga del búfer antiabuso (D-24). La compatibilidad de `style-src-attr` en navegadores antiguos no está verificada: si falta, solo se degrada la presentación.

## 5. E0.4 Correcciones

- **O-R3-1:** el formulario libera la reserva del envío en un `finally`, también si el servicio fallara de forma inesperada, y ese caso se trata como resultado incierto que se reintenta con la misma K02. El simulador y el formulario de retiro también liberan su reserva en un `finally`.
- **Prueba inestable `test_single_typing_errors_are_detected`:** fallaba en torno al 0,8 % de las ejecuciones porque usaba un único código aleatorio nuevo, cuyos 540 errores de un carácter debían detectarse todos, con una probabilidad de escape de 2⁻¹⁶ por error. Ahora es **determinista**: 40 códigos de semilla fija, construidos con una implementación independiente del formato de ADR-0026, dan 21 600 errores. Se conserva el criterio (tasa de detección > 0,999) y se añaden dos comprobaciones más estrictas: todo error en el grupo de control se detecta, y los escapes no superan 5 (esperados ≈ 0,3; observados 0). Una prueba nueva comprueba además que 200 códigos de `new_code()` llevan un grupo de control válido.

## 6. Verificación

| Comprobación | Entorno | Resultado |
|---|---|---|
| `node --test` de `research-csp`, `research-service`, `research-prototype` y `coverage` | Node 24.24.0, TRABAJO | 7 + 15 + 25 + 5 = 52 aprobadas |
| `npm run lint`, `npm run typecheck`, `npm run build` | Copia temporal de `apps/web` fuera del repositorio, con `npm ci` desde el lockfile sin cambios (autorizado en 024-F.1; sin dependencias nuevas) | Sin errores; `/research` y `/research/retiro` dinámicas |
| Cabeceras y HTML de `next start` local (127.0.0.1, sin API ni base) | Misma copia | CSP en `/research` y `/research/retiro` y no en `/` ni en el prototipo; 13 de 13 scripts con el nonce de la cabecera; nonce distinto por petición; sin `<style>` en línea ni recursos externos; host ajeno → 403 |
| Edge headless (`--dump-dom`, registro de consola) | Misma copia | `/research` hidrata bajo la CSP (pasa de «Cargando» a «No disponible», porque la API no existe en esta prueba) y la región viva persistente muestra el texto actualizado; `/research/retiro` incluye su región persistente; **0 violaciones de CSP**. Un control positivo, con una página local y un script bloqueado, sí registra la violación |
| Ruff (lint y formato) y mypy estricto | `themis-api:test` (Python 3.13.18) sobre una copia en C: | Sin hallazgos en los archivos Python nuevos o modificados (mypy con `--follow-imports=silent`). Siguiendo las importaciones aparecen 3 errores **ya existentes** en `scripts/research/check_analysis.py`, que no se modifica |
| `pytest tests/test_research_withdrawal.py` | `themis-api:test` | 10 aprobadas |
| Estudio E0.2 | Python 3.13.17 | 6 escenarios, 0 fugas, 274 s; reproducción byte a byte con 300 respuestas |

**No ejecutado, por no estar afectado o por ser pesado:**

- las baterías de PostgreSQL (`check_postgres*`, `check_snapshots.py`, `check_withdrawal.py`, `check_archive.ps1`);
- `check_disclosure.py` y `check_analysis.py` completos (el motor no cambia);
- el recorrido E2E `check_form.ps1` con API y base.

Docker no puede montar la unidad H: en este equipo («stale file handle»), por lo que las comprobaciones en contenedor se hicieron sobre copias temporales en C:. **Queda pendiente para CASA** el recorrido `check_form.ps1` completo con la CSP activa: envío admitido, reintento y retiro contra PostgreSQL 17.12.

## 7. Pendiente y recomendación para E1

- **Decisiones de E1:** D-26 y el aprobador de CP-12, D-25, D-29 (preferencia preliminar: formulario propio con HTTPS), D-19 real (preferencia preliminar: código), PP-10, R-H6-3, RR-M11-2 y RR-M11-3, tamaño, cantón y PP-14. El máximo de dos publicaciones por campaña se mantiene.
- **Recomendaciones técnicas a partir de E0.2:**
  - **Tamaño:** fijar la meta de A′ en **400 respuestas válidas** en lugar de 300 y mantener 500 como máximo estricto. Es la mayor ganancia de utilidad observada.
  - **Cantón:** no recogerlo en R1 por minimización, porque no produce salidas. La comprobación final requiere una versión del instrumento sin V16, que necesita autorización.
  - **PP-14:** ratificar V03-AGG y revisar la agregación de T-02, T-03 y T-09c antes del depósito, porque el tamaño no las mejora.
- **Siguiente paso técnico tras E1:** el ADR nuevo de envío y retiro (R-H6-1, R-H6-3, RR-M11-2, RR-M11-3) y el recorrido de CASA indicado en §6.
