# THEMIS: despliegue público del piloto S1 con USD 0 (040)

**Estado:** preparado y **ensayado en local**; **sin publicar en Internet**. Publicarlo requiere que el responsable active una cuenta, cree la máquina virtual y emita el acta de publicación del catálogo (§9). Este despliegue **no autoriza respuestas reales**: el sistema admite solo respuestas sintéticas mientras sigan abiertas las condiciones de [R1-LAUNCH-CONDITIONS.md](R1-LAUNCH-CONDITIONS.md) §1.

Rama: `work/her-11-sri`. Procedimiento técnico único: [`deploy/pilot-s1/README.md`](../deploy/pilot-s1/README.md). Sin cambios en S1 v0.4, P-v0.8, el consentimiento, la portada, la identidad visual, los mapas, la búsqueda, el contrato de la API, el flujo de envío, recuperación y retiro, las referencias HMAC ni la separación de módulos.

## 1. Proveedor elegido

**Opción A: máquina virtual de Azure for Students** (Ubuntu Server 24.04 LTS, 2 vCPU y 4 GB, por ejemplo `B2als v2`), con la pila actual de `deploy/pilot-s1` (Compose, Caddy y dos clústeres PostgreSQL 17 separados), **sin cambios en el código**.

**Justificación:**
- es la única opción gratuita sin tarjeta que admite la pila completa con discos persistentes, dos clústeres separados, la custodia en disco y los respaldos de `up.sh`;
- al agotarse el crédito, la suscripción se deshabilita **sin cobrar**;
- no depende de los beneficios de GitHub Education (Azure for Students se activa con la cuenta educativa);
- las alternativas exigen separar servicios, sustituir Caddy, rehacer los respaldos o aceptar bases que se suspenden, caducan o no tienen respaldo.

Condiciones consultadas el **26-12-2026** en las páginas oficiales. Cambian sin aviso: vuelva a comprobarlas al activar la cuenta.

| Proveedor | Condiciones verificadas | Encaje con el piloto |
|---|---|---|
| **Azure for Students** ([oferta](https://azure.microsoft.com/en-us/free/students), [términos](https://azure.microsoft.com/en-us/pricing/offers/ms-azr-0170p)) | Sin tarjeta; 100 USD durante 12 meses; al agotarse, la suscripción se deshabilita sin cargos; 100 GB al mes de salida gratuita; los recursos pueden eliminarse tras 90 días de inactividad | **Elegido.** Pila completa sin cambios |
| Oracle Cloud Always Free ([documentación](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)) | 2 OCPU y 12 GB Arm, 10 TB de salida al mes; **pide tarjeta**; las instancias inactivas pueden reclamarse | Alternativa tras el crédito de Azure. Arquitectura arm64 sin ensayar; la tarjeta necesita decisión del responsable |
| Railway (plan gratuito) | 5 USD al mes sin tarjeta; 0,5 GB de RAM por servicio; los servicios se suspenden | Insuficiente: la web usa unos 650 MB en reposo y el catálogo agota el crédito de salida |
| Supabase (plan gratuito) | 500 MB; 5 GB de salida; se pausa tras 7 días sin actividad; sin respaldos | Solo base; incumple los respaldos y la separación de clústeres |
| Render (Postgres gratuito) | La base caduca a los 30 días | Excluido: no es persistente |
| Vercel Hobby | Uso no comercial; 100 GB; no lee archivos de custodia | Solo web; obliga a rehacer el proxy y a sacar la custodia del servidor |
| DigitalOcean | Salió del GitHub Student Developer Pack el 31-07-2026 | Sin crédito gratuito |

## 2. Coste efectivo, límites y riesgos

- **Coste para el responsable: USD 0 al mes.** El consumo se descuenta del crédito: la máquina `B2als v2` cuesta unos 27 USD al mes, y con disco e IP estática, unos 31 USD al mes. El crédito cubre **unos 3 meses** encendida de forma continua (estimación de la calculadora pública; por verificar en la región elegida). Desasignar la máquina cuando no se use detiene el consumo de cómputo.
- **Salida:** cada participante descarga el catálogo H11 (unos 29 MB comprimidos). Con 100 GB gratuitos, unas **3 400 personas al mes**; por encima, la salida se descuenta del crédito.
- **Memoria medida en el ensayo** (reposo): web 649 MB, API 129 MB, bases 63 MB, Caddy 19 MB y reenviador 14 MB, unos 0,9 GB en total. Los 4 GB dejan margen para construir la imagen de la web en el servidor.
- **Riesgos:**
  - fin del crédito o de los 12 meses: la suscripción se deshabilita y el sitio deja de responder (sin cargos). Antes, migrar a Oracle (con tarjeta) o detener el piloto;
  - 90 días sin actividad: Azure puede eliminar recursos. Hay que conservar los respaldos fuera del servidor (§6);
  - las suscripciones de estudiante pueden limitar regiones y tamaños de máquina: si `B2als v2` no está disponible, elegir otro de 2 vCPU y 4 GB;
  - el certificado de Let's Encrypt para `<etiqueta>.<región>.cloudapp.azure.com` está **pendiente de verificación** en el servidor; si falla, usar un subdominio gratuito del tipo `sslip.io` sobre la IP estática;
  - ubicación del servidor fuera de Ecuador: irrelevante para respuestas sintéticas; para R1, la decide la revisión jurídica (transferencia internacional).

## 3. Cambios técnicos de 040

| Archivo | Cambio |
|---|---|
| `deploy/pilot-s1/up.sh` | Modo de ensayo local `THEMIS_PILOT_REHEARSAL=local` (proyectos, etiqueta, secretos y respaldos propios en `deploy/pilot-s1/.rehearsal/`, ignorada por Git; solo `localhost`; sin el requisito de journald). Orden `status` (§14). Orden `restore` (recuperación completa, solo en un clúster nuevo). `check` comprueba más rutas internas (`/workspace/cases`, `/directory/<código>`, `/api/v1/auth/login`, `/docs`, `/openapi.json`), la redirección HTTP, la ausencia de IP, rutas y cabeceras en los registros de Caddy, que la web no reciba variables `RESEARCH_*` ni `DB_*` y que ningún secreto aparezca en los archivos del navegador. El camino del servidor no cambia |
| `deploy/pilot-s1/compose.rehearsal.yaml` | Nuevo: Caddy solo en 127.0.0.1:80/443 durante el ensayo |
| `deploy/pilot-s1/compose.caddy.yaml` | PIL-08: digest de `caddy:2-alpine` fijado (`sha256:003a9780…36f0`, índice multiplataforma) |
| `deploy/pilot-s1/Caddyfile` | Los avisos propios de Caddy (por ejemplo, una descarga cortada) incluían la IP, el puerto, la ruta y las cabeceras de la petición. Ahora se eliminan esos campos. Sigue sin registro de acceso |
| `deploy/pilot-s1/backup.sh` | `--no-symkey-cache` (la frase no queda en `gpg-agent`); antes de cualquier restauración, el archivo se descifra entero una vez para detectar una frase incorrecta o una alteración sin tocar ninguna base; la huella se guarda con el nombre del archivo, así que sirve tras copiarlo a otra carpeta; nueva orden `restore` en una sola transacción |

## 4. Ensayo local (26-12-2026)

Ensayo del mismo `up.sh` en este equipo (Docker Desktop, Caddy con certificado interno para `localhost`), con los archivos de custodia y sus huellas ancladas, y actas de ensayo ficticias. Resultados:
- **Despliegue:** `up` crea los secretos, migra y aprovisiona el clúster científico, abre una campaña sintética `SYN-CAMP-rehearsal-*` con S1 v0.4 y levanta los seis contenedores sanos.
- **`check`:** 200 en `/`, `/research`, `/research/retiro`, los dos catálogos y la instantánea H11. 404 en `/workspace`, `/workspace/cases`, `/access`, `/directory`, `/directory/SYN-ORG-0001`, `/research-prototype`, `/api/v1/health`, `/api/v1/auth/login`, `/docs`, `/openapi.json` y `/research-catalog/x.json`; también en `/ranking-prototype`, `/observatory`, `/admin` y rutas con `..`. HTTP redirige a HTTPS (308). Sin registro de acceso; 0 líneas con IP, ruta o cabeceras; 0 variables científicas en la web; 0 secretos en los archivos del navegador.
- **Formulario a través de Caddy (HTTPS):** apertura con S1 v0.4, HSTS, envío sintético admitido con código de retiro, la misma clave recupera el mismo código, origen ajeno rechazado (403).
- **Persistencia:** tras `down` y `update`, la misma clave sigue recuperando el mismo código, y la solicitud de retiro se recibe.
- **Respaldo y recuperación:** respaldo cifrado de unos 33 KB; `restore-check` correcto (12 tablas, 1 respuesta). Con una frase incorrecta o un archivo alterado, se detiene antes de tocar ninguna base. **Recuperación completa:** con el volumen científico borrado, `restore` y `update` devolvieron la campaña, la respuesta y el retiro pendiente, y la clave original volvió a recuperar su código.
- **`status`:** campaña abierta y plazo, contadores agregados, respuestas en la base, retiros pendientes, salud de contenedores y base, y consumo.
- **Limpieza:** se eliminaron los proyectos, volúmenes, redes, imágenes y secretos del ensayo. No se tocaron DEV, DEMO ni las pruebas anteriores.

No comprobado en local, porque solo puede hacerse en el servidor: journald con 30 días, el certificado público, el teléfono físico y el ensayo en Linux con 4 GB.

## 5. Tres estados de operación

| Estado | Dónde | Datos | Cómo se activa |
|---|---|---|---|
| 1. Local | Equipo del responsable (DEV, DEMO, pruebas, ensayo de 040) | Sintéticos | Comandos de `AGENTS.md` §9 o `THEMIS_PILOT_REHEARSAL=local` |
| 2. Público sintético | Servidor de Internet, `THEMIS_PUBLIC_PROFILE=pilot` | **Solo sintéticos**, con los avisos de prueba visibles en la portada | `up.sh up`, con B-1 y el acta de publicación (R1-LAUNCH-CONDITIONS §0) |
| 3. Real (R1) | El mismo servidor, o el que acepte la revisión jurídica | Reales, solo a través de una campaña no sintética | **Bloqueado.** El esquema científico exige `dataset_kind = 'synthetic'` y códigos `SYN` en cada tabla, y el código rechaza un modo distinto de `synthetic_test`. Requiere el perfil de datos reales de la Puerta B (§8) |

No se publica ningún indicador ni clasificación en ningún estado.

## 6. Procedimientos

- **Despliegue y comprobación:** README §2, §3 y §8.
- **Actualización:** `git pull --ff-only` de la rama revisada y `up.sh update` (README §4).
- **Estado privado (§14):** `sh deploy/pilot-s1/up.sh status`, solo por SSH en el servidor. Muestra la campaña, los contadores agregados (CNT-01 a CNT-12), las respuestas en la base y los retiros pendientes, la salud de la API, la web y las bases, y el disco, la memoria, los respaldos locales y la salida de red desde el arranque. Nunca muestra respuestas, códigos, referencias de organización ni claves. Las respuestas parciales no se guardan: el formulario envía todo al final. El crédito y la salida del mes se consultan en el portal de Azure.
- **Respaldo diario** en el servidor (README §5). Guarde las variables no secretas en `~/themis-pilot.env` (las `export` de README §2) y añada con `crontab -e`:
  ```
  15 8 * * * cd ~/THEMIS && . ~/themis-pilot.env && sh deploy/pilot-s1/up.sh backup >/dev/null 2>&1 && find deploy/pilot-s1/backups \( -name 'research-*.dump.gpg*' -o -name 'journal-*.jsonl.gpg*' \) -mtime +30 -delete
  ```
  (08:15 UTC, 03:15 en Guayaquil). La conservación de 30 días es **provisional** para el piloto sintético; para R1 la fija la revisión jurídica (D-24). Desde 042-A, cada `backup` deja también la copia cifrada del diario de retiro (`journal-*.jsonl.gpg`), y cada `up.sh withdraw` deja otra.
- **Copia fuera del servidor**, desde el equipo del responsable, con OpenSSH de Windows (los archivos ya van cifrados; la frase nunca viaja con ellos). Tras el respaldo diario y **después de cada `up.sh withdraw`**:
  ```
  scp -i <clave> "<usuario>@<servidor>:THEMIS/deploy/pilot-s1/backups/research-*" "<usuario>@<servidor>:THEMIS/deploy/pilot-s1/backups/journal-*" D:\THEMIS-RESPALDOS\
  ```
  Nunca dentro del repositorio.
- **Comprobar un respaldo:** `up.sh restore-check <archivo>` (PostgreSQL desechable sin red).
- **Recuperación completa:** README §5 (`restore <volcado> <diario>` en un clúster nuevo, que reaplica los retiros del diario, y después `update`).

## 7. Condiciones de R1

Lista única y detallada: [R1-LAUNCH-CONDITIONS.md](R1-LAUNCH-CONDITIONS.md). Resumen al cierre de 040:

**Satisfechas o preparadas (solo para el piloto sintético):**
- 0.3, parcialmente: digest de Caddy fijado (PIL-08) y `Caddyfile` validado; `check`, respaldo cifrado, recuperación completa y prueba con Caddy real ensayados en local. Faltan las comprobaciones del servidor (PIL-12, PIL-17).
- E15, parte técnica: respaldo cifrado, recuperación completa y retención de registros a 30 días preparados.
- Perfil público con los módulos internos bloqueados también por petición directa, y los secretos fuera de Git y del navegador.

**Pendientes, de decisión del responsable:** B-1 y el acta de publicación H11 con la atribución L-1 (0.1, 0.2); aceptación de ADR-0030 a ADR-0032; B-3 a B-6; autorización de R1 (CP-09) y preregistro (CP-04); PIL-13 y PIL-14; autorizar el perfil de datos reales (decisión 17).

**Pendientes, de validación externa:** ética (D-25); jurídica (D-26, D-24, CP-18, ubicación del servidor); licencias del INEC (PIL-18); fase cognitiva CP-10 con PIL-19 y PIL-20; revisión metodológica (PIL-16, PIL-07).

**Pendientes, técnicas tras esas decisiones:** versiones congeladas sin `SYN`; PA-16-F, PA-23 y PP-14; perfil de datos reales con su ADR y su migración (E13); MNE-12 completo; selector (F29-M01, F29-M04, F29-M05, V-04, V-10 a V-14); canal real (CP-05, CP-17, PA-24, R-E2-3, R-E2-5, LIM-M10-5).

## 8. Pasos exactos para habilitar la recopilación real

Ninguno puede darlo un agente por su cuenta. En este orden:
1. Cerrar las revisiones externas (§7) y las decisiones del responsable, empezando por la ética y la jurídica (camino crítico).
2. Fase cognitiva CP-10 y congelamiento de las versiones sin `SYN` del instrumento, el consentimiento, el diccionario y la campaña, con su huella (B-6).
3. Autorizar expresamente el perfil de datos reales (decisión 17). Después, un agente redacta su ADR (base y modo distintos de `themis_research_test` y `synthetic_test`, campaña no sintética, roles y respaldos propios), y el responsable lo acepta.
4. Implementar y verificar ese perfil, con una migración nueva, y las condiciones técnicas restantes de §7, con un dictamen independiente.
5. Elegir el alojamiento de R1 en la ubicación que acepte la revisión jurídica, desplegar el perfil real **en una base nueva**, separada del piloto sintético (nunca se mezclan), y repetir las comprobaciones del servidor.
6. Autorizar R1 (CP-09) tras el preregistro (CP-04), abrir la campaña real con el mecanismo de campañas y retirar los avisos de prueba solo en ese despliegue.

## 9. Lo que necesita al responsable (guía única)

1. **Decidir** B-1 (recomendación: opción A) y emitir el acta de publicación del catálogo H11 con la atribución L-1 (R1-LAUNCH-CONDITIONS §0 y §3).
2. **Activar Azure for Students** con la cuenta educativa: <https://azure.microsoft.com/en-us/free/students>. No pide tarjeta. Compruebe en los [términos de la oferta](https://azure.microsoft.com/en-us/pricing/offers/ms-azr-0170p) que no hay facturación automática, y cree una alerta de presupuesto en *Cost Management*.
3. **Crear la máquina virtual** según README §8, pasos 2 y 3: Ubuntu 24.04, 2 vCPU y 4 GB, SSH con clave, puertos 22 (solo su IP), 80 y 443, IP estática y etiqueta DNS. Guía oficial: <https://learn.microsoft.com/en-us/azure/virtual-machines/linux/quick-create-portal>.
4. **Instalar Docker** desde el repositorio oficial: <https://docs.docker.com/engine/install/ubuntu/>. Después, README §8, paso 5 (registros a 30 días).
5. **Copiar la custodia** por `scp` desde su equipo a `/srv/h11/` (README §8, paso 6).
6. **Desplegar y comprobar:** README §2, §3 y §8, pasos 7 y 8. La URL pública será `https://<etiqueta>.<región>.cloudapp.azure.com/research`.
7. **Guardar sin conexión** `RESEARCH_FORM_CODE_SECRET`, `RESEARCH_FORM_ORG_KEY` y `backup.pass` (README §8, paso 9). No los rote: cambiar `RESEARCH_FORM_CODE_SECRET` invalida los códigos de retiro y cambiar `RESEARCH_FORM_ORG_KEY` rompe las referencias de organización (PIL-14).
8. **Programar** el respaldo diario y la copia fuera del servidor (§6).

## 10. Limitaciones

- No hay URL pública: depende de los pasos de §9.
- El ensayo es en Windows con Docker Desktop: journald, el certificado público, el teléfono físico y Linux con 4 GB se comprueban en el servidor.
- La duración del crédito es una estimación; el precio depende de la región.
- Oracle (arm64) sin ensayar.
- El estado privado no muestra el crédito restante ni la salida del mes: se consultan en el portal.
- La recopilación real sigue bloqueada por diseño (§5 y §8).
