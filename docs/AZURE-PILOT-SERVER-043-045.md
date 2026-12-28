# THEMIS 043 a 045: preparación del servidor del piloto en Azure y dominio propio

**Estado (28-12-2026):** servidor preparado, imágenes construidas y configuración lista. **El piloto no está desplegado:** no hay contenedores en marcha, secretos, campaña, custodia en el servidor ni puertos 80 y 443 abiertos. Lo impiden las autorizaciones pendientes de §5. R1 sigue cerrado y no se recopila ningún dato real.

Complementa el [procedimiento de Azure](AZURE-DEPLOYMENT-042.md), que no cambia: la máquina se creó sin `cloud-init` personalizado, y sus pasos se aplicaron por SSH (§1).

## 1. Servidor (043)

Máquina existente `themis-piloto`, Azure for Students, North Central US, `Standard_B2als_v2` (2 vCPU y 4 GiB), Ubuntu Server 24.04.5 LTS y disco de 29 GiB. Usuario SSH `azureuser`; el puerto 22 lo limita el grupo de seguridad de red (NSG) a la IP del responsable. El apagado automático a las 23:00 (hora de Ecuador) se conserva. No se creó ningún recurso. Azure CLI no está disponible para esta cuenta, así que todo se hizo por SSH y en el portal.

Pasos de [`cloud-init.yaml`](../deploy/pilot-s1/azure/cloud-init.yaml) aplicados uno a uno, con una sola diferencia deliberada (UFW):

| Paso | Resultado |
|---|---|
| Paquetes y actualizaciones de seguridad | Al día; `unattended-upgrades` activo; reinicio aplicado |
| `daemon.json` y `journald-themis-30d.conf` | Instalados antes de crear contenedores. Controlador `journald`, `MaxRetentionSec=30day`, `MaxFileSec=1day` |
| Docker Engine, Compose y buildx | Repositorio oficial de Docker (huella de la clave `9DC8 5822 9FC7 DD38 854A E2D8 8D81 803C 0EBF CD88`). Docker 29.10.2, Compose v5.8.1 (se exige 2.24 o posterior), buildx 0.39.1. `docker` y `containerd` habilitados; comprobado tras reiniciar |
| UFW | Entrada denegada por omisión; **solo 22/TCP**. El 80 y el 443 no se abren hasta la autorización de publicación (§4) |
| Custodia | `/srv/h11` vacía (0755, de `root`) y `~/themis-custody-staging` (0700) para recibir los archivos antes de instalarlos |
| Swap | 2 GiB, `vm.swappiness=10`, como margen para la pila completa más una reconstrucción. La construcción inicial no lo usó |

**Código:** el remoto no contiene los commits locales de la rama, y no se hizo `push`. Se transfirió la rama por SCP como *git bundle* (solo commits, sin archivos ignorados, secretos ni custodia), con el mismo SHA-256 en los dos extremos (`a86b1ecb…58334119`). Clon en `~/themis`, en `4c32342`, sin cambios locales.

**Imágenes** (mismas órdenes y etiquetas que `up.sh`): `themis-api:test` y `themis-api:pilot`, y `themis-web:pilot`. Además, `postgres:17-alpine` y `caddy:2-alpine` descargadas por su digest fijado. `up.sh up` las reconstruye desde la caché.

**Variables:** `~/themis-pilot.env` (600), fuera del repositorio, copiada de [`pilot.env.example`](../deploy/pilot-s1/azure/pilot.env.example), con `THEMIS_H11_PUBLICATION_ACT` vacía. `up.sh` se detiene con ese valor, como corresponde.

**Recursos en reposo:** unos 0,7 GiB de RAM en uso, 3,1 GiB disponibles y 7,5 de 29 GiB de disco.

## 2. Dominio (044 y 045)

- 044: etiqueta DNS de Azure `themis`, que resuelve `themis.northcentralus.cloudapp.azure.com`. Se conserva, pero ya no es la dirección del piloto.
- **045: dominio propio del responsable, `themis.jorgeandres.dev`.** Registro A hacia la IP pública de la máquina, con TTL de 300. Sin AAAA (la máquina no tiene IPv6). Comprobado el 28-12-2026 desde el equipo del responsable (1.1.1.1) y desde el servidor.
- **Único cambio de configuración:** `THEMIS_DEMO_DOMAIN=themis.jorgeandres.dev` en `~/themis-pilot.env`. Caddy (dirección del sitio y reescritura de `Origin`), `up.sh` (comprobaciones) y la web (por la reescritura de `Host` y `Origin`) toman el dominio solo de esa variable, así que no cambia el código. Como aún no existen los secretos del piloto, no hay que regenerar nada.
- **Validación:** `caddy validate` con la imagen fijada, sin red: «Valid configuration», sitio `themis.jorgeandres.dev`.
- **Certificado:** automático. Caddy lo pide a la autoridad ACME en el primer `up.sh up` (desafío HTTP-01 por el 80 o TLS-ALPN-01 por el 443), sin cuenta ni pago. Por eso el 80 y el 443 deben estar abiertos **antes** de `up` (§4). `.dev` exige HTTPS en los navegadores (HSTS precargado), lo que encaja con el `Caddyfile`: redirección 308 y `Strict-Transport-Security`.
- **Corregido en 046 (PB-08):** ahora se reescribe solo el origen exacto, mediante un comparador de cabecera (`@same_origin`) en lugar de una expresión regular. La regla anterior, `header_up Origin "^https://{$THEMIS_DEMO_DOMAIN}$"`, no escapaba los puntos del dominio: también reescribía orígenes ajenos como `https://themis-jorgeandres.dev`. `deploy/pilot-demo/Caddyfile` conserva la regla antigua; no forma parte del piloto.

## 3. Discrepancia `H11-028` / `H11-030`

**Resuelta en 046 (P-5):** el responsable fijó **`H11-CAMP-045`** como código de `THEMIS_H11_ACT`. Comprobaciones:
- es único en el repositorio;
- cumple el formato de la campaña y de la web (`^[A-Z0-9][A-Z0-9.-]{1,31}$`);
- `up.sh` solo exige que no esté vacío.

Sustituye a `H11-028` y `H11-030` en el README §2, en `pilot.env.example` y como valor por omisión de `check_form.ps1` y `check_real_profile.ps1`. El código de publicación sigue siendo otro: `H11-PUB-042`, aún sin firmar. Lo que sigue es el registro de 045.

Hay dos variables y dos actas distintas:

| Variable | Función | Situación documental |
|---|---|---|
| `THEMIS_H11_ACT` | Acta que autoriza usar H11 en la campaña S1 (ADR-0030 D30-02) | **Ningún acta ni decisión registra `H11-028` ni `H11-030`.** `H11-028` aparecía en `pilot.env.example` (041) y como valor por omisión de `check_form.ps1` y `check_real_profile.ps1`; `H11-030`, solo en el ejemplo del README §2. El único identificador fijado formalmente es `H11-025H` ([aceptación de ADR-0029](HERMES-ADR-0029-ACCEPTANCE.md), A-7), cuyo alcance es el directorio local de HER-11. El uso en la campaña lo autorizó la solicitud 028 y lo ratificó R-02 (042), sin asignarle código. El código no se compara con ningún dato: la campaña y la web solo comprueban su formato (`open_form_campaign.py`, `h11-snapshot.ts`) |
| `THEMIS_H11_PUBLICATION_ACT` | Acta de publicación del catálogo | [Acta 042](H11-PUBLICATION-ACT-042.md), sin firmar; código propuesto `H11-PUB-042` |

**Medida (045):** para no dar por bueno ninguno, el ejemplo del README §2 y `pilot.env.example` dejan `THEMIS_H11_ACT` sin valor, y en el servidor también queda vacío. Con la variable vacía, `up.sh` se detiene antes de crear nada. El código lo fija el responsable (§5, decisión P-5). Los valores por omisión de los scripts de comprobación locales no se tocan: solo sirven en perfiles desechables.

Incoherencia menor, sin efecto en el despliegue: la cabecera de ADR-0029 dice «Propuesto», y su acta de aceptación, «Aceptada el 2026-12-25 (025-H)».

## 4. Habilitar HTTP y HTTPS (solo con la autorización P-6)

1. En el portal: *Máquinas virtuales → themis-piloto → Redes → Configuración de red → Crear regla de puerto → Regla de puerto de entrada*:
   - origen *Any*, puertos de origen `*`, destino *Any*, servicio *HTTP* (80/TCP), *Permitir*, prioridad `310`, nombre `Allow-HTTP`;
   - lo mismo con *HTTPS* (443/TCP), prioridad `320` y nombre `Allow-HTTPS`;
   - no se toca la regla del 22.
2. En el servidor: `sudo ufw allow 80/tcp && sudo ufw allow 443/tcp`.

Los puertos que publica Docker no pasan por UFW, así que **la barrera real es el NSG**. Hasta la autorización, el NSG no debe tener reglas para el 80 ni el 443. Para cerrar, se borran las dos reglas.

## 5. Pendiente para desplegar RC1

Decisiones del responsable (ninguna la toma el agente):

| # | Decisión |
|---|---|
| P-1 | Confirmar las comprobaciones F-2 a F-7 del acta H11, con las reservas de §4.2, o pedir que se repitan |
| P-2 | Código del acta de publicación (propuesta: `H11-PUB-042`) |
| P-3 | Aprobar el aviso de fuentes del acta §5: sí, con cambios o no. El párrafo del INEC sigue pendiente de V-03 |
| P-4 | Autorizar C-03 (PB-04): página estática del aviso de fuentes, fuera de los textos versionados |
| P-5 | Código `THEMIS_H11_ACT` de la campaña (§3) |
| P-6 | Autorizar la copia de la custodia al servidor, la apertura del 80 y el 443, `up.sh up` y las pruebas C-04 con respuestas ficticias |

Custodia: los cuatro archivos de `deploy/pilot-s1/README.md` §1. El 28-12-2026, sus huellas en el equipo del responsable coinciden con las ancladas en `up.sh`. Solo se copian por SCP. No incluyen datos del SUIOS ni de ninguna otra fuente de uso solo local.

Pruebas C-04, después de `up` ([AZURE-DEPLOYMENT-042 §7](AZURE-DEPLOYMENT-042.md)): `check`, el recorrido en un teléfono, `backup`, `restore-check`, el retiro después del respaldo, la recuperación completa y el consumo de recursos.
