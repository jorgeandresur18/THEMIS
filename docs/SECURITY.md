# THEMIS: Seguridad y privacidad

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** [ERS v0.7](THEMIS-ERS-v0.7.md) RNF-01 a 03, RNF-13, RNF-14, RF-13; ADR-0004, 0009, 0014, 0017, 0020.

**PROMPT 020:** la [base interna de afiliación](DIKE-AFFILIATION-EVIDENCE.md) deniega lectura directa a la aplicación y a los roles de siembra. La habilitación local de los roles de aprobación y ejecución es separada y explícita. [OBS-02](ATHENA-ERS-v0.7-APPROVAL.md#2-observaciones-obligatorias-para-el-contrato-ejecutable) sigue exigiendo aprobar y probar espera acotada, cancelación, descarte de cuerpos, recuperación del árbitro y cierre conservador hasta la última salida controlada; el bloqueo actual de la API no acredita esa garantía.

**PROMPT 021:** el [registro interno](DIKE-VERSIONED-RULES.md) usa las sesiones y roles vigentes, sin conceder escritura directa de tablas al rol de aplicación ni privilegios adicionales sobre expedientes. Las transiciones administrativas fijan la huella del manifiesto y se auditan sin contenido probatorio.

**024-C.10 · dominio B (R0/S0):** el perfil científico desechable no publica puertos ni comparte red o volumen con A. Queda por verificar en PostgreSQL la separación de roles y los controles de acceso y registros. [V-03](HERMES-ADR-0022-ACCEPTANCE.md#decisiones-y-precisiones-de-024-c9) incluye el inflado de CNT-01/01c, CNT-02 a CNT-05, CNT-07, CNT-09, CNT-11/12 según el cierre, CNT-16 y CNT-17. Puede sesgar tasas descriptivas y las señales de duplicación. Los rechazos no cambian directamente `C_g`, pero la garantía no cubre admisiones fabricadas por la vía normal o efectos de carga sobre el plazo.

**024-C.12 · dominio B (R0/S0), verificado en PostgreSQL local:** la matriz rol × función y los privilegios de tabla son exactos y `PUBLIC` no tiene EXECUTE. Ningún rol de conexión puede crear `dblink` o `postgres_fdw`. Los clústeres científicos registran con `log_error_verbosity=terse` para que una violación de restricción no escriba filas ni claves (`DETAIL`); `scan_logs.py` lo comprueba. Riesgo residual de AC-10: `research_owner` puede crear extensiones *trusted*; se propone una comprobación en la compuerta ([registro](HERMES-HER-04-CASA-INTEGRATION.md#ac-10-precisión-documental-propuesta-sobre-plpgsql)).

**024-C.13:** la compuerta de arranque se niega a abrir si `pg_extension` difiere de `plpgsql` en `pg_catalog`. Limitaciones: solo comprueba en el arranque; no protege frente al superusuario de arranque; no cubre otras bases del clúster. Detalle en la [precisión AC-10](HERMES-AC-10-PLPGSQL-PRECISION.md). Las credenciales de cada dominio fallan la autenticación en el clúster del otro y cada clúster es inalcanzable desde la red del otro.

**024-C.15 · dominio B, implementación efectiva (sustituye lo pendiente de las entradas anteriores):**

- **Respaldos y diario.** El diario de retiro vive solo en el volumen externo `themis-research-lifecycle-data`; los volcados y sus manifiestos, solo en `themis-research-backup`.
  - Ninguno se monta en `research-db`, en el destino de restauración ni en servicios del dominio A. Los usan únicamente servicios auxiliares de una sola ejecución: sin red (salvo el cliente de respaldo hacia `research-db`), con raíz de solo lectura, sin capacidades y con `no-new-privileges`.
  - Compose nunca los crea ni los elimina (`archive.py init` se niega si ya existen) y sobreviven a `down -v` del perfil.
  - Si falta un volumen, el diario, el volcado o el manifiesto, la restauración falla cerrada sin tocar el destino; lo mismo si alguno está alterado.
- **Admisión.** El adaptador solo valida respuestas contra una versión que esté aprobada, figure en los anclajes con los que arrancó el proceso y cuya carga almacenada reproduzca la huella anclada. Cualquier otra versión llega a la base sin respuestas y se rechaza según la matriz.
- **Instrumento de prueba.** Un instrumento sintético de prueba solo es admisible con su definición y sus anclajes propios (`scripts/research/fixtures`), en el espacio `SYN-INSTR-x-`. No puede reemplazar ni solaparse con el inventario científico.

**024-C.16.1 a 024-C.17 · cierre de HER-04 para R0/S0 ([acta](HERMES-HER-04-CLOSURE.md)):**

- **Versiones no representables.** Una versión cuya estructura de saltos, territorio o selección múltiple no pueda representar el validador se rechaza de forma explícita, sin vuelta a S0 v0.2, en tres puntos: el resolvedor (CNT-09), el validador (RL-03) y el inventario de arranque, de modo que la compuerta no abre.
- **AC-10.** P-AC10-01 a P-AC10-03 se aceptan solo para R0/S0 y conservan sus riesgos residuales:
  - la comprobación solo se hace en el arranque;
  - `research_owner` puede crear extensiones *trusted* (T15);
  - no protege frente al superusuario de arranque;
  - no inspecciona otras bases del clúster.
- **Traslados a HER-06.** Los registros de aplicación (AC-18) y la separación de esquemas OpenAPI (V-05) quedan acreditados para R0/S0 en el [cierre de HER-06](HERMES-HER-06-CLOSURE.md). Siguen pendientes antes de R1 los riesgos R-H6-3 (marca de tiempo por envío en el registro de la API) y R-H6-4 (CSP en `/research` y búfer antiabuso), descritos en `RISK-REGISTER.md`. **024-F.1 E0.3 (R0/S0, rama `work/r1-preparation-e0`):** `/research` y `/research/retiro` envían una CSP con nonce por petición, solo con recursos propios y sin marcos ni plugins (`apps/web/lib/research-csp.ts`, `apps/web/proxy.ts`); se verificó la hidratación sin violaciones en Edge headless ([registro](R1-PREPARATION-E0-RECORD.md#6-verificación)). Siguen pendientes el búfer antiabuso, `upgrade-insecure-requests` y HSTS con el despliegue HTTPS (D-29), y R-H6-3.

**024-D.6 · HER-05 en curso (R0/S0; [ADR-0023](adr/0023-importacion-atomica-lotes-canal-c.md) Propuesto; [registro](HERMES-HER-05-IMPLEMENTATION.md)):**

> **Actualización 024-D.11:** ADR-0023 fue aceptado para R0/S0 en 024-D.7, y HER-05 está cerrado técnicamente para R0/S0 ([acta](HERMES-HER-05-CLOSURE.md)). Los controles de esta sección se verificaron en PostgreSQL 17.12. `transaction_timeout` (120 s) se aplica por la configuración del rol `research_importer` y no con `SET LOCAL`, según la precisión OC-04 del acta §5.

- **Rol `research_importer`.**
  - `LOGIN NOINHERIT`, sin pertenencias.
  - Solo `EXECUTE` sobre `batch_status`, `batch_capacity` y `admit_batch`, y `SELECT` sobre `instrument.approved_versions`.
  - `CONNECT` solo en la base de prueba, y límites de bloqueo, sentencia y transacción.
  - Credencial solo en el comando local de importación, nunca en `api` ni en `web`.
  - `research_app` no ejecuta funciones de lotes.
- **Minimización.** No se conserva nada de los lotes rechazados. Los errores dan regla, fila y ordinal de columna, nunca valores ni nombres de columnas no admitidas. El CSV no se abre si prevalece el cierre, y los valores no se interpretan si el lote no cabe.
- **Bitácora.** Un evento por decisión contabilizada de lote, sin huellas, K02, consentimientos, valores ni recuentos.
- **Riesgos residuales declarados.**
  - Correlación de las filas de un lote por `xmin`, orden físico y hora del evento, para los roles con lectura directa de las tablas.
  - La base no valida los valores de las respuestas ni que la huella recibida sea la del archivo: depende de `intake` y del confinamiento de la credencial.
  - Inflado de CNT-07, CNT-13, CNT-19 y CNT-20.
- **Respaldos.** El manifiesto de respaldo exige su revisión de esquema antes de restaurar (N23-08).

> **MNE-09 (024-E.3; cerrado técnicamente para R0/S0 en 024-E.6, [acta](MNEMOSYNE-MNE-09-CLOSURE.md); [ADR-0024](adr/0024-analisis-descriptivo-instantaneas-supresion.md) *Aceptado* solo para R0/S0):**
> - **Rol `research_analyst`:** solo `USAGE` sobre `snapshot` y `SELECT` sobre `snapshots`, `versions`, `rows` y `counters`; sin acceso a `salts`, `corpus`, `admission`, `ops` ni `audit`. Solo lectura por defecto, `statement_timeout` 60 s e `idle_in_transaction_session_timeout` 30 s.
> - **Congelamiento:** `snapshot.freeze` es `SECURITY DEFINER`, solo para `research_operator`. Escribe las filas en el orden de la clave con sal, así que su orden físico (`ctid`, visible para el analista) no revela el de llegada (024-E.4 DB-1).
> - **Sal:** sin concesiones explícitas. La leen `research_owner` y `research_migrator`, el superusuario de arranque y `research_backup` (`pg_read_all_data`), todos con lectura previa de `corpus` (DB-2).
> - **Salidas:** solo agregados con supresión §15.2 (k = 10, auditoría lineal exacta con identidades por definición e invariantes de contadores, más un verificador independiente), escritas sin sobrescribir y sin dejar salidas parciales. Solo los ceros por definición demostrados a partir de las reglas del instrumento quedan exentos de la auditoría; ante cualquier otra celda fijada por las relaciones no se publica nada (024-E.6). Riesgos residuales declarados en cada salida: divulgación por intervalos, relaciones no registradas, atributos (PA-23) y publicaciones sucesivas. Desviación provisional DV-M09-01: N_val no se declara (RB-17, solo R0/S0; MNE-10).

> **MNE-10 (024-E.7; cerrado técnicamente para R0/S0 en 024-E.8, [acta](MNEMOSYNE-MNE-10-CLOSURE.md); [ADR-0025](adr/0025-reconstruccion-intervalos-publicaciones-sucesivas.md) *Aceptado* solo para R0/S0. Antes de R1: registro fiable de publicaciones, LIM-M10-2):** identidades completas entre recuentos; los ceros estructurales se publican como constantes; N_val se declara o no se publica nada; cada celda suprimida menor que k tiene un certificado INT-1 de anchura al menos k; grupos homogéneos protegidos (ATR-1); las publicaciones previas de la campaña se auditan junto con la nueva y toda instantánea de la campaña debe declararse. La auditoría tiene un presupuesto de trabajo determinista: si se agota, no se publica nada. La evaluación PA-23 es interna y nunca se publica. Riesgo residual: cotas no lineales, recuentos nunca mostrados menores que k sin INT-1, publicaciones no declaradas o de otras campañas.

> **MNE-11 (024-E.9; cerrado técnicamente para R0/S0 en 024-E.10.8, [acta](MNEMOSYNE-MNE-11-CLOSURE.md); [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) *Aceptado* solo para R0/S0):**
> - **Código:** 128 bits de `secrets` más un grupo de control de 16 bits. Solo su SHA-256 llega a la base, y desaparece con la respuesta. Se muestra una vez y nunca se registra ni se guarda en el navegador.
> - **Solicitud:** respuesta uniforme (`received`) exista o no el código. Límite global de 100 solicitudes fallidas por hora, sin identificar personas: al superarlo, toda solicitud responde `throttled` antes de buscar el código. Una huella ya registrada no puede guardar otra respuesta.
> - **Aplicación:** solo `research_operator`, con el diario del dominio B (intención sincronizada antes de borrar, cadena verificada, reconciliación idempotente y fallo cerrado ante un desacuerdo entre base y diario). El congelamiento se niega con retiros pendientes. Las instantáneas ya congeladas no cambian (D-19, RB-21).
> - **Publicaciones:** registro inmutable. Solo se registra lo reproducido byte a byte y auditado con todas las publicaciones previas, incluidos los grupos retirados y añadidos entre ellas. **Como máximo dos publicaciones por campaña** (D11-10), en el motor, los comandos y la base (`CHECK` y bloqueo de campaña).
>
> Riesgos residuales antes de R1:
> - copias no agregadas de respuestas retiradas en instantáneas anteriores (RR-M11-1);
> - bloqueo temporal por el límite global (RR-M11-2);
> - código no recuperable (RR-M11-3);
> - canal y plazo de retiro sin aprobación jurídica (RR-M11-4);
> - INT-1 lineal, sin modelar respuestas completas (RR-M11-5);
> - tres o más publicaciones sin habilitar (RR-M11-6, B-1; LIM-M10-1);
> - la base confía en el comando `publish` (RR-M11-7) y TRUNCATE queda fuera de los disparadores (RR-M11-8).

> Los valores concretos (parámetros de hash, duraciones, límites) son **propuestas** que se verificarán en ATLAS contra la documentación vigente de las bibliotecas elegidas y las guías de referencia. Este documento no afirma conformidad con ninguna norma.

---

## 1. Activos y clasificación

| Activo | Clase | Impacto si se compromete |
|---|---|---|
| Expedientes, evaluaciones e informes | C3, sensible laboral | Alto: exposición de la situación laboral y económica de una persona |
| Cuentas (correo, hash de contraseña, sesiones) | C2, personal | Alto |
| Bitácora de auditoría | C1, interno | Medio: integridad de la trazabilidad |
| Catálogo de reglas y revisiones | C1 | Medio: alteración de resultados |
| Directorio sintético | C0 | Bajo; riesgo reputacional si se confunde con datos reales |
| Secretos de configuración | Secreto | Alto |

## 2. Modelo de amenazas (STRIDE resumido)

| Amenaza | Ejemplo | Controles |
|---|---|---|
| Suplantación | Fuerza bruta de credenciales; robo de sesión | argon2id; limitación de intentos; cookie HttpOnly/SameSite; rotación de sesión al iniciar sesión; revocación |
| Manipulación | Alteración de evaluaciones o reglas; CSRF | Evaluaciones inmutables (trigger); hash de la lógica de reglas; token CSRF y comprobación de `Origin`; separación de funciones |
| Repudio | Negar una activación de regla o una importación | Bitácora de solo inserción con actor, acción, objetivo y `request_id` |
| Divulgación | IDOR entre expedientes; filtrado por logs; enumeración | Repositorios con ámbito de propietario; 404 ante recursos ajenos; RLS antes de la Puerta B; logs con lista blanca; `no-store` |
| Denegación de servicio | Búsquedas costosas; CSV enorme | `q` ≥ 3 caracteres; `page_size` ≤ 50; límite de tamaño de archivo; tiempo máximo de sentencia en BD |
| Elevación de privilegios | Trabajador accede a rutas administrativas | RBAC en servidor; matriz de autorización automatizada; sin endpoint de asignación de roles en 0.1 |
| Inyección | SQL, HTML en informes, CSV injection | ORM con parámetros; Jinja2 con autoescape; los valores exportables que empiezan por `= + - @` se neutralizan |
| Uso indebido | Usar THEMIS para señalar empresas o personas | Sin rankings ni listas; directorio sintético; avisos; sin exportación masiva |

## 3. Autenticación (ADR-0004, APROBADA)

| Aspecto | Diseño |
|---|---|
| Alta | El emisor local genera identidad reservada, contraseña de prueba y token aleatorio; solo conserva hashes. Bloquear y consumir la invitación y crear la cuenta en una transacción. No registrar ni enviar secretos a servicios externos. |
| Contraseñas | DIK-01 usa `argon2-cffi` 25.1.0, Argon2id (19 MiB, 2 iteraciones, paralelismo 1). La consola genera 24 bytes aleatorios para cada contraseña de prueba; no se aceptan contraseñas elegidas. |
| Sesión | Token opaco aleatorio de 256 bits generado con `secrets`; en BD solo su hash; expiración por inactividad (propuesta: 30 min) y absoluta (propuesta: 12 h); rotación al iniciar sesión y revocación al reemitir credenciales |
| Cookie | `HttpOnly` para sesión, `SameSite=Lax`, `Path=/` y host-only. Nombres distintos para dev/demo porque el puerto no aísla cookies. HTTP solo loopback; HTTPS y `Secure` quedan sujetos a la Puerta B. |
| CSRF | Login/aceptación: exigir JSON y `Origin` exacto confiable, incluso antes de tener sesión. Emitir en cookie legible un token CSRF aleatorio vinculado a la sesión; verificar `X-CSRF-Token` contra su hash en sesión y validar `Origin` en mutaciones autenticadas. Rotarlo con la sesión, retirar ambas cookies al cerrar y rechazar solicitudes sin origen, cruzadas o con token de otra sesión. |
| Limitación de intentos | Ventanas de 15 min en PostgreSQL: 5 intentos por identidad normalizada del catálogo o para el grupo desconocido, y 120 en total por instancia. Incremento atómico, rechazo `429` con `Retry-After`; no almacenar IP ni hash de correo libre. |
| Mensajes | Error de login genérico; no revela si el correo existe |
| Cierre de sesión | Revoca la sesión en el servidor |

## 4. Autorización

1. **RBAC** con roles `worker`, `data_admin`, `legal_reviewer`, `rules_admin`, `auditor` y `researcher` (reservado). Las comprobaciones se hacen en el servidor, como dependencia de FastAPI por ruta.
2. **Propiedad:** los repositorios de `casework` y `evaluation` exigen `owner_id`, filtran casos eliminados y comprueban que cada hijo pertenezca al caso de la ruta. Requerir también `worker` para expedientes; los roles administrativos no dan acceso a expedientes de terceros. Política por método y ruta en API-SPEC.
3. **Respuesta ante recurso ajeno:** 404 (ADR-0014).
4. **Separación de funciones:** quien revisa una versión de regla no puede activarla como `validated`; `data_admin` no accede a expedientes; `auditor` no lee contenido de expedientes.
5. **Asignación de roles:** solo mediante un comando local, auditado. Sin endpoint en 0.1.
6. **Matriz automatizada:** prueba que recorre todas las rutas y valida el comportamiento esperado para anónimo, otro usuario y rol incorrecto (TEST-PLAN §3.5).

## 5. Seguridad a nivel de fila (ADR-0017, APROBADA por D-05)

| Etapa | Acción |
|---|---|
| 0.1 | ATLAS distingue roles de migración y aplicación; DIKE añade permisos mínimos y contexto transaccional al introducir datos de propietario. La API aplica rol y propiedad; no depende de RLS para 0.1. Las políticas se preparan y prueban en DIKE sobre sus tablas, no en la migración base de ATLAS. |
| Antes de la Puerta B | `ENABLE` + `FORCE ROW LEVEL SECURITY` en tablas de propietario; PA-15 prueba lectura y escritura, tablas hijas, contexto ausente, conexiones reutilizadas y rol real sin `BYPASSRLS`. |

En expedientes la sesión fija `app.user_id` con alcance de transacción; el repositorio exige propietario y `deleted_at IS NULL` en todas las consultas y escrituras de un caso existente. Las mutaciones también exigen origen y CSRF. `0005_synthetic_cases` prepara una política con `USING` y `WITH CHECK`; `themis_app` no es el propietario, no puede cambiar `owner_id` ni `deleted_at`, ni ejecutar `DELETE`. En pruebas desechables se ejercitan RLS desactivado y `ENABLE` + `FORCE`, incluida la reutilización de la misma conexión tras `COMMIT` y `ROLLBACK`. El contexto viaja desde la sesión validada; no se toma de parámetros del cliente.

Los períodos de trabajo y afiliación heredan el ámbito del expediente. La aplicación solo puede leer e insertar revisiones; no puede modificar ni borrar filas previas. Se registra `case.read` para consultas y `case.update` para altas, rectificaciones y retiros, con el expediente como objetivo en operaciones autorizadas y correlación por `request_id`. La auditoría no almacena el contenido de las revisiones.

## 6. Privacidad por diseño

- **Minimización:** no se recogen nombre, cédula, teléfono, dirección, IP ni agente de usuario. Solo el correo para la cuenta.
- **Finalidad:** diagnóstico privado del propio usuario; sin reutilización para investigación (RB-12).
- **Solo datos sintéticos en 0.1:** `dataset_kind = synthetic` por restricción de BD; directorio `SYN`.
- **Derechos:** acceso (GET de los propios recursos), rectificación (PATCH), eliminación (DELETE de caso o cuenta) y exportación (informe HTML).
- **Aviso de privacidad:** borrador en ZEUS; requiere revisión jurídica antes de la Puerta B.
- **Personas naturales:** excluidas del directorio (D-07).

## 7. Registro y auditoría

**Logs de aplicación:** JSON con `timestamp`, `level`, `request_id`, `route` (plantilla, no la URL con identificadores de consulta), `status`, `duration_ms` y `user_id` (UUID). **Prohibido** registrar cuerpos de petición o respuesta, importes, correos, nombres, tokens, cookies o cabeceras de autenticación. Hay una prueba automatizada que busca patrones prohibidos en los logs generados por la suite.

**Catálogo de acciones auditadas (RF-13):**
- `auth.login`, `auth.logout`, `auth.credential_reissue`, `auth.invitation_accept`
- `user.role_grant`, `user.role_revoke`, `user.delete`
- `source.create`, `source.license_change`, `import.dry_run`, `import.commit`, `import.reject`

HER-01/HER-02 comprueban `data_admin` en el servidor, y origen y CSRF para mutaciones. La ruta multipart limita el cuerpo y no persiste el archivo ni su nombre. La publicación es transaccional mediante `atlas.hermes_publish`: verifica identidad de la transacción, rol activo, revisión y pertenencia de las posiciones al catálogo; el rol de conexión no recibe escritura directa sobre las sociedades ni sus publicaciones. El límite de confianza es la API local y su rol de conexión, que establece el contexto de sesión; el parámetro de sesión por sí solo no constituye aislamiento frente a una conexión SQL comprometida.
- `rule.sync`, `rule.review`, `rule.activate`, `rule.retire`
- `case.create`, `case.read`, `case.update`, `case.delete`, `case.purge`, `account.purge`.
- `obligation.create`, `obligation.read`, `obligation.update`, `obligation.delete`, `payment.create`, `payment.read`, `payment.update`, `payment.void`, `allocation.replace`.
- `audit.read`
- `backup.restore`, `tombstones.reapply`

El campo `metadata` admite solo claves de una lista blanca por acción. Cada operación privilegiada tiene resultado auditable, incluso si se deniega o falla. El éxito de una escritura y su evento se confirman juntos en la misma transacción; registrar fallos fuera de la transacción revertida. No devolver éxito si no se pudo registrar un cambio privilegiado. Sanitizar también proxy, errores de validación y trazas; no guardar URL con consultas ni valores inválidos.

## 8. Secretos y configuración
- Secretos solo en variables de entorno; `.env` en `.gitignore`; `.env.example` sin valores reales.
- gitleaks (o equivalente) en CI y como gancho previo al commit.
- Sin credenciales gubernamentales ni de terceros (RNF-02).
- Credenciales de BD distintas para migraciones y para la aplicación.

## 9. Cabeceras y transporte
- En la web y el informe: `Content-Security-Policy` restrictiva (el informe no tiene scripts), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY` o `frame-ancestors 'none'`, `Permissions-Policy` mínima.
- CORS desactivado (mismo origen mediante proxy).
- Demo y desarrollo exponen solo el puerto web en loopback; API y BD en red interna, sin puertos de host. Validar `Host` y `Origin` efectivos contra configuración del perfil; no confiar en cabeceras reenviadas de clientes. Browser, proxy y SSR no almacenan respuestas privadas (`no-store`, sin prerender/caché de rutas privadas).
- HTTPS y HSTS obligatorios en cualquier despliegue no local (Puerta B).
- **Panel privado de investigación (053, ADR-0035; 058, [ADR-0037](adr/0037-panel-privado-por-secciones-y-script-propio.md) propuesto):** solo por túnel SSH en `127.0.0.1:13270`; `TrustedHost` limitado a `127.0.0.1` y `localhost`; `Origin` estricto y token CSRF por sesión en todo POST; cookies `HttpOnly`, `SameSite=Strict`, con ruta `/admin`; `Cache-Control: no-store`; `Referrer-Policy: same-origin` (con `no-referrer`, los navegadores envían `Origin: null` en sus propios formularios, 053-C); sin registro de accesos. Desde 058, la política es `default-src 'none'; style-src 'self'; script-src 'self'; font-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`: un único script propio de mejora progresiva (`/admin/static/panel.js`, sin red ni cookies) y las fuentes Outfit, de una lista cerrada de archivos estáticos. Sin estilos ni scripts en línea ni recursos externos; las pruebas lo comprueban en cada página. Cada sección exige sesión y rol `research_admin` y queda auditada como `research.panel_read`. Desde 059, «Organizaciones vinculadas» y la tarjeta «Organización vinculada» de los microdatos no leen `organisation_ref` ni usan `RESEARCH_FORM_ORG_KEY` (ADR-0031 D31-05, ADR-0036, R-14): el panel no puede mostrar el nombre, el RUC ni la ficha de ninguna organización, y las pruebas comprueban que ninguna página contiene un número de 13 cifras ni un enlace al directorio.

## 10. Eliminación, purga y respaldos (ADR-0020, provisional)

| Paso | Momento | Efecto |
|---|---|---|
| Eliminación | Desde la confirmación | Bloqueo de acceso; registro independiente duradero desde la solicitud, reconciliable ante fallo parcial; revocar sesiones si es baja de cuenta. |
| Purga | Dentro de 30 días (provisional) | Borrar dependientes, resultados, instantáneas e informes. El registro independiente no contiene el contenido eliminado. |
| Respaldos | Hasta 30 días desde creación (provisional) | Última copia que contenga un dato eliminado caduca como máximo 60 días desde la eliminación. No incluye informes ya descargados. |
| Restauración | Antes de reabrir | Restaurar en aislamiento, verificar el registro, reaplicar eliminaciones e invalidar todas las sesiones e invitaciones recuperadas. No abrir si el registro es incompleto. |

El [procedimiento DIK-12](DATA-LIFECYCLE.md) usa un volumen independiente y un punto de control de PostgreSQL. El rol web solo puede confirmar su baja o la de un expediente propio mediante una función restringida. El operador local ejecuta la purga, coteja el respaldo y mantiene el perfil cerrado durante la restauración.
| Fuera de control | — | Informes HTML ya descargados por el usuario; se informa en el aviso |

En 0.1 los respaldos son locales y solo contienen datos sintéticos. La política requiere validación jurídica (retenciones obligatorias) antes de la Puerta B.

## 11. Gestión de vulnerabilidades
- `pip-audit` y `pnpm audit`/`npm audit` en CI; actualizaciones de dependencias mediante PR revisado.
- Versiones fijadas con archivos de bloqueo.
- Defectos de seguridad críticos bloquean la integración.

## 12. Respuesta a incidentes (mínima para 0.1)
1. Contener: revocar sesiones y rotar secretos.
2. Evaluar el alcance con la bitácora.
3. Registrar el incidente.
4. Antes de la Puerta B: protocolo completo con notificación conforme a la LOPDP (requiere revisión jurídica).

## 13. Lista de comprobación de seguridad para la Puerta B
- [ ] RLS activo y PA-15 aprobada.
- [ ] HTTPS/HSTS, cookies `__Host-`.
- [ ] Revisión jurídica de privacidad, aviso y bases de tratamiento.
- [ ] Purga y restauración probadas (PA-13); RPO/RTO definidos.
- [ ] Protocolo de incidentes aprobado.
- [ ] Pruebas de seguridad (dinámicas y manuales) sin hallazgos críticos.
- [ ] Inventario de datos y registro de actividades de tratamiento.
- [ ] Cifrado en reposo de volúmenes y respaldos, gestión de claves y prueba documentada de recuperación; la demo sintética local no acredita este control.
