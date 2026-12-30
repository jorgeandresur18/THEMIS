# THEMIS 053: apertura de la recopilación real (R1)

**Estado (29-12-2026, 054):** **R1 abierto** con el [acta R1-ACTA-2026-01](R1-ACT-2026-01.md), aprobada por el responsable. Campaña `THM-CAMP-r1-bc4d5fc3`, `THM-INSTR-S1-v1.0`, hoja P-v1.0 con el aviso complementario LOPDP-1, plazo hasta el 22-02-2027 a las 23:59:59. Las condiciones jurídicas y éticas verificadas están en el acta §2; ninguna de X-1 a X-3 queda pendiente para recoger. El piloto sintético está detenido, con sus volúmenes y respaldos conservados aparte.

**Sustituye**, como lista de trabajo y procedimiento, a [R1-PUERTA-B-041 §4](R1-PUERTA-B-041.md), [R1-RESOLUTION-042 §7](R1-RESOLUTION-042.md) y [R1-DOSSIER-048 §6 a §8](R1-DOSSIER-048.md), que se conservan como fundamento. La auditoría de reidentificación (048 §1) y los criterios de publicación (048 §5) siguen vigentes. La decisión técnica es [ADR-0035](adr/0035-apertura-r1-por-el-responsable-y-panel-privado.md), aceptado en 053-A.

## 1. Qué quedó listo en 053

| Elemento | Estado |
|---|---|
| Versiones congeladas | `THM-INSTR-S1-v1.0`, `THM-DICT-S1-v1.0`, `THM-CONSENT-S1-v1.0` y `THM-CAT-DPA2026`: los ítems de S1 v0.4, sin cambios. Anclajes en [HERMES-RESEARCH-ANCHORS-REAL.json](HERMES-RESEARCH-ANCHORS-REAL.json). El gemelo de verificación pasa a `THM-CHECK-*-S1-v1.0` |
| Hoja de información | **P-v1.0**, sin marcadores pendientes. Huella `c4b8a26c…0fe4`, registrada en la web (`text-version.ts`) y en el consentimiento congelado. Correo del estudio: `themis@jorgeandres.dev` |
| Avisos públicos | Siguen el estado real de la campaña: «abierta» solo si la base abrió la campaña con una versión real; si no, «no recibe respuestas». El plazo de retiro aparece al cerrar (`close-r1`). El piloto sintético conserva su aviso propio (PILOTO-1, sin cambios) |
| Organización empleadora | Opcional, como en S1 v0.4. Solo se guarda la referencia `ORG-` si la persona la confirma |
| Separación de datos | Clúster, proyecto, secretos y respaldos propios del perfil real (ADR-0033). La base rechaza códigos y volcados de otro perfil |
| Observatorio | Sin cambios: solo datos oficiales abiertos. Nunca recibe microdatos ni referencias `ORG-` |
| Apertura | `up.sh open-r1`: los cinco pasos con sus dos roles, ambos del responsable, y el acta (ADR-0035 §1) |
| Panel privado | `themis.admin` en `127.0.0.1:13270`, por túnel SSH (ADR-0035 §2 y §3). Lee con `research_monitor` (solo funciones de agregados, `r0011`) desde redes internas, sin salida a Internet |

## 2. Condiciones externas que sí aplican

Para un investigador independiente, sin institución patrocinadora ni financiación. Las referencias normativas están **pendientes de verificación**: por eso se consultan (048 §3).

| # | Condición | ¿Bloquea abrir R1? | Situación |
|---|---|---|---|
| X-1 | **LOPDP:** base legal (consentimiento), información a la persona, derechos con un canal y un plazo, seguridad, y la transferencia internacional a Microsoft Azure en Estados Unidos | **Sí.** Es una obligación legal | Cubierta en la hoja P-v1.0 y en el diseño (048 §1). La **consulta jurídica** (V-02, 048 §3.4) la confirma; **recomendada** antes de abrir. Los plazos D-4 son provisionales: si V-02 los cambia, se necesita la hoja v1.1 |
| X-2 | Determinación ética (V-01) | **No verificado que sea obligatoria** para una encuesta social no clínica, anónima en la recogida y sin financiación | **Recomendada.** Decide el responsable. Si la pide, va antes de CP-10 |
| X-3 | CP-10 (comprensión de la hoja) y prerregistro (D-6) | No, salvo que el responsable lo decida | Internos y recomendados. Si CP-10 cambia un texto, se necesita la hoja v1.1 |
| X-4 | Licencias del INEC (V-03) | No | Solo bloquean la publicación de resultados |
| X-5 | Acta H11-PUB-042 | Cumplida para el piloto | **Firmada** el 28-12-2026 (049; verificado en 053-A). Su alcance es el piloto sintético: con R1, la publicación del catálogo necesita además la confirmación de V-02 (acta §6.5) |
| ~~X-6~~ | ~~Segunda persona aprobadora (R-7, D-5)~~ | **Eliminada** por ADR-0035 | - |

**Ya no son condiciones:** las aprobaciones internas duplicadas de 041, 042 y 048 (R-6, R-7 y la parte de R-10 que nombraba al aprobador). El acta R1 es un solo acto del responsable (§3, paso 2).

## 3. Procedimiento de apertura

1. **Código en el servidor:** llevar la rama `work/her-11-sri` (publicada en GitHub en 053-A) con `git pull` o por *bundle*.
2. **Acta R1** del responsable, con su código (por ejemplo, `R1-ACTA-2027-01`). Contiene: la versión `THM-INSTR-S1-v1.0`, la hoja P-v1.0 con su huella, la región (Azure, Estados Unidos), los plazos D-4, el canal de derechos (`themis@jorgeandres.dev`), la custodia de los secretos y la decisión sobre X-1 a X-3.
3. **Desplegar el perfil real** (no abre nada):
   ```sh
   sh deploy/pilot-s1/up.sh down    # piloto sintético, con su perfil
   export THEMIS_PILOT_PROFILE=real_r1 THEMIS_R1_ACT=<código> THEMIS_R1_INSTRUMENT=THM-INSTR-S1-v1.0
   sh deploy/pilot-s1/up.sh up
   ```
   Después, guardar sin conexión `RESEARCH_FORM_ORG_KEY`, `RESEARCH_FORM_CODE_SECRET` y `backup.pass` de `deploy/pilot-s1/.secrets-r1/`.
4. **Cuenta del panel:** `sh deploy/pilot-s1/up.sh admin-account 1` crea `research_admin-001@example.test`. Para fijar o renovar su contraseña: `up.sh admin-password 1`, que la muestra una sola vez en su terminal SSH y cierra las sesiones abiertas. Guárdela en un gestor de contraseñas.
5. **Abrir:** `sh deploy/pilot-s1/up.sh open-r1`. Muestra la campaña, la versión y el acta, y pide escribir «ABRIR R1». Si un paso falla, se corrige y se repite desde él: `up.sh open-r1 <paso>`.
6. **Comprobar sin responder:**
   - `up.sh check` y `up.sh status`;
   - el aviso «Recopilación abierta» y la hoja en `/research`, desde la computadora y el teléfono;
   - el panel: `ssh -L 13270:127.0.0.1:13270 <servidor>` y `http://127.0.0.1:13270/admin`;
   - programar en `cron` el respaldo diario, su copia fuera del servidor y `up.sh withdraw`.

   **Nunca se envían respuestas de prueba al clúster real.**
7. **Seguimiento:** el panel (progreso hacia 400 válidas, máximo 500, distribución, retiros, respaldos y salud), el saldo de Azure y el criterio de parada ante abuso (CP-06, CP-17).
8. **Cierre:** al llegar al límite o al plazo de 56 días, la base cierra la campaña.
   - `up.sh close-r1` publica el plazo de retiro: 30 días después del cierre.
   - Se aplican los retiros hasta ese día y se congela la instantánea para el análisis (MNE-09/10).
   - La publicación de resultados sigue los criterios de 048 §5.

## 4. Panel privado

- **Acceso:** solo por el túnel SSH. Caddy responde 404 a `/admin` y la web pública tampoco lo sirve.
- **Muestra:**
  - estado de la campaña;
  - respuestas recibidas (CNT-06) y válidas (las guardadas tras los retiros; el N válido definitivo se calcula en la instantánea);
  - progreso hacia 400;
  - recepción por día;
  - distribuciones por provincia, actividad, tipo y actividad de la organización;
  - organizaciones vinculadas;
  - embudo del cuestionario, retiros, respaldos y salud del servidor.
- **No muestra** respuestas, códigos, claves ni referencias `ORG-`, y no cruza dos variables.
- **Exportación:** CSV de agregados con las celdas menores de 10 suprimidas, auditado con su SHA-256. Los microdatos solo salen por orden en el servidor.

## 5. Verificación del procedimiento (29-12-2026)

En perfiles desechables `real_check`, con respuestas fabricadas, sin tocar DEV, DEMO ni el clúster real:
- `scripts/research/check_real_profile.ps1`: **0 fallos** en la segunda ejecución (repetido en 053-A con 0 fallos). Cubre:
  - las reglas de la base;
  - la apertura con los cinco pasos, rechazada sin el acta y aceptada con ella;
  - el canal A por HTTP sobre el gemelo v1.0;
  - el panel: cuenta, acceso, agregados, exportación auditada y 404 en la web pública;
  - AC-17 y AC-18, también en el contenedor del panel;
  - el rechazo de un volcado en otro perfil;
  - 053-A: el rol `research_monitor` (lee los agregados, no lee tablas, no escribe, rechaza variables fuera de la lista) y las redes del panel (sin salida a Internet, inalcanzable desde la web pública, publicado solo en 127.0.0.1 por `admin-gate`).

  La primera ejecución tuvo un fallo intermitente: la descarga de la instantánea H11 se cortó (`IncompleteRead`) en una ruta que 053 no modifica. No se repitió.
- `scripts/research/check_r1_opening.sh` (053-A): ensayo de extremo a extremo de `up.sh` con `THEMIS_PILOT_PROFILE=real_check`, solo en el ensayo local, sin enviar respuestas. **23 comprobaciones, 0 fallos**: `up` no abre; `open-r1` se cancela sin la confirmación exacta y abre con ella (acta registrada, roles distintos, versión congelada); `admin-account` y `admin-password` (la contraseña anterior deja de entrar); el panel por `admin-gate`; `open-r1` repetido y `close-r1` con la campaña abierta se rechazan; tras el plazo (ventana desplazada al pasado solo en el clúster desechable), `close-r1` fija el plazo de retiro en el cierre más 30 días, la página de retiro lo publica y la repetición es idempotente.

## 6. Pendientes

- **Del responsable:** reportar la información del acta §4 al Registro Nacional cuando la SPDP habilite el trámite (LOPDP, art. 51); guardar sin conexión los secretos de `.secrets-r1/` (acta §3).
- **Residuales de ADR-0035:** RR-053-3 y RR-053-4.
- **Siguen abiertos (048 §6.2 y §6.3):** los que solo bloquean la publicación.
