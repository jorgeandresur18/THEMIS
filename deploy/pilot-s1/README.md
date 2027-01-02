# Despliegue del piloto S1, THEMIS RC1 (procedimiento único)

ADR-0030 (028), ADR-0031 (029) y [ADR-0032](../../docs/adr/0032-instrumento-s1-v03-rc1.md) (030). Registro: [`docs/PILOT-030-RC1.md`](../../docs/PILOT-030-RC1.md).

**Qué despliega:** la portada pública (`/`, 032), el canal A del formulario (`/research`, con el retiro en `/research/retiro`) con una campaña **sintética** `SYN-INSTR-S1-v0.4` (035). Esa campaña fija el directorio nacional de organizaciones `H11-UED-SEL-1.0.0`. Funciona en un solo servidor, con la web Next.js, la API FastAPI, PostgreSQL 17 (dominio A y clúster científico separados) y Caddy con HTTPS automático.

**Qué no hace:**
- no recopila respuestas reales: el perfil es `synthetic_test`, con la base `themis_research_test` y códigos `SYN`, y el código rechaza datos reales;
- no expone el dominio A, `/access`, `/directory`, `/workspace`, el prototipo ni PostgreSQL. Lo impiden dos barreras: la lista de rutas de Caddy y el perfil público de la web (`THEMIS_PUBLIC_PROFILE=pilot`, solo en este despliegue), que responde 404 a esos módulos y no los enlaza desde la portada. En DEV, DEMO y las pruebas locales siguen disponibles.

**Estado:** preparado y **no desplegado**. El perfil está **deshabilitado por omisión** y separado de DEV, DEMO y las pruebas desechables: tiene proyectos propios (`themis-research-pilot`, `themis-pilot-a`), la etiqueta `pilot` y los secretos en `deploy/pilot-s1/.secrets/`. Para usarlo hacen falta:
1. la decisión B-1 y la autorización para contratar el servidor y el dominio;
2. el acta de publicación del catálogo (`THEMIS_H11_PUBLICATION_ACT`);
3. `THEMIS_PILOT_ENABLE=yes`.

**040:** proveedor elegido, coste, ensayo local completo, tres estados de operación y guía de los pasos del responsable en [`docs/PILOT-040-DEPLOYMENT.md`](../../docs/PILOT-040-DEPLOYMENT.md). Para ensayar este mismo procedimiento en el equipo del responsable, sin tocar el piloto: `THEMIS_PILOT_REHEARSAL=local` y `THEMIS_DEMO_DOMAIN=localhost` (proyectos `themis-*-rehearsal*`, secretos y respaldos en `deploy/pilot-s1/.rehearsal/`, Caddy solo en 127.0.0.1 con certificado interno y sin el requisito de journald).

## 1. Requisitos

- **Servidor:** 2 vCPU y 4 GB, con Docker Engine y Compose v2.24 o posterior (`!reset` y `!override`).
- **Dominio:** registro A (y AAAA, si hay IPv6) hacia el servidor.
- **Cortafuegos:** solo 22 (SSH con clave), 80 y 443.
- **Registros técnicos (037, P10-10):** Docker con el controlador `journald`, sin copia por tamaño, y journald con retención de 30 días (`daemon.json` y `journald-themis-30d.conf`, §8 paso 5). `up.sh up` y `update` se detienen si falta. Los registros no contienen respuestas, claves ni importes (AC-18), y Caddy no guarda registro de acceso.
- **`gpg`** para cifrar los respaldos. La instalación oficial de Docker en Ubuntu ya lo necesita.
- **Carpeta de custodia**, fuera del repositorio y en solo lectura (por ejemplo, `/srv/h11/`). Se copia por un canal privado, **nunca** por GitHub, Drive ni OneDrive. `up.sh` comprueba cada huella y se detiene si alguna no coincide:

| Archivo | SHA-256 |
|---|---|
| `H11-UED-SEL-1.0.0.json` | `a28c224d489c0a2f89fd213f03c44f447f528f245a578cf3232bf735d581e4ee` |
| `SYN-CAT-DPA2026.json` | `64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c` |
| `SYN-CAT-CIUO08.json` | `240b3709aae36fca08689058f3ac2a241a26f6b61be23db7e501fc7073731eb1` |
| `SYN-MAP-DPA2026.json` (opcional: sin él solo queda la búsqueda por nombre) | `c8aa50b6406c54f6f2e618e3136a00ff842bf950e45d08d01aa29e1675d753c0` |

## 2. Primer despliegue

```sh
git clone --branch work/her-11-sri https://github.com/jorgeandresur18/THEMIS.git && cd THEMIS
export THEMIS_PILOT_ENABLE=yes
export THEMIS_DEMO_DOMAIN=piloto.ejemplo.ec
export THEMIS_H11_SERVE_DIR=/srv/h11
export THEMIS_H11_ACT=H11-CAMP-045                 # uso de H11 en la campaña (ADR-0030), fijado en 046
export THEMIS_H11_PUBLICATION_ACT=<H11-PUB-042, solo tras la firma>   # sin ella, up.sh se detiene
sh deploy/pilot-s1/up.sh up
```

El digest de `caddy:2-alpine` está fijado en `compose.caddy.yaml` (PIL-08, 040). Se actualiza a propósito, nunca descargando la etiqueta.

La primera ejecución:
- genera los secretos en `deploy/pilot-s1/.secrets/`, con permisos 600 y fuera de Git;
- construye las imágenes;
- migra el clúster científico hasta `r0009_organisation_ref` y lo aprovisiona;
- genera la frase de cifrado de los respaldos (`.secrets/backup.pass`);
- abre la campaña S1 v0.4 con el pin;
- levanta la pila con Caddy.

`RESEARCH_FORM_ORG_KEY` (la clave de la referencia empresarial) no debe copiarse a la web ni a los respaldos.

## 3. Comprobación

```sh
sh deploy/pilot-s1/up.sh check
```

Muestra el estado de cada contenedor y los códigos HTTP. Valores esperados:

| Ruta | Código |
|---|---|
| `/`, `/research`, `/research/retiro`, los dos archivos de `/research-catalog/` y la instantánea H11 | 200 |
| `/workspace`, `/workspace/cases`, `/access`, `/directory`, `/directory/SYN-ORG-0001`, `/research-prototype`, `/api/v1/health`, `/api/v1/auth/login`, `/docs`, `/openapi.json` y `/research-catalog/x.json` | 404 |
| `http://` (redirección a HTTPS) | 308 |

También debe dar 0 líneas de registro de acceso en Caddy, 0 líneas con IP, ruta o cabeceras, 0 variables `RESEARCH_*` o `DB_*` en la web y 0 secretos en los archivos del navegador (040).

**Estado privado (040):** `sh deploy/pilot-s1/up.sh status`, solo por SSH. Muestra la campaña, los contadores agregados, las respuestas y los retiros pendientes, la salud y el consumo; nunca respuestas, códigos ni claves ([PILOT-040](../../docs/PILOT-040-DEPLOYMENT.md) §6).

Después, haga un recorrido completo en un teléfono hasta el código de retiro y la solicitud de retiro, solo con respuestas sintéticas.

## 4. Actualización

```sh
git pull --ff-only        # solo la rama revisada
sh deploy/pilot-s1/up.sh update
```

`update` reconstruye las imágenes, aplica las migraciones pendientes y reinicia, conservando los volúmenes, los secretos y la campaña. Una campaña conserva su instrumento: un piloto abierto con S1 v0.2 no pasa en silencio a v0.3. Para servir v0.3 hace falta una campaña nueva (destruir y volver a desplegar, §6).

## 5. Respaldo y recuperación

- **Respaldo cifrado (037):** `sh deploy/pilot-s1/up.sh backup`. Hace un volcado lógico del clúster científico con el rol `research_backup` y lo cifra al vuelo con `gpg` (AES-256 simétrico, con comprobación de integridad) en `deploy/pilot-s1/backups/research-<fecha>.dump.gpg`, con su SHA-256. El volcado en claro nunca se escribe en disco, y si `pg_dump` falla no queda ningún archivo. El `.gpg` puede copiarse fuera del servidor.
  - El dominio A no guarda nada del piloto.
  - Los secretos **no** se incluyen. Guarde aparte y sin conexión `RESEARCH_FORM_CODE_SECRET` (los códigos de retiro dependen de él) y `.secrets/backup.pass` (sin ella no se puede restaurar ningún respaldo). `RESEARCH_FORM_ORG_KEY` nunca va a los respaldos.
  - **Diario de retiro (042-A, C-08).** Justo después del volcado, `backup` guarda una copia cifrada del diario de retiro, `journal-<fecha>.jsonl.gpg`, con su SHA-256. El diario está en el volumen `themis-research-pilot-lifecycle`, fuera de la base, y solo contiene la secuencia, la huella encadenada, el entorno y el SHA-256 de la clave de la respuesta (K01): ni respuestas, ni códigos, ni datos personales. **Copie siempre fuera del servidor los dos `.gpg`**, el volcado y el diario más reciente.
- **Comprobar un respaldo:** `sh deploy/pilot-s1/up.sh restore-check <archivo.dump.gpg>`. Comprueba la huella, lo descifra y lo restaura en un PostgreSQL 17 desechable sin red, nunca en el piloto, e imprime solo recuentos. Con una frase incorrecta o un archivo alterado, se detiene.
- **Recuperación completa** (040, ensayada en local; pendiente en el servidor), tras perder el volumen científico o el servidor:
  1. en un servidor nuevo, clonar la rama y restaurar en `deploy/pilot-s1/.secrets/` los secretos originales guardados sin conexión (con permisos 600);
  2. `up.sh down` y, solo si el volumen científico está dañado, retirarlo (`docker volume rm themis-research-pilot_research-db-data`);
  3. `up.sh restore <volcado.dump.gpg> <diario.jsonl.gpg>` (042-A): **sin la copia del diario no restaura**. Se niega si el volumen científico existe. Por orden:
     - comprueba la huella y la frase de los dos archivos, descifrándolos enteros antes de tocar la base;
     - si el volumen del diario sigue en el servidor, la copia debe ser un prefijo exacto de él y se usa el del servidor, que puede tener retiros más recientes; si no existe, lo crea a partir de la copia;
     - verifica la cadena del diario y su entorno; ante cualquier alteración, se detiene sin tocar la base;
     - restaura el volcado y, en una sola transacción, vuelve a borrar todas las respuestas retiradas según el diario, aunque el volcado sea anterior al retiro;
     - mientras no termina, deja la marca `.secrets/.reconcile-pending`, que impide `up`, `update` y `withdraw`; solo la borra si la reconciliación termina bien;
  4. `up.sh update`, que aplica las migraciones pendientes y levanta todo con la misma campaña;
  5. `up.sh check` y `up.sh status`.
- **Programación y copia fuera del servidor:** [PILOT-040](../../docs/PILOT-040-DEPLOYMENT.md) §6. **R1 (054):** `cron` en UTC, a las 03:00 `up.sh withdraw` y a las 03:15 `up.sh backup` (22:00 y 22:15 en Guayaquil, antes del apagado de las 23:00), con la conservación de 30 días en `backups-r1/`. En el equipo del responsable, la tarea de Windows «THEMIS copia de respaldos» (22:40, y al encender si no se ejecutó) corre `pull-backups.ps1`, que descarga los respaldos nuevos de `backups/` y `backups-r1/` y comprueba su SHA-256. Desde 056 el script devuelve un error si el servidor no responde o una huella no coincide. La tarea reintenta cada 30 minutos, hasta 24 veces y también con batería, de modo que una copia perdida se completa después del encendido de las 08:00.

## 6. Operación y cierre

- **Operador:** revisión, purgas y cierre del plazo de retiro con `research-operate` (`docs/PILOT-027-DECISIONS.md` §2). Los retiros solicitados se aplican con `sh deploy/pilot-s1/up.sh withdraw` (042-A), que ejecuta `research-withdraw`, imprime solo recuentos y deja una copia cifrada del diario en `backups/`. **Copie esa copia fuera del servidor después de cada `withdraw`**: si se pierde el servidor entero, un retiro aplicado después de la última copia externa del diario no se puede reaplicar (riesgo residual de C-08, [R1-RESOLUTION-042 §1.5](../../docs/R1-RESOLUTION-042.md)).
- **Salud:** las bases, la API y la web tienen comprobaciones de salud; `up.sh check` las resume. Solo Caddy se reinicia solo (`restart: unless-stopped`).
- **Arranque del servidor (053-B):** la unidad `themis-pilot.service` ejecuta `up.sh start`. Levanta los contenedores con las imágenes, los secretos y el esquema del último `update`, sin construir, actualizar el código, migrar ni tocar la campaña. Si falta algo, se detiene y pide `update`. Tras la caída de un contenedor, `up.sh start` también lo levanta. Se instala una vez:
  ```sh
  sed "s|@USER@|$(id -un)|; s|@HOME@|$HOME|" deploy/pilot-s1/themis-pilot.service | sudo tee /etc/systemd/system/themis-pilot.service >/dev/null
  sudo systemctl daemon-reload && sudo systemctl enable themis-pilot.service
  journalctl -u themis-pilot -b     # resultado del último arranque
  ```
- **Detener:** `sh deploy/pilot-s1/up.sh down`. Los volúmenes se conservan.
- **Destruir al final del plazo (D-24):** `docker compose … down -v` de los dos proyectos; borrar `deploy/pilot-s1/.secrets/`, `deploy/pilot-s1/backups/` y `/srv/h11/`; levantar un acta.

## 7. Alojamiento con presupuesto de USD 0 (comparación única, 033)

**040:** elegida la opción A con Azure for Students (no depende de los beneficios de GitHub Education). Condiciones verificadas, coste efectivo y riesgos en [PILOT-040](../../docs/PILOT-040-DEPLOYMENT.md) §1 y §2; esa comparación prevalece sobre la tabla siguiente, que se conserva como registro de 033.

No se contrata ni se despliega nada. Las cifras se consultaron el 26-12-2026 en las páginas públicas de cada proveedor y **están pendientes de verificación** al elegir: cambian sin aviso.

Cargas del piloto: web Next.js, API FastAPI, dos clústeres PostgreSQL 17 separados (dominios A y B), el reenviador local y el catálogo H11 (576 201 organizaciones, unos 146 MB sin comprimir y unos 29 MB comprimidos, que **cada participante descarga** al buscar su empresa: unos 29 MB de salida por persona, unos 19 MB con PIL-01).

| Criterio | A. Máquina virtual con créditos de GitHub Education | B. Railway | C. Vercel (web) + Railway (resto) |
|---|---|---|---|
| Next.js y FastAPI | Igual que hoy (Compose) | Un servicio por contenedor (web, API, reenviador) | Web en Vercel; API y reenviador en Railway |
| PostgreSQL y persistencia | Los dos clústeres en volúmenes del servidor, como hoy | Dos bases gestionadas o en contenedor con volumen. Plan gratuito: 0,5 GB de volumen y 0,5 GB de RAM por servicio; los servicios se suspenden sin tráfico | Como B |
| Catálogo | Archivos de custodia en el disco, servidos por la web | Volumen privado; el gratuito (0,5 GB) apenas lo admite junto a las bases | Vercel no puede leer la custodia del disco ni llevarla en el repositorio (licencias y acta H11): necesitaría un almacenamiento privado aparte |
| Límites de transferencia | Los del proveedor de la máquina (por verificar) | Salida a 0,05 USD por GB, descontada del crédito mensual de 5 USD | Vercel Hobby: 100 GB de transferencia al mes (unas 3 400 descargas del catálogo); uso no comercial |
| Cargos inesperados | Créditos sin tarjeta en algunas ofertas (Azure for Students: 100 USD; Heroku: 13 USD al mes durante 24 meses; por verificar). Al agotarse, los servicios se detienen | Plan gratuito sin tarjeta: al agotar el crédito se detiene. El plan Hobby ya cuesta 5 USD mínimos | Hobby se pausa al superar los límites; Railway como en B |
| Claves y datos | Archivos `.env` y custodia solo en el servidor, con permisos del sistema | Variables secretas del proveedor; volumen para la custodia | Secretos repartidos entre dos proveedores |
| Respaldos | `up.sh` y el procedimiento de §5, sin cambios | Hay que rehacer el procedimiento con las herramientas del proveedor | Como B |
| HTTPS y dominio | Caddy, como hoy. Necesita un dominio: el del paquete educativo o un subdominio gratuito (por verificar) | Certificado y subdominio del proveedor | Certificado y subdominio de cada proveedor |
| Cambios necesarios | **Ninguno en el código** | Separar los servicios, sustituir Caddy, ajustar la comprobación de `Host` y `Origin` de `proxy.ts`, rehacer respaldos y repetir la comprobación de rutas públicas | Los de B, más la CSP, el almacenamiento privado del catálogo y la comunicación entre proveedores |

**Recomendación:** A, porque es el escenario de este documento y no cambia nada del código, de los respaldos ni de las rutas públicas. Hay que comprobar la ubicación del servidor (transferencia internacional, revisión jurídica), la duración de los créditos con una máquina de 2 vCPU y 4 GB y el dominio gratuito. B y C quedan como alternativa si A no está disponible.

En todas siguen vigentes las condiciones de [`docs/R1-LAUNCH-CONDITIONS.md`](../../docs/R1-LAUNCH-CONDITIONS.md) (§0 para abrir el piloto sintético; §1 para R1). Ninguna opción habilita participantes reales.

## 8. Guía paso a paso con créditos educativos (opción A, 037)

**No se ejecuta todavía.** Es para cuando estén activos los beneficios educativos y se hayan tomado B-1 y el acta de publicación (§0 de [`docs/R1-LAUNCH-CONDITIONS.md`](../../docs/R1-LAUNCH-CONDITIONS.md)).

Las condiciones de los proveedores se consultaron el 26-12-2026 y **están pendientes de verificación** al ejecutar. Ejemplo: Microsoft Azure for Students, incluido en el GitHub Student Developer Pack, con 100 USD de crédito sin tarjeta.

1. **Activar los créditos y poner límites:**
   - comprobar que la suscripción se detiene, y no factura, al agotarse el crédito;
   - crear una alerta de presupuesto, por ejemplo al 25 % y al 75 % del crédito;
   - anotar la fecha de caducidad del crédito.
2. **Crear la máquina virtual:**
   - Ubuntu Server 24.04 LTS, 2 vCPU y 4 GB, y disco de 30 a 64 GB;
   - solo acceso SSH con clave, sin contraseña;
   - estimar cuántos meses cubre el crédito con el precio de ese tamaño, por verificar en la calculadora del proveedor;
   - región: para el piloto sintético, cualquiera; para R1, la que acepte la revisión jurídica (transferencia internacional).
3. **Red:**
   - abrir solo 22 (limitado a su IP), 80 y 443;
   - IP pública estática;
   - **dominio gratuito:** la etiqueta DNS de la IP pública que ofrece el proveedor (del tipo `<nombre>.<región>.cloudapp.azure.com`), que sirve para el certificado automático de Caddy, o un dominio del paquete educativo. Ambas opciones están por verificar.
4. **Docker:** instalar Docker Engine y el complemento Compose (2.24 o posterior) desde el repositorio oficial de Docker, que ya instala `gpg`.
5. **Registros a 30 días:**
   ```sh
   sudo install -m 644 deploy/pilot-s1/daemon.json /etc/docker/daemon.json
   sudo install -D -m 644 deploy/pilot-s1/journald-themis-30d.conf /etc/systemd/journald.conf.d/themis-30d.conf
   sudo systemctl restart systemd-journald docker
   docker info --format '{{.LoggingDriver}}'   # journald
   ```
   Hágalo antes de crear contenedores, porque los existentes conservan su controlador.
6. **Custodia:**
   - copiar los archivos de §1 por `scp` a `/srv/h11/`, desde el equipo del responsable, nunca por GitHub, Drive ni OneDrive;
   - dejar la carpeta en solo lectura;
   - `up.sh` comprueba las huellas.
7. **Desplegar** según §2: clonar la rama revisada (el digest de Caddy ya está fijado, PIL-08), exportar las variables y ejecutar `up.sh up`.
8. **Comprobar (PIL-12, PIL-17):**
   - `up.sh check` debe dar los códigos de §3, 0 líneas de acceso, el controlador `journald`, 0 contenedores fuera de él y `MaxRetentionSec=30day`;
   - recorrido completo en un teléfono físico, con respuestas sintéticas;
   - `up.sh backup` y `up.sh restore-check`;
   - copiar fuera del servidor los dos `.gpg` (volcado y diario de retiro);
   - ensayar la recuperación completa de §5, con un retiro sintético hecho después del respaldo.
9. **Guardar sin conexión:** `RESEARCH_FORM_CODE_SECRET` y `backup.pass`, por ejemplo en un gestor de contraseñas y una copia impresa en lugar seguro. `RESEARCH_FORM_ORG_KEY` se custodia según PIL-14.
10. **Vigilar el consumo:**
    - cada participante descarga el catálogo, unos 29 MB, así que 100 participantes suponen unos 3 GB de salida;
    - comprobar la salida gratuita mensual del proveedor (por verificar) y el saldo del crédito cada semana.
11. **Fuera de uso:** `up.sh down` y desasignar la máquina para que no consuma crédito. Al final del plazo, destruir según §6 (D-24) y levantar un acta.

**041 (Azure for Students):**
- [`azure/cloud-init.yaml`](azure/cloud-init.yaml) hace los pasos 4 y 5 al crear la máquina virtual (datos personalizados), sin secretos ni contenedores;
- [`azure/pilot.env.example`](azure/pilot.env.example) es la plantilla de variables del paso 7, que se completa fuera del repositorio.

Los pasos para Azure están en [R1-PUERTA-B-041 §6](../../docs/R1-PUERTA-B-041.md).

## 9. Perfil de datos reales (041 y 053; R1 cerrado hasta el acta)

`THEMIS_PILOT_PROFILE=real_r1` despliega el perfil real con sus propios recursos:
- proyectos `themis-research-r1` y `themis-r1-a`;
- clúster `themis_research_real`;
- secretos en `.secrets-r1/` y respaldos en `backups-r1/`, ambos fuera de Git.

Las versiones reales están congeladas (053: `THM-INSTR-S1-v1.0` y la hoja P-v1.0). Aun así, el perfil se niega a arrancar:
- sin `THEMIS_R1_ACT` ni `THEMIS_R1_INSTRUMENT`;
- con una versión `THM-CHECK-` o `SYN-`;
- en el ensayo local;
- con el piloto sintético en marcha.

`up` nunca abre la campaña. La abre el responsable con `up.sh open-r1`, que pide escribir «ABRIR R1», y la base exige el acta R1 ([R1-OPENING §3](../../docs/R1-OPENING.md), ADR-0035 propuesto). Al cerrar la campaña, `up.sh close-r1` publica el plazo de retiro. `backup` respalda la base del perfil, y `restore` se niega si el volcado pertenece a otro perfil.

El perfil real se verifica sin datos reales y fuera del servidor con `scripts/research/check_real_profile.ps1` (perfil `real_check`).

## 10. Panel privado de investigación (053, ADR-0035 propuesto)

`up` y `update` arrancan también el contenedor `admin` (`compose.admin.yaml`), publicado solo en `127.0.0.1:13270` del servidor. Caddy no lo enruta.

```sh
sh deploy/pilot-s1/up.sh admin-account 1     # una vez: imprime la cuenta y su contraseña
sh deploy/pilot-s1/up.sh admin-password 1    # contraseña nueva, mostrada una vez; cierra las sesiones
ssh -L 13270:127.0.0.1:13270 <servidor>      # desde su computadora
# y abra http://127.0.0.1:13270/admin
```

- **Muestra:** agregados de la campaña del perfil en marcha, retiros, respaldos y salud del servidor.
- **058, una página por sección ([ADR-0037](../../docs/adr/0037-panel-privado-por-secciones-y-script-propio.md) propuesto),** con menú lateral plegable y barra superior (cuenta, estado de la campaña, hora de actualización y salida). Cada página exige la sesión y queda auditada (`research.panel_read`).

  | Sección | Ruta | Contenido |
  |---|---|---|
  | Vista general | `/admin` | Recibidas, válidas provisionales, retiradas, % de la meta, faltantes, días restantes, promedio y necesidad diaria, organización confirmada, estado; evolución acumulada frente al ritmo uniforme, barras diarias y calendario. La proyección se rotula «estimación operativa». |
  | Participación | `/admin/participacion` | Embudo de contadores con cada denominador; son eventos, no personas. |
  | Resultados | `/admin/resultados` | Las preguntas cerradas de S1 por dimensión, en gráfico o tabla, con N, N_apl, N_sus, los seis estados por separado y la nota metodológica. |
  | Microdatos | `/admin/microdatos` | Solo cuentas autorizadas (ADR-0036): lista seudonimizada paginada, búsqueda por seudónimo y cuestionario con anterior y siguiente. Desde 059, cada cuestionario abre con la tarjeta «Organización vinculada»: estado de vinculación (de V18 y P18), tipo y actividad registrada tal como llegaron del listado, o «Sin organización vinculada». El nombre, el RUC, la provincia de la organización y su ficha figuran como bloqueados. |
  | Laboratorio neutrosófico | `/admin/laboratorio` | E1 a E4 y CD-3 a CD-5: definición, regla, denominador, clases en barras apiladas, cobertura, indeterminación, omisiones, NAp, comparación convencional y límites SA-03. CD-1 y CD-2 no disponibles. Exploratorio. |
  | Calidad de datos | `/admin/calidad` | Completitud, omisión, no aplica, rechazos y duplicados por pregunta, siempre en agregado. |
  | Territorio | `/admin/territorio` | Provincia (con el mapa de la DPA 2026 si está en custodia) y actividad del trabajo. |
  | Organizaciones vinculadas (059) | `/admin/organizaciones` | Respuestas vinculadas, organizaciones distintas, máximo posible de participaciones en una misma organización (calculado con esos dos totales), tipo (V18) y actividad registrada (V20) con su procedencia, y la tabla de lo que está bloqueado y por qué. Sin nombres, RUC, referencias ni resultados por organización. |
  | Exportaciones | `/admin/exportaciones` | CSV de agregados, diccionario, informe imprimible (`/admin/informe`, guardar como PDF desde el navegador) y el procedimiento de microdatos por SSH. |
  | Solicitudes de retiro | `/admin/retiros` | Pendientes, aplicados y estado del diario. |
  | Respaldos | `/admin/respaldos` | Cada respaldo como «generado», «huella registrada», «restauración comprobada» (constancia de `restore-check`) y «descarga desconocida». |
  | Infraestructura | `/admin/infraestructura` | Servicios, disco, memoria, carga, tiempo encendido, versión desplegada y horario previsto (sin afirmar que la automatización de Azure funcione). |
  | Auditoría | `/admin/auditoria` | Accesos, salidas, consultas y exportaciones del panel. |

  Se consulta una variable cada vez, sin cruces, con `research_monitor` y las funciones de `r0012`. Sin sesión, toda ruta redirige al acceso.
- **Exportación:** CSV de agregados con celdas suprimidas, auditado. Desde 056 incluye todas las preguntas, las procedencias, las clases de los indicadores y la versión del instrumento y del diccionario. 058 añade el diccionario de variables (`/admin/exportaciones/diccionario.csv`, auditado, sin respuestas).
- **Actualizar solo el panel (058):** `sh deploy/pilot-s1/up.sh admin-update` reconstruye la imagen y recrea únicamente `admin` y `admin-gate`, sin tocar la web pública, la API, Caddy ni las bases. Se niega si el código nuevo necesita una migración de cualquiera de los dos dominios; entonces se usa `update`. La API pública toma la imagen reconstruida en su próxima recreación (por ejemplo, al encender el servidor).
- **Constancias (058):** `up.sh restore-check <archivo>` deja `<archivo>.restore-check` (hora, tablas y respuestas restauradas, sin contenido), y `up.sh start` deja `admin-state/last-start`. El panel las lee para no afirmar nada que un archivo por sí solo no demuestra.
- **Seguimiento público (056):** el panel escribe `public-r1/r1-progress.json` una vez por día hábil, o si cambia el estado de la campaña. Contiene las válidas redondeadas a la decena inferior («Menos de 10» por debajo del umbral), el estado, las fechas y la meta, sin ningún resultado. La web lo monta en solo lectura y lo muestra en `/observatorio`.
- **Estado del panel:** en `<secretos>/admin-state/`.
- **Microdatos (057, [ADR-0036](../../docs/adr/0036-microdatos-del-responsable-y-exportacion-cifrada.md)):** solo para las cuentas de `THEMIS_ADMIN_MICRODATA_ACCOUNTS` en `~/themis-pilot.env` (por ejemplo, `research_admin-001`). Sin esa variable, la vista y la exportación quedan cerradas.
  - **Vista:** `/admin/microdatos`, cada cuestionario con un seudónimo, sin la referencia de la organización, los códigos, la campaña ni la hora. Cada lectura queda registrada.
  - **Exportación:** `sh deploy/pilot-s1/up.sh microdata-export` pide dos veces una frase de al menos 16 caracteres, que no se guarda. Deja en `deploy/pilot-s1/microdata-r1/` el CSV y el diccionario cifrados (`.csv.gpg`), sus `.sha256` y un manifiesto `.json`. El CSV en claro nunca se escribe en el servidor.
  - **Descifrado en su computadora**, tras copiarlos por `scp`: `& 'C:\Program Files\Git\usr\bin\gpg.exe' --decrypt --output microdatos.csv <archivo>.csv.gpg`. Guarde el resultado en una carpeta cifrada y no lo sincronice con servicios en la nube.
  - **Retiros:** `sh deploy/pilot-s1/up.sh microdata-status` marca OBSOLETA toda exportación anterior a un retiro aplicado. Destruya todas sus copias y genere otra.
  - **Primera actualización tras 057:** `update` crea el rol `research_microdata` y su secreto antes de migrar a `r0013_microdata`.
- **Primera actualización tras 053:** `update` migra el dominio A del servidor a `0013_research_admin` (solo cuentas del panel y su auditoría).

## 11. Encendido y apagado diarios en Azure (056; corregido en 058)

**Configuración en uso (REPORTADO por el responsable, 058):** una Logic App enciende la VM a las 08:00 y el «Apagado automático» propio de la VM la apaga a las 23:00, hora de Ecuador. El panel no puede verificarla: solo ve la hora de arranque del servidor y la constancia de `up.sh start`, en `/admin/infraestructura`. Ningún cambio de 058 toca la Logic App, Automation, los permisos ni el apagado.

**Alternativa documentada en 056 (no en uso):** la cuenta de Azure Automation `themis-automation` enciende la VM a las 08:00 y la apaga y desasigna a las 23:00 con el runbook [`azure-power.ps1`](azure-power.ps1) (PowerShell 7.2). Se configura una sola vez en el Portal:

1. **Identidad administrada:** en `themis-automation`, activar la identidad asignada por el sistema.
2. **Permiso:** en la VM, conceder a esa identidad el rol «Colaborador de máquina virtual», con la VM como único ámbito.
3. **Runbook:** importar `azure-power.ps1` y publicarlo.
4. **Programaciones:** crear dos programaciones diarias en la zona de Ecuador (UTC-05:00) y vincularlas con los parámetros `Action`, `ResourceGroup` y `VMName`:
   - `Start` a las 08:00;
   - `Stop` a las 23:00.

Notas:

- No se guarda ninguna credencial.
- THEMIS arranca solo al encender (`themis-pilot.service`).
- El retiro (22:00), el respaldo (22:15) y la copia al equipo del responsable (22:40) ocurren antes del apagado.
- Con esta alternativa, el «Apagado automático» propio de la VM debe desactivarse para que no haya dos programaciones.
