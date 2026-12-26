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
export THEMIS_H11_ACT=H11-030
export THEMIS_H11_PUBLICATION_ACT=<acta de publicación>   # sin ella, up.sh se detiene
sh deploy/pilot-s1/up.sh up
```

Antes del primer despliegue, fije el digest de `caddy:2-alpine` en `compose.caddy.yaml`.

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
| `/workspace`, `/access`, `/directory`, `/research-prototype`, `/api/v1/health` y `/research-catalog/x.json` | 404 |

También debe dar 0 líneas de registro de acceso en Caddy.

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
- **Comprobar un respaldo:** `sh deploy/pilot-s1/up.sh restore-check <archivo.dump.gpg>`. Comprueba la huella, lo descifra y lo restaura en un PostgreSQL 17 desechable sin red, nunca en el piloto, e imprime solo recuentos. Con una frase incorrecta o un archivo alterado, se detiene.
- **Recuperación completa** (pendiente de ensayo en el servidor):
  1. `up.sh down`;
  2. conservar `.secrets/`;
  3. retirar el volumen del clúster científico;
  4. `up.sh update`, que migra y aprovisiona un clúster vacío;
  5. descifrar el volcado (`gpg --decrypt --passphrase-file .secrets/backup.pass`) y restaurar los datos con `pg_restore --data-only` como propietario;
  6. `up.sh check`.

## 6. Operación y cierre

- **Operador:** revisión, purgas y cierre del plazo de retiro con `research-operate` (`docs/PILOT-027-DECISIONS.md` §2); retiros con `research-withdraw`.
- **Salud:** las bases, la API y la web tienen comprobaciones de salud; `up.sh check` las resume. Solo Caddy se reinicia solo (`restart: unless-stopped`). Tras un reinicio del servidor o la caída de un contenedor, `up.sh update` vuelve a levantar todo sin cambiar la campaña.
- **Detener:** `sh deploy/pilot-s1/up.sh down`. Los volúmenes se conservan.
- **Destruir al final del plazo (D-24):** `docker compose … down -v` de los dos proyectos; borrar `deploy/pilot-s1/.secrets/`, `deploy/pilot-s1/backups/` y `/srv/h11/`; levantar un acta.

## 7. Alojamiento con presupuesto de USD 0 (comparación única, 033)

No se contrata ni se despliega nada. Se elegirá cuando estén activos los beneficios educativos. Las cifras se consultaron el 26-12-2026 en las páginas públicas de cada proveedor y **están pendientes de verificación** al elegir: cambian sin aviso.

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
7. **Desplegar** según §2: clonar la rama revisada, fijar el digest de Caddy (PIL-08), exportar las variables y ejecutar `up.sh up`.
8. **Comprobar (PIL-12, PIL-17):**
   - `up.sh check` debe dar los códigos de §3, 0 líneas de acceso, el controlador `journald`, 0 contenedores fuera de él y `MaxRetentionSec=30day`;
   - recorrido completo en un teléfono físico, con respuestas sintéticas;
   - `up.sh backup` y `up.sh restore-check`;
   - copiar el `.gpg` fuera del servidor;
   - ensayar la recuperación completa de §5.
9. **Guardar sin conexión:** `RESEARCH_FORM_CODE_SECRET` y `backup.pass`, por ejemplo en un gestor de contraseñas y una copia impresa en lugar seguro. `RESEARCH_FORM_ORG_KEY` se custodia según PIL-14.
10. **Vigilar el consumo:**
    - cada participante descarga el catálogo, unos 29 MB, así que 100 participantes suponen unos 3 GB de salida;
    - comprobar la salida gratuita mensual del proveedor (por verificar) y el saldo del crédito cada semana.
11. **Fuera de uso:** `up.sh down` y desasignar la máquina para que no consuma crédito. Al final del plazo, destruir según §6 (D-24) y levantar un acta.
