# THEMIS 042: despliegue del piloto en Azure for Students

**Estado:** procedimiento verificado en documentación (26-12-2026), **sin ejecutar**.
- El agente no crea recursos ni contrata nada. Lo ejecuta el responsable en su suscripción.
- Despliega solo el **piloto sintético**. La recopilación real sigue cerrada.
- Usa los archivos preparados en 041, que no cambian: [`cloud-init.yaml`](../deploy/pilot-s1/azure/cloud-init.yaml) y [`pilot.env.example`](../deploy/pilot-s1/azure/pilot.env.example).

**Ejecución (043 a 045):** la máquina se creó sin `cloud-init` personalizado; su preparación por SSH, el dominio propio `themis.jorgeandres.dev` y lo que falta para desplegar están en [AZURE-PILOT-SERVER-043-045](AZURE-PILOT-SERVER-043-045.md).

**Situación declarada por el responsable (042):** suscripción Azure for Students activa a su nombre, USD 100 de crédito, consumo actual de USD 0 y crédito que caduca el 26-12-2027.

## 0. Hechos verificados que condicionan el plan

Fuente: documentación de Microsoft consultada el 26-12-2026 («Azure spending limit», learn.microsoft.com, actualizada el 29-11-2026) y respuestas oficiales de Microsoft Q&A sobre Azure for Students.

1. **Límite de gasto.** Las suscripciones con crédito lo traen activo, igual al crédito, y no se puede cambiar su importe. Solo se puede quitar añadiendo un medio de pago. **No añada ninguna tarjeta ni pase a pago por uso**: así el límite se mantiene.
2. **Al agotarse el crédito,** Azure deshabilita los servicios: detiene y desasigna la máquina virtual, y los datos de almacenamiento quedan en solo lectura. **El servicio se interrumpe.** Para R1 esto es un riesgo de continuidad, y por eso hay respaldos fuera del servidor y control semanal del saldo.
3. **El límite no cubre todo.** Algunos servicios de Marketplace de terceros se facturan aparte. Use solo la imagen oficial «Ubuntu Server 24.04 LTS» de Canonical y no añada nada de Marketplace.
4. **Regiones restringidas.** Azure for Students suele aplicar la directiva *Allowed resource deployment regions*. Cada suscripción admite solo algunas regiones, y dentro de ellas algunos tamaños pueden no estar disponibles.
5. **Ninguna región de Azure está en Ecuador.** Cualquier elección supone alojar los datos fuera del país, y para R1 la revisión jurídica (V-02) debe aceptarlo.

## 1. Comprobaciones en el portal (sin crear nada)

1. **Límite de gasto:**
   - *Cost Management + Billing → Suscripciones → Azure for Students*;
   - confirme que no aparece ningún medio de pago;
   - confirme que la portada de la suscripción no ofrece «quitar el límite de gasto» como algo ya hecho.
2. **Regiones permitidas:**
   - *Policy → Asignaciones*, abrir *Allowed resource deployment regions* y anotar la lista;
   - para el piloto sintético vale cualquiera de ellas;
   - para R1, la lista entra en la pregunta 3 de V-02.
3. **Región propuesta** (R-03; decide el responsable):
   - una de la lista que tenga el tamaño `B2s` (2 vCPU y 4 GB) disponible;
   - si hay varias, preferir la de menor latencia hacia Ecuador (en general, las del este de EE. UU. o Brasil) y menor precio;
   - para R1, la región la confirma V-02; si cambia, se crea otra máquina y se recupera desde un respaldo (README §5).
4. **Presupuesto:** *Cost Management → Presupuestos → Agregar*, mensual, por USD 100, con alertas por correo al 25 %, 50 % y 75 %.
5. **Coste estimado:**
   - calcule en la calculadora oficial de precios el coste mensual de `B2s` con Linux en la región elegida, más un disco administrado de 32 GB y una IP pública estática;
   - orientativamente, del orden de 35 a 45 USD al mes en total. **Esta cifra no está verificada**;
   - con ella, el crédito cubriría unos dos o tres meses de máquina encendida sin parar.

   **Plan recomendado:**
   - encender la máquina solo para las comprobaciones C-04 y para CP-10, y desasignarla después;
   - reservar el crédito para el período de recopilación de R1 (hasta 56 días, según el prerregistro).

## 2. Crear la máquina virtual

*Máquinas virtuales → Crear*:

| Campo | Valor |
|---|---|
| Grupo de recursos | Nuevo, por ejemplo `themis-piloto` |
| Región | La elegida en §1.3 |
| Imagen | Ubuntu Server 24.04 LTS (Canonical), x64 |
| Tamaño | `B2s` (2 vCPU y 4 GB). Si no está disponible, otro de 2 vCPU y 4 GB de la serie B |
| Autenticación | Clave pública SSH, con usuario `themis-op` (R-08). Sin contraseña |
| Puertos de entrada públicos | Ninguno en el asistente (se configuran en §3) |
| Disco del sistema operativo | SSD estándar, 32 GB (hasta 64 GB si se conservan más respaldos) |
| Redes | IP pública **estática**, con **etiqueta DNS** (por ejemplo, `themis-piloto`) |
| Supervisión | Diagnóstico de arranque, con la cuenta de almacenamiento administrada |
| Avanzado → Datos personalizados | Pegar el contenido de `deploy/pilot-s1/azure/cloud-init.yaml` |

El nombre resultante será del tipo `themis-piloto.<región>.cloudapp.azure.com`, y es el que usa `THEMIS_DEMO_DOMAIN`.

## 3. Red

En el grupo de seguridad de red de la máquina:
- **22/TCP** solo desde su IP pública actual;
- **80/TCP y 443/TCP** desde cualquier origen, porque Caddy obtiene el certificado por el 80;
- ninguna otra regla de entrada.

Dentro de la máquina, `cloud-init` aplica las mismas reglas con `ufw`. Solo Caddy publica puertos (80 y 443); la web y las bases escuchan únicamente dentro de Docker o en `127.0.0.1`.

## 4. Comprobar cloud-init

```sh
ssh themis-op@<etiqueta>.<región>.cloudapp.azure.com
cloud-init status --wait                      # status: done
cat /var/log/themis-cloud-init-check.txt      # journald
docker compose version                        # 2.24 o posterior
sudo ufw status                               # 22, 80 y 443
ls -ld /srv/h11                               # existe y está vacía
```

Si algo falla, revise `/var/log/cloud-init-output.log`. No continúe hasta que todo esté correcto.

## 5. Custodia

Desde su equipo, nunca por GitHub, Drive ni OneDrive:

```sh
scp <archivos de D:\H11-CUSTODIA\servir> themis-op@<host>:/tmp/h11/
ssh themis-op@<host> 'sudo install -m 0444 /tmp/h11/* /srv/h11/ && rm -r /tmp/h11 && sudo chmod 0555 /srv/h11'
```

`up.sh` comprueba las huellas de los cuatro archivos antes de arrancar.

## 6. Desplegar el piloto sintético

Requisito: **el acta de publicación H11 firmada** (D-1). Sin ella, `up.sh` se detiene.

```sh
git clone --branch work/her-11-sri https://github.com/jorgeandresur18/THEMIS.git ~/themis
cd ~/themis && git checkout <commit revisado>
install -m 600 deploy/pilot-s1/azure/pilot.env.example ~/themis-pilot.env
nano ~/themis-pilot.env        # THEMIS_DEMO_DOMAIN y THEMIS_H11_PUBLICATION_ACT=<código firmado>
set -a; . ~/themis-pilot.env; set +a
sh deploy/pilot-s1/up.sh up
```

El bloque R1 del archivo de variables queda **comentado**. `THEMIS_PILOT_PROFILE` no se define: el perfil real se negaría a arrancar de todos modos, porque no hay versiones congeladas.

**Antes de hacerlo, compruebe** que la rama es pública en GitHub y que contiene el commit revisado. Este repositorio no hace `push`: publicar la rama es una decisión del responsable.

## 7. Comprobar (C-04: PIL-12 y PIL-17)

Pasos 8 a 11 de la [guía del README §8](../deploy/pilot-s1/README.md):
1. `sh deploy/pilot-s1/up.sh check`:
   - los códigos esperados;
   - 0 líneas de acceso;
   - el controlador `journald`;
   - `MaxRetentionSec=30day`.
2. Recorrido completo en un teléfono físico de gama baja, **con respuestas ficticias**.
3. `up.sh backup`, `up.sh restore-check <archivo>` y copia fuera del servidor de los dos `.gpg` (volcado y diario de retiro).
4. Ensayo de la recuperación completa (README §5).
5. Retiro después del respaldo (C-08, corregido en 042-A, [R1-RESOLUTION-042 §1.5](R1-RESOLUTION-042.md)): con una respuesta ficticia, respaldar, solicitar su retiro, `up.sh withdraw`, copiar fuera el diario nuevo y repetir la recuperación con el volcado anterior y ese diario. La respuesta retirada **no debe reaparecer** (`up.sh status`). Ensayado en local en 042-A; falta en el servidor.
6. Guardar sin conexión `RESEARCH_FORM_CODE_SECRET`, `RESEARCH_FORM_ORG_KEY` y `backup.pass` (R-14).

## 8. Vigilar y apagar

- Revisar el saldo cada semana. Cada participante descarga unos 29 MB, así que 500 participantes suponen unos 15 GB de salida. Compruebe la salida gratuita mensual de su región (por verificar).
- Fuera de uso: `sh deploy/pilot-s1/up.sh down` y **Detener** en el portal, de modo que el estado sea «Desasignada». Mientras está desasignada, la máquina no consume cómputo, pero el disco y la IP estática siguen costando algo.
- Al terminar: destruir según D-24 (volúmenes, secretos, respaldos y grupo de recursos), con acta.

## 9. Perfil real (después, no ahora)

Solo cuando se cumpla [R1-RESOLUTION-042 §6](R1-RESOLUTION-042.md), con el acta R1. Se siguen los pasos 3 a 5 de [R1-PUERTA-B-041 §4](R1-PUERTA-B-041.md), en una región aceptada por V-02.
