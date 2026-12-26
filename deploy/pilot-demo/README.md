# Despliegue de demostración del piloto (027)

**Qué despliega:** el prototipo del formulario (`/research-prototype`) con datos **sintéticos**, en un servidor virtual pequeño, con HTTPS automático. La raíz redirige a la variante S1, con la hoja de información por capas, la redacción P-v0.1 y el buscador sobre el listado sintético `SYN-UED-SEL-1.0.0`.

**Qué no despliega:**
- la API, las bases de datos ni el dominio A;
- el canal A (`/research`), el retiro (`/research/retiro`) ni el catálogo H11.

**Garantías:**
- El envío se simula en la memoria de la página: **no se recopila ninguna respuesta**.
- Caddy responde 404 a cualquier ruta fuera del prototipo y no escribe registros de acceso.
- Sin las variables `THEMIS_H11_*`, la ruta H11 queda inactiva y `?variante=H11` muestra S0.

**Estado:** preparado y **no desplegado**. Contratar el servidor, registrar el dominio y desplegar requieren la autorización expresa del responsable (AGENTS.md §4.7 y §10; decisión B-1).

## 1. Requisitos

- **Servidor:** un VPS con 2 vCPU, 4 GB de memoria y Docker Engine con Compose. La construcción de Next.js necesita unos 2 GB de memoria.
- **Dominio:** un nombre de dominio con un registro A (y AAAA, si hay IPv6) hacia el servidor.
- **Cortafuegos:** entrada solo por 22 (SSH con clave), 80 y 443 (TCP y UDP).

## 2. Despliegue

```sh
git clone --branch work/her-11-sri https://github.com/jorgeandresur18/THEMIS.git
cd THEMIS/deploy/pilot-demo
export THEMIS_DEMO_DOMAIN=demo.ejemplo.ec     # el dominio aprobado
docker compose up -d --build --wait
```

Caddy obtiene el certificado de Let's Encrypt al primer acceso.

**Antes del primer despliegue:** fijar el digest de `caddy:2-alpine` en `compose.yaml`.

## 3. Comprobación (5 minutos)

```sh
D=https://$THEMIS_DEMO_DOMAIN
curl -sI $D/ | grep -i '^location: /research-prototype?variante=S1'
curl -s  "$D/research-prototype?variante=S1" | grep -c 'Prototipo S1'
curl -so /dev/null -w '%{http_code}\n' $D/research                          # 404
curl -so /dev/null -w '%{http_code}\n' $D/research-selector-h11/H11-UED-SEL-1.0.0  # 404
curl -so /dev/null -w '%{http_code}\n' $D/workspace                         # 404
docker compose logs caddy | grep -c '"request"'                               # 0
```

Después, recorrer el formulario en un teléfono hasta la confirmación simulada.

## 4. Operación

- **Actualizar:** `git pull && docker compose up -d --build --wait`.
- **Detener:** `docker compose down`. La demostración no guarda datos, así que no hay respaldos. Los volúmenes de Caddy solo contienen certificados.
- **Retirar el servidor:** `docker compose down -v` y eliminar el VPS.

## 5. Despliegue de R1 (no habilitado)

Para R1, este mismo servidor añade los servicios `api` y el clúster científico del perfil de investigación, con el formulario en `RESEARCH_FORM_MODE`. Requisitos previos:
- las decisiones B-1 a B-8;
- las revisiones ética y jurídica;
- el congelamiento del instrumento;
- las condiciones de MNE-12: purga según D-24, cuentas nominales, respaldo cifrado diario y ensayo de incidentes.

Véase [preparación del piloto](../../docs/PILOT-027-DECISIONS.md) §4. Hoy ese perfil solo existe como perfil desechable sintético.
