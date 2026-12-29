# ADR-0035: Apertura de R1 por el responsable y panel privado de investigación

- **Estado:** **Aceptado** por el responsable como decisión interna del proyecto (29-12-2026, 053-A). Implementado y verificado en perfiles desechables, en la rama `work/her-11-sri`. La apertura real depende del acta R1.
- **Fecha:** 2026-12-29.
- **Sustituye parcialmente:**
  - en las consecuencias de [ADR-0033](0033-perfil-de-datos-reales-puerta-b.md) («el procedimiento con dos personas y un acta») y en [R1-DOSSIER-048](../R1-DOSSIER-048.md) R-7, D-5 y CP-12, solo el requisito de que el operador y el aprobador sean **dos personas**;
  - en [R1-PUERTA-B-041 §4](../R1-PUERTA-B-041.md) y [R1-DOSSIER-048 §8](../R1-DOSSIER-048.md), el procedimiento de apertura, que pasa a [R1-OPENING](../R1-OPENING.md).
- **Se mantienen:** ADR-0021 §7.2 en la base (cada paso usa su propio rol y la base exige que el aprobador sea un rol distinto del actor), ADR-0026 (retiro y diario), ADR-0027, ADR-0030, ADR-0031 y ADR-0033 en todo lo demás, incluida D33-07: R1 se abre solo con el acta registrada. También ADR-0014: un recurso ajeno responde 404.

## Contexto

THEMIS lo lleva una sola persona, el investigador independiente responsable. El requisito de una segunda persona aprobadora (R-7) no puede cumplirse sin incorporar a alguien solo para firmar, y una firma sin revisión real no protege nada. Lo que sí protege es que la base se niegue a abrir sin el acta R1 registrada, que cada paso quede auditado con su rol y que la apertura exija un acto expreso.

El responsable también necesita seguir la campaña sin entrar a la base: cuántas respuestas llegan, cuánto falta para la meta, cómo se reparten, los retiros, los respaldos y el estado del servidor. `up.sh status` (040) da recuentos por SSH, pero no las distribuciones agregadas ni una exportación controlada.

## Decisión

1. **Apertura por el responsable (`up.sh open-r1`).**
   - El responsable tiene las dos contraseñas de rol (operador y aprobador), generadas en `research.env` del servidor.
   - Un solo comando ejecuta los cinco pasos de `real_campaign.py` en orden: `configure`, `authorize --act`, `request-opening`, `approve-opening` y `apply-opening`. Cada paso conecta con su único rol, igual que antes.
   - Exige escribir «ABRIR R1» tras mostrar la campaña, la versión y el acta. Si un paso falla, se reanuda desde ese paso.
   - La base no cambia: sigue negando la apertura sin el acta R1, sigue exigiendo que el aprobador sea un rol distinto del actor y conserva el evento `authorize_real_campaign`.
   - No hay migración científica.
2. **Panel privado (`themis.admin`, proceso propio).**
   - Es una segunda raíz de composición: nunca forma parte del proceso `api` compartido. Una prueba de arquitectura lo comprueba.
   - Se publica solo en `127.0.0.1:13270` del servidor y se usa por un túnel SSH. Caddy no lo enruta: responde 404 a `/admin`, como a toda ruta fuera de su lista.
   - **Identidad:** reutiliza la del dominio A (DIKE): argon2id, sesiones en el servidor con caducidad, bloqueo por intentos y auditoría. Añade el rol `research_admin` mediante la migración `0013_research_admin`, que no concede nada en las rutas de la API. Una cuenta sin ese rol se cierra al entrar.
   - **Protección de las peticiones:** HTML generado en el servidor, sin JavaScript, con CSP `default-src 'none'`. Las cookies son `SameSite=Strict`, limitadas a `/admin`, y se comprueban el origen y el token CSRF de la sesión en cada POST.
   - **Lectura (053-A):** usa el rol `research_monitor`, sin ningún privilegio sobre tablas, que solo ejecuta las cuatro funciones de agregados del esquema `monitor` (migración científica `r0011_panel_monitor`) y la comprobación del perfil. Es `NOINHERIT` y de solo lectura por omisión. Antes de nada comprueba el perfil del clúster.
   - **Red (053-A):** el panel solo está en redes internas: la base del dominio A por `admin-db` (la web pública no la comparte) y la base científica por `research-backend`. El reenviador `admin-gate` (imagen fijada de Caddy, sin archivo de configuración ni registro de acceso) es lo único que publica `127.0.0.1:13270`, y solo alcanza al panel.
   - **Contenido:** recuentos de la campaña, una distribución marginal por variable cada vez (provincia, actividad, tipo y actividad de la organización), organizaciones vinculadas, embudo, retiros pendientes y aplicados, respaldos (nombre, tamaño y fecha) y salud del servidor.
   - **Lo que nunca muestra:** respuestas, códigos, claves ni referencias `ORG-`.
   - **Serie diaria:** como las respuestas no guardan la hora, el panel registra cada día el total acumulado en su propia carpeta de estado. Es la única serie temporal y es diaria.
3. **Exportación científica controlada.**
   - Solo agregados, con supresión de las celdas menores de 10 y una supresión complementaria cuando una sola celda oculta se deduciría del total (R-13).
   - Cada exportación queda en la auditoría (`research.export`, objetivo `research`) y en la lista del panel con su SHA-256.
   - Los microdatos no salen por la web: solo por orden en el servidor, para el análisis sobre la instantánea congelada (MNE-09/10).
4. **Retiro.** El panel muestra el estado; la acción sigue siendo `up.sh withdraw` (ADR-0026), que el responsable puede programar a diario. El plazo público de retiro lo fija `up.sh close-r1` al cerrar la campaña: 30 días después del cierre (P-v1.0, D-4 provisional).

## Alternativas consideradas

- **Segunda persona aprobadora (R-7).** Se descarta: una sola persona dirige el estudio, y un aprobador sin revisión real solo añade una firma.
- **Panel en la API pública o detrás de Caddy con autenticación.** Se descarta: el panel quedaría expuesto a Internet y compartiría el proceso que atiende a participantes.
- **Leer con `research_backup`.** Se descartó en 053-A: ese rol lee todas las tablas (`pg_read_all_data`), y la protección quedaba solo en el código del panel.
- **Exportar microdatos desde el panel.** Se descarta: sacaría filas individuales por un navegador.

## Consecuencias

- La apertura ya no depende de una segunda persona. El responsable responde solo de ella: el acta R1 es su acto, y la confirmación y la auditoría lo registran.
- El dominio A pasa a `0013_research_admin`. `up.sh update` lo migra en el servidor del piloto, cuyo dominio A no guarda datos del estudio. **DEV y DEMO no se migran.**
- El panel tiene su propio contenedor (`deploy/pilot-s1/compose.admin.yaml`), con sistema de archivos de solo lectura, sin capacidades y con montajes de solo lectura de los respaldos y del diario. Se ejecuta como el usuario dueño de los respaldos para poder listarlos, nunca para leerlos.
- La base científica pasa a `r0011_panel_monitor` (sin cambios en las tablas). `up.sh` crea el rol `research_monitor` en un clúster anterior a 053 antes de migrarlo.

## Residuales

- **RR-053-1 y RR-053-2:** corregidos en 053-A (rol `research_monitor` y redes internas).
- **RR-053-4:** dentro de `research-backend`, la API comparte red con el panel. El panel exige su sesión, y la API no tiene ninguna ruta hacia él.
- **RR-053-3:** la serie diaria es aproximada si el panel estuvo detenido durante un día.

## Validación

[R1-OPENING §5](../R1-OPENING.md): `scripts/research/check_real_profile.ps1` en un perfil `real_check` desechable, con respuestas fabricadas. Comprueba la apertura con los cinco pasos y el acta, el panel (cuenta, acceso, agregados, exportación auditada y 404 en la web pública) y el rechazo de un volcado en otro perfil. A eso se suman las pruebas `test_research_admin.py` y `test_research_architecture.py` y la batería del dominio A con la migración `0013`.
