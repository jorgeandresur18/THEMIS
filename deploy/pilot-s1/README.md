# Despliegue del piloto S1 (028, ADR-0030)

**Qué despliega:** el canal A del formulario (`/research`, con el retiro en `/research/retiro`) con la campaña S1 **sintética**, que fija el catálogo nacional de organizaciones reales `H11-UED-SEL-1.0.0`. Funciona en un solo VPS, con la API, PostgreSQL 17 (dominio A y clúster científico separado) y Caddy con HTTPS automático.

**Qué no hace:**
- no recopila respuestas reales: el perfil es `synthetic_test`, con la base `themis_research_test` y códigos `SYN`, y el código rechaza datos reales;
- no expone el dominio A, `/workspace` ni el prototipo.

**Estado:** preparado y **no desplegado**. Se necesitan:
1. la decisión B-1 y la autorización para contratar el servidor y el dominio;
2. el acta de publicación del catálogo. Sin `THEMIS_H11_PUBLICATION_ACT`, `up.sh` se detiene y el web niega la instantánea a toda petición pública.

## 1. Requisitos

- **Servidor:** VPS con 2 vCPU y 4 GB, con Docker Engine y Compose v2.24 o posterior (`!reset` y `!override`).
- **Dominio:** registro A (y AAAA, si hay IPv6) hacia el servidor.
- **Cortafuegos:** solo 22 (SSH con clave), 80 y 443.
- **Catálogo:** `H11-UED-SEL-1.0.0.json` copiado al servidor **fuera del repositorio**, por ejemplo en `/srv/h11/`, en solo lectura. Su SHA-256 debe ser `a28c224d489c0a2f89fd213f03c44f447f528f245a578cf3232bf735d581e4ee`. **Nunca** por GitHub, Drive ni OneDrive.
- **Catálogo territorial (029, [ADR-0031](../../docs/adr/0031-referencia-empresarial-y-catalogo-dpa.md)):** `SYN-CAT-DPA2026.json` en la misma carpeta, con SHA-256 `64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c`. Se genera con `scripts/research/build_dpa_catalog.py` desde `cdpa2026.xlsx` del INEC y **no se versiona** (reutilización no confirmada). La campaña sirve `SYN-INSTR-S1-v0.2`; `up.sh` genera la clave independiente `RESEARCH_FORM_ORG_KEY` de la referencia empresarial, que no debe copiarse a la web ni a los respaldos.

## 2. Despliegue

```sh
git clone --branch work/her-11-sri https://github.com/jorgeandresur18/THEMIS.git && cd THEMIS
sha256sum /srv/h11/H11-UED-SEL-1.0.0.json        # debe coincidir con la huella anterior
export THEMIS_DEMO_DOMAIN=piloto.ejemplo.ec
export THEMIS_H11_SERVE_DIR=/srv/h11
export THEMIS_H11_ACT=H11-028
export THEMIS_H11_PUBLICATION_ACT=<acta de publicación>   # sin ella, up.sh se detiene
sh deploy/pilot-s1/up.sh up
```

En la primera ejecución, el script:
- genera los secretos en `deploy/pilot-s1/.secrets/` (permisos 600, fuera de Git);
- construye las imágenes;
- migra el clúster científico hasta `r0008_h11_selector` y lo aprovisiona;
- abre la campaña S1 con el pin;
- levanta la pila con Caddy.

Las ejecuciones siguientes reutilizan los secretos y no vuelven a abrir la campaña.

**Antes del primer despliegue:** fijar el digest de `caddy:2-alpine` en `compose.caddy.yaml`.

## 3. Comprobación

```sh
D=https://$THEMIS_DEMO_DOMAIN
curl -so /dev/null -w '%{http_code}\n' $D/research                                  # 200
curl -so /dev/null -w '%{http_code}\n' $D/research-selector-h11/H11-UED-SEL-1.0.0.json  # 200 solo con el acta
curl -so /dev/null -w '%{http_code}\n' $D/workspace                                 # 404
curl -so /dev/null -w '%{http_code}\n' $D/research-prototype                        # 404
docker logs themis-pilot-a-caddy-1 2>&1 | grep -c '"request"'                       # 0
```

Después, un recorrido completo en un teléfono hasta el código de retiro y la solicitud de retiro. Las respuestas son sintéticas: no se usan datos de nadie.

## 4. Operación

- **Operador:**
  - revisión, purgas y cierre del plazo de retiro con `research-operate` (`docs/PILOT-027-DECISIONS.md` §2);
  - retiros con `research-withdraw`.
- **Detener:** `sh deploy/pilot-s1/up.sh down`; los volúmenes se conservan.
- **Destruir al final del plazo (D-24):** `docker compose … down -v` de los dos proyectos, borrar `deploy/pilot-s1/.secrets/` y `/srv/h11/`, y levantar un acta.
