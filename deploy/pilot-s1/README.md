# Despliegue del piloto S1, THEMIS RC1 (procedimiento único)

ADR-0030 (028), ADR-0031 (029) y [ADR-0032](../../docs/adr/0032-instrumento-s1-v03-rc1.md) (030). Registro: [`docs/PILOT-030-RC1.md`](../../docs/PILOT-030-RC1.md).

**Qué despliega:** la portada pública (`/`, 032), el canal A del formulario (`/research`, con el retiro en `/research/retiro`) con una campaña **sintética** `SYN-INSTR-S1-v0.3`. Esa campaña fija el directorio nacional de organizaciones `H11-UED-SEL-1.0.0`. Funciona en un solo servidor, con la web Next.js, la API FastAPI, PostgreSQL 17 (dominio A y clúster científico separados) y Caddy con HTTPS automático.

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
- abre la campaña S1 v0.3 con el pin;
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

- **Respaldo:** `sh deploy/pilot-s1/up.sh backup`. Hace un volcado lógico del clúster científico con el rol `research_backup` en `deploy/pilot-s1/backups/`, con su SHA-256. Cópielo cifrado fuera del servidor.
  - El dominio A no guarda nada del piloto.
  - Los secretos **no** se incluyen. Guarde `RESEARCH_FORM_CODE_SECRET` aparte y sin conexión, porque los códigos de retiro dependen de él.
- **Comprobar un respaldo:** `sh deploy/pilot-s1/up.sh restore-check <archivo.dump>`. Lo restaura en un PostgreSQL 17 desechable sin red, nunca en el piloto, e imprime solo recuentos.
- **Recuperación completa** (pendiente de ensayo en el servidor):
  1. `up.sh down`;
  2. conservar `.secrets/`;
  3. retirar el volumen del clúster científico;
  4. `up.sh update`, que migra y aprovisiona un clúster vacío;
  5. restaurar los datos del volcado con `pg_restore --data-only` como propietario;
  6. `up.sh check`.

## 6. Operación y cierre

- **Operador:** revisión, purgas y cierre del plazo de retiro con `research-operate` (`docs/PILOT-027-DECISIONS.md` §2); retiros con `research-withdraw`.
- **Salud:** las bases, la API y la web tienen comprobaciones de salud; `up.sh check` las resume. Solo Caddy se reinicia solo (`restart: unless-stopped`). Tras un reinicio del servidor o la caída de un contenedor, `up.sh update` vuelve a levantar todo sin cambiar la campaña.
- **Detener:** `sh deploy/pilot-s1/up.sh down`. Los volúmenes se conservan.
- **Destruir al final del plazo (D-24):** `docker compose … down -v` de los dos proyectos; borrar `deploy/pilot-s1/.secrets/`, `deploy/pilot-s1/backups/` y `/srv/h11/`; levantar un acta.

## 7. Alojamiento con presupuesto de USD 0 (032)

El presupuesto del piloto es de USD 0: no se compran servidores, dominios ni suscripciones, y no se contrata nada. El proveedor se elegirá cuando estén disponibles los beneficios educativos. Las condiciones de cada plan (gratuidad, límites y uso no comercial) están **pendientes de verificación** en ese momento. Este despliegue no cambia; estas son las adaptaciones que exigiría cada opción:

| Opción | Encaje con este perfil | Adaptaciones necesarias |
|---|---|---|
| Máquina virtual con créditos de GitHub Education (por ejemplo, de un proveedor de nube incluido en el paquete, por verificar) | Completo: es el escenario de este documento | Ninguna en el código. Hace falta el dominio (o un subdominio gratuito, por verificar) para HTTPS y la carpeta de custodia copiada por un canal privado. Comprobar dónde se ubica el servidor (transferencia internacional, revisión jurídica) |
| Railway (contenedores y PostgreSQL gestionado) | Parcial | Un servicio por contenedor (web, API, reenviador), dos bases PostgreSQL 17 separadas en lugar de los dos clústeres de Compose, volumen privado de solo lectura para la custodia, sin Caddy (HTTPS del proveedor). Ajustar la comprobación de `Host` y `Origin` de `proxy.ts`, que hoy solo acepta el bucle local. Repetir la comprobación de rutas públicas |
| Vercel (web Next.js) | Solo la web | La API y las dos bases tendrían que estar en otro lugar. Los archivos de custodia no pueden ir en el repositorio (licencias del INEC y acta H11), así que haría falta un almacenamiento privado. Mismo ajuste de `proxy.ts` y revisión de la CSP. Es la opción que más cambia la arquitectura |

En todas siguen vigentes las condiciones de `docs/PILOT-030-RC1.md` §6 (acta de publicación, B-1 y revisiones). Ninguna opción habilita participantes reales.
