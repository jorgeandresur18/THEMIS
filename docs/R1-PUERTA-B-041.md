# THEMIS 041: Puerta B técnica, decisiones de R1 y activación de la campaña real

**Estado:** preparado en 041 (26-12-2026) en la rama `work/her-11-sri`, sin integrar en `main`.
- **La recopilación real sigue cerrada.** Está cerrada por construcción, porque no hay versiones reales congeladas (B-6), y por la base de datos, porque ninguna campaña real se abre sin un acta R1 registrada.
- [ADR-0033](adr/0033-perfil-de-datos-reales-puerta-b.md) está *Propuesto*.
- Las referencias jurídicas están **pendientes de verificación**.

> **042:** el responsable decidió R-01 a R-17. Las decisiones registradas, las validaciones externas vigentes (V-01 a V-05) y las condiciones restantes están en [R1-RESOLUTION-042](R1-RESOLUTION-042.md), que sustituye como lista de trabajo a §1, §3 y §6 de este documento. §2, §4 y §5 siguen vigentes.

Este documento es la **lista única de 041**. Sustituye como lista de trabajo a [R1-LAUNCH-CONDITIONS §3](R1-LAUNCH-CONDITIONS.md), que se conserva como registro.

## 1. Decisiones que el responsable puede aprobar directamente

Ninguna requiere a un tercero. Cada una tiene su recomendación.

| # | Decisión | Recomendación | Desbloquea |
|---|---|---|---|
| R-01 | Aceptar [ADR-0033](adr/0033-perfil-de-datos-reales-puerta-b.md) (perfil de datos reales) | Aceptarlo: la separación ya la impone la base y está verificada (§5) | §4 paso 2 |
| R-02 | Aceptar ADR-0030, ADR-0031 y ADR-0032 (D32-14 a D32-16) | Aceptarlos para el piloto. Revisarlos con el dictamen jurídico antes de R1 | Coherencia normativa |
| R-03 | B-1: alojamiento | Azure for Students, condicionado a verificar al activarlo: elegibilidad, gasto USD 0 y límite de gasto activo (§6). Para R1, la región que acepte la revisión jurídica | §6 |
| R-04 | Acta de publicación del catálogo H11 y atribución L-1 | Firmar el [borrador](H11-PUBLICATION-ACT-DRAFT.md) con el texto corto que ya muestra la interfaz. El texto completo, en un aviso legal fuera del texto versionado | Piloto en Internet |
| R-05 | B-6: congelar S1 v0.4 y P-v0.8 como versiones reales después de CP-10 | Códigos `THM-INSTR-S1-v1.0`, `THM-DICT-S1-v1.0`, `THM-CONSENT-S1-v1.0` y `THM-CAT-DPA2026`, con la huella del texto final. Solo después de CP-10 y de los cambios de texto que pidan las revisiones | §4 paso 1 |
| R-06 | Códigos `SYN-V18-*` y `SYN-V20-*` del libro de códigos dentro de la instantánea H11 | Renombrarlos (por ejemplo `THM-V18-*`) en la primera instantánea real. Exige `H11-UED-SEL-1.1.0`, con su huella y una nueva acta de publicación. Conservarlos también es válido: ADR-0033 D33-04 lo permite para nombres de procedimiento, pero aquí son códigos de respuesta | §4 paso 1 |
| R-07 | B-3: retiro y aprobador CP-12 | Retiro por código, ya implementado. Plazo: el cierre de la campaña más los días que fije la revisión jurídica. CP-12: una persona nombrada por escrito, sin función operativa ni acceso a microdatos | §4 paso 4 |
| R-08 | Separación de funciones en el servidor | Dos personas: una con el rol de operador (configurar, pedir y aplicar la apertura) y otra con el de aprobador (autorizar R1 y aprobar la apertura). Hoy las dos contraseñas están en el mismo archivo del servidor (B-07, cuentas nominales). Hasta tenerlas, se exige al menos que el aprobador escriba su contraseña y no la guarde quien opera | §4 paso 4 |
| R-09 | B-4: parámetros | Umbrales U1 a U8 actuales; el SBU del año de R1; 400 respuestas válidas con tope de 500. Cantón opcional, sin publicar nada por debajo de la provincia | Congelamiento |
| R-10 | B-5: granularidad diaria de las ventanas (R-E2-6) | Aceptarla | Congelamiento |
| R-11 | B-7: términos CIIU | Ratificarlos tras `ciiu_check.py` con el archivo del INEC descargado a mano | Congelamiento |
| R-12 | Responsable del tratamiento y canal de derechos (D-26) | El responsable del proyecto, con un buzón exclusivo del estudio, que figure en la hoja final | Hoja final |
| R-13 | PIL-13: umbral de divulgación | Mínimo provisional de 10 respuestas por celda, con supresión complementaria, que valida la revisión metodológica | Publicación (no la recopilación) |
| R-14 | PIL-14: custodia de `RESEARCH_FORM_ORG_KEY` y `RESEARCH_FORM_CODE_SECRET` | Custodia sin conexión por el responsable. Se rotan solo con una campaña nueva y se destruyen al cierre (D-24) | §4 paso 3 |
| R-15 | Plazo de conservación de los respaldos cifrados (MNE-12) | El de los datos más 30 días, con el plazo final que fije la revisión jurídica | §4 paso 5 |
| R-16 | Autorización de R1 (CP-09) y preregistro (CP-04) | Preregistrar el protocolo antes de abrir (registro por verificar). Emitir el acta R1 con un código del tipo `R1-AAAAMMDD` | §4 pasos 3 y 4 |
| R-17 | Indicadores y clasificación (grupo F) | Sin decisión ahora. No bloquea R1 | — |

## 2. Condiciones técnicas ya satisfechas

| Condición | Evidencia |
|---|---|
| E13: perfil de datos reales separado, con base, modo y ADR propios | `r0010_dataset_profile`, `domain/profile.py` y ADR-0033 |
| La base impone el perfil: dominio de códigos, `dataset_kind = 'real'`, `approval_scope` real, identificadores `THM-` y selector solo H11 | `check_real_profile.ps1` (§5) |
| La campaña real no se abre sin el acta R1 registrada por el aprobador; el operador no puede registrarla; el acta es inmutable y queda auditada | Ídem |
| Lotes del canal C, instantáneas y publicaciones rechazados en un perfil real | Ídem |
| Un volcado de otro perfil no arranca en un clúster con otro nombre | Ídem, restaurado en `themis_research_test` y `themis_research_real` |
| Canal A completo con el perfil real: privacidad (no-store, sin cookies, mismo origen), consentimiento por versión, envío robusto (duplicado, estado, reintento), retiro con `THM-RET-`, referencia empresarial y DPA 2026, sin cambiar el contrato de la API | `check_form_http.py main` y `s1` sobre el gemelo, a través del proxy web |
| AC-17 (la API solo tiene las variables del formulario; la web, ninguna) y AC-18 (registros limpios) en el perfil real | Ídem |
| S1 v0.4 y P-v0.8 sin cambios; el gemelo reproduce exactamente sus ítems | `test_twin_reproduces_the_items_of_s1_v04` |
| El perfil sintético sigue igual sobre `r0010` | Regresión sintética (§5) |
| Despliegue real separado: proyectos, clúster, secretos y respaldos propios; no arranca sin versiones congeladas ni acta; no convive con el piloto sintético; nunca abre la campaña | `up.sh` (THEMIS_PILOT_PROFILE=real_r1), negativas probadas (§5) |
| Respaldo cifrado de la base del perfil y comprobación del perfil del volcado antes de restaurar | `backup.sh` (§5) |
| Ya preparado en 037 y 040: respaldo cifrado, recuperación completa, registros a 30 días, Caddy fijado y sin registros de acceso, y estado privado | [PILOT-040](PILOT-040-DEPLOYMENT.md) |

## 3. Validaciones externas pendientes e indispensables

Ningún control técnico las sustituye. Sin todas ellas no se abre R1.

| # | Validación | Quién | Bloquea |
|---|---|---|---|
| V-01 | Revisión ética (D-25), con la hoja P-v0.8 o su sucesora | Comité de ética de investigación en seres humanos acreditado en Ecuador (requisitos por verificar) | R1 |
| V-02 | Revisión jurídica (D-26, D-24, CP-18): responsable y canal de derechos; base de licitud; plazos de retiro, conservación y respaldos; transferencia internacional según la región de Azure; código interno de organización; publicación del catálogo H11 y su licencia (L-2, L-3); uso futuro en indicadores | Profesional del derecho | R1 y región del servidor |
| V-03 | Licencias del INEC (PIL-18) para la DPA, la CIUO 08 y la cartografía, o confirmación escrita de reutilización con atribución | INEC | R1 |
| V-04 | Fase cognitiva CP-10, con PIL-06, PIL-19, PIL-20 y R-H6-4 (lector de pantalla y teléfono de gama baja) | De 8 a 12 personas, más el responsable | B-6 |
| V-05 | Revisión metodológica de los sinónimos CIUO y los términos CIIU (PIL-16, PIL-07) y del umbral PIL-13 | Revisor metodológico | B-6 y publicación |
| V-06 | PA-16-F, PA-23 y PP-14 sobre la versión congelada | Responsable con el revisor metodológico | R1 |
| V-07 | Comprobaciones en el servidor real: Caddy y HTTPS, `up.sh check`, respaldo, `restore-check` y recuperación completa (PIL-12, PIL-17) | Responsable, en Azure | Internet |
| V-08 | Selector con datos reales: V-10 y V-11 (obligatorios con datos reales), F29-M01, M04 y M05; en el canal real, CP-05, CP-17, PA-24, R-E2-3, R-E2-5 y LIM-M10-5 | Agente, previa autorización, y responsable | R1 |

## 4. Pasos exactos para activar la campaña real

Solo cuando §1 R-01 y R-05 a R-16 estén decididas y §3 V-01 a V-08 estén cumplidas. **Cada paso lo autoriza el responsable por separado.**

**Paso 1. Congelar (B-6), en el repositorio, con autorización expresa.** Un incremento de código revisado:
1. Añadir las versiones reales a `REAL_PRODUCTION_INSTRUMENTS` y a `inventory_for(REAL)` (`domain/inventory.py`), con el texto final y su huella. Si se decide R-06, usar una instantánea H11 nueva.
2. Registrar cada versión real y la sintética que reproduce en la web (`REAL_TWINS` y `consentFor` de `instrument.ts`), sin ningún cambio visual.
3. Generar `docs/HERMES-RESEARCH-ANCHORS-REAL.json` con sus huellas. Hoy está vacío y el manifiesto se rechaza.
4. Repetir `scripts/research/check_real_profile.ps1` con las versiones congeladas en su gemelo de verificación, la regresión sintética, pytest, ruff, mypy y las pruebas web.

**Paso 2. Aceptar ADR-0033** y emitir el acta R1 (CP-09), con su código.

**Paso 3. Servidor (Azure, §6):**
1. Detener el piloto sintético: `THEMIS_PILOT_PROFILE` sin definir, y `sh deploy/pilot-s1/up.sh down`. Sus volúmenes se conservan o se destruyen según D-24. Los dos perfiles no conviven.
2. Exportar las variables del perfil real (`deploy/pilot-s1/azure/pilot.env.example`, bloque R1):
   ```sh
   export THEMIS_PILOT_PROFILE=real_r1 THEMIS_R1_ACT=<código del acta> THEMIS_R1_INSTRUMENT=<THM-INSTR-…>
   sh deploy/pilot-s1/up.sh up
   ```
   Crea `themis-research-r1` y `themis-r1-a`, con `themis_research_real`, los secretos en `deploy/pilot-s1/.secrets-r1/` y los respaldos en `backups-r1/`. Migra a `r0010`, aprovisiona las versiones congeladas y pasa la compuerta. **No abre ninguna campaña:** `/research` responde «no disponible».
3. Guardar sin conexión `RESEARCH_FORM_CODE_SECRET`, `RESEARCH_FORM_ORG_KEY` y `backup.pass` (R-14).

**Paso 4. Abrir la campaña, en el servidor, una persona y un rol por orden.** La campaña es la `RESEARCH_FORM_CAMPAIGN` de `.secrets-r1/research.env`. Cada persona exporta solo la contraseña de su rol, que se lee sin mostrarla:
```sh
C="docker compose -p themis-research-r1 --env-file deploy/pilot-s1/.secrets-r1/research.env \
   -f scripts/research/compose.yaml -f scripts/research/compose.integration.yaml \
   -f scripts/research/compose.h11-campaign.yaml -f scripts/research/compose.real.yaml --profile campaign"
stty -echo; read RESEARCH_CAMPAIGN_PASSWORD; stty echo; export RESEARCH_CAMPAIGN_PASSWORD
# Operador:
$C run --rm research-real-campaign configure --campaign <THM-CAMP-r1-…> --instrument <THM-INSTR-…> --selector H11-UED-SEL-1.0.0
$C run --rm research-real-campaign request-opening --campaign <THM-CAMP-r1-…>
# Aprobador (otra persona, su contraseña):
$C run --rm research-real-campaign authorize --campaign <THM-CAMP-r1-…> --act <código del acta R1>
$C run --rm research-real-campaign approve-opening --campaign <THM-CAMP-r1-…>
# Operador:
$C run --rm research-real-campaign apply-opening --campaign <THM-CAMP-r1-…>
unset RESEARCH_CAMPAIGN_PASSWORD
```
La base rechaza `apply-opening` si falta el acta, y `authorize` si no la ejecuta el aprobador.

**Paso 5. Comprobar sin responder.**
- Ejecutar `up.sh check` y `up.sh status` con el perfil real exportado.
- Comprobar que la apertura de `/research` muestra la hoja final.
- **No enviar respuestas de prueba al clúster real.** El recorrido completo se prueba antes en `real_check` (paso 1.4).
- Programar `up.sh backup` diario y la copia del `.gpg` fuera del servidor.

**Paso 6. Cierre.** Cerrar la campaña con `research-operate` y purgar según D-24 (MNE-12). Levantar un acta con huellas.

## 5. Verificación ejecutada en 041

Todo en proyectos desechables nuevos, que se eliminaron después. Solo respuestas fabricadas; ningún dato real de personas.

| Verificación | Resultado |
|---|---|
| `scripts/research/check_real_profile.ps1` (PostgreSQL 17, clúster `themis_research_realcheck`, dominio A desechable, proxy web en 127.0.0.1:13261) | **`failures=0`.** Migración, compuerta y arranque del perfil real; 24 comprobaciones de la base y de la apertura con roles; `check_form_http.py main` (33 comprobaciones) y `s1` (40) sobre `THM-CHECK-INSTR-S1-v0.4`; identificadores reales; AC-17; AC-18 en api, web y base; rechazo de un volcado de verificación en `themis_research_test` y `themis_research_real` |
| Regresión sintética sobre `r0010` (`check_withdrawal.ps1 -Regression`) | Conforme tras actualizar tres inventarios cerrados de las baterías (§5.1) |
| pytest de la API (repositorio montado en solo lectura) | 1 fallo y 33 errores, **los mismos exactamente que en `cddd1e7`** (análisis: «catálogo territorial no soportado por esta versión de análisis», anteriores a 041). Los 16 nuevos de `test_research_dataset_profile.py` y `test_research_form.py`, aprobados |
| ruff, ruff format y mypy estricto | Sin errores (src, tests y migraciones). En `scripts/research`, 3 avisos anteriores en archivos que 041 no toca |
| Pruebas web (`node --test`) | 120 aprobadas, 0 fallidas y 2 omitidas (el oráculo Python no está en la imagen web) |
| `npm run lint` y `npm run typecheck` | Sin errores. `next build` sin red: correcto |
| `backup.sh` (Git Bash y gpg, clústeres desechables en `r0010`) | **`failures=0`.** Respaldo cifrado; `restore-check` informa del perfil del volcado; un volcado sintético se rechaza en `themis_research_real`, que queda intacto, y se restaura en un clúster sintético; una base desconocida se rechaza |
| `up.sh` con `THEMIS_PILOT_PROFILE=real_r1` | Se niega sin acta, sin versión, con una versión `THM-CHECK-` o `SYN-`, en el ensayo local, con un perfil desconocido y, hoy, por no haber versiones congeladas |

### 5.1 Regresión sintética

Primera ejecución: tres fallos, todos de inventarios cerrados de las baterías que no conocían los objetos nuevos de `r0010`:
- `check_withdrawal.py` `test_11`: los registros protegidos contra TRUNCATE pasan de 14 a 15 con `ops.dataset_profile`;
- `check_postgres_extended.py` `test_function_execute_matrix`: `instrument.dataset_profile()` para app, operator, approver y backup;
- `test_ac09_closed_column_list`: las columnas de `ops.dataset_profile`.

Al corregirlos aparecieron dos omisiones **anteriores a 041**, que el primer fallo ocultaba:
- la columna `corpus.responses.organisation_ref` (029);
- `withdrawal.purge_failed_attempts` y `withdrawal.close_campaign` para el operador (027, `r0007`).

Se añadieron a las listas como lo que conceden esas migraciones, sin cambiar ningún permiso.

Segunda ejecución:
- batería de retiro (240 s), servicio real, `research-integration`, lotes, `check_gate.ps1` (con T10i, `r0009` rechazada), `check_archive.ps1` e instantáneas (670 s): **conformes**;
- `research-integration-extended`: un fallo (la omisión de 027);
- tras corregirlo, repetida en un proyecto nuevo: **55 pruebas, conforme**.

## 6. Azure for Students (preparado, sin crear nada)

**Condición del responsable:** gasto USD 0 y límite de gasto activo. Las condiciones del proveedor están **pendientes de verificación** al activar la cuenta.

1. **Activar la cuenta:**
   - verificar la elegibilidad;
   - confirmar que el crédito no pide tarjeta;
   - confirmar que el límite de gasto está activo y que la suscripción se desactiva al agotarse el crédito;
   - crear alertas de presupuesto al 25 % y al 75 %.
2. **Crear la máquina virtual en el portal:**
   - Ubuntu Server 24.04 LTS, 2 vCPU y 4 GB, y disco de 30 a 64 GB;
   - SSH con clave;
   - IP pública estática con etiqueta DNS;
   - en *Configuración avanzada → Datos personalizados*, pegar [`deploy/pilot-s1/azure/cloud-init.yaml`](../deploy/pilot-s1/azure/cloud-init.yaml), que prepara Docker, `journald` a 30 días, el cortafuegos y `/srv/h11`, sin secretos.
3. **Grupo de seguridad de red:** 22 solo desde su IP, 80 y 443.
4. **Custodia:** copiar por `scp` los cuatro archivos de custodia a `/srv/h11/` y dejarlos en solo lectura.
5. **Desplegar el piloto sintético:**
   - clonar la rama revisada;
   - copiar [`pilot.env.example`](../deploy/pilot-s1/azure/pilot.env.example) fuera del repositorio, completarlo y cargarlo;
   - ejecutar `sh deploy/pilot-s1/up.sh up`.

   Sin el acta de publicación (R-04), `up.sh` se detiene.
6. **Comprobar:** pasos 8 a 11 de la [guía del README §8](../deploy/pilot-s1/README.md).

El agente no crea la cuenta ni la máquina virtual y no contrata nada.

## 7. Qué no se hizo

- No se abrió ninguna recopilación real ni se usaron respuestas reales.
- No se cambiaron las preguntas, los textos ni el diseño de la portada o del formulario.
- No se tocaron el observatorio ni la clasificación.
- No se contrató ningún servicio, no se creó la máquina virtual y no se publicó nada.
- No se dieron por resueltas autorizaciones, licencias ni revisiones.
- No se repitieron auditorías históricas.
- `main` no cambió y no se hizo `push`.
