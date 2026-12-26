# THEMIS — Piloto S1 con el buscador nacional de organizaciones reales (028)

**Estado:** rama `work/her-11-sri`, sin integrar en `main`, **solo para R0/S0**. El piloto S1 queda **técnicamente desplegable con empresas reales**.

**Respuestas:** siguen siendo **sintéticas**. El perfil científico es el desechable (`RESEARCH_FORM_MODE=synthetic_test`, `themis_research_test`, códigos `SYN`) y rechaza la recopilación real.

**Sin desplegar ni publicar:** el catálogo solo se sirve en público con el acta de publicación, que no existe.

**Decisión:** [ADR-0030](adr/0030-catalogo-h11-en-campana-s1-piloto.md), propuesto e implementado con la autorización de 028. Sigue el trabajo de [027](PILOT-027-DECISIONS.md) y de [026](PILOT-026-READINESS.md).

## 1. Qué se hizo (un solo incremento)

| # | Petición | Resultado |
|---|---|---|
| 1 | Catálogo real en la campaña S1 | La migración `r0008_h11_selector` permite fijar `H11-UED-SEL-1.0.0` en una campaña S1; solo se guardan el código, el formato y el SHA-256. `open_form_campaign.py` lo acepta solo con el acta (`RESEARCH_FORM_H11_ACT`) y calcula la huella por bloques. El web ya cargaba un pin H11 y lo verifica por SHA-256 antes de usarlo |
| 2 | Almacenamiento según el contrato vigente | Sin cambios de contrato: la API, `admission.admit`, ADR-0027 (K02 y código de retiro) y el diccionario S1 (V18, P18, V20 y PAR) se reutilizan. El catálogo real usa los mismos códigos (`SYN-V18-*`, `SYN-V20-<sección>`). El corpus solo guarda códigos |
| 3 | Consentimiento específico de S1 | Hoja por capas **P-v0.2** (huella `47c8f21c…ad1d`):<br>- la fuente sustituye su marcador según el catálogo fijado («el Catastro RUC del Servicio de Rentas Internas (SRI), publicado como datos abiertos»);<br>- aviso de consumo de datos de unos 29 MB, con la recomendación de usar wifi;<br>- atribución en Q16.<br>Siguen pendientes los marcadores jurídicos (D-19, D-24, D-26) |
| 4 | Despliegue | `deploy/pilot-s1/` con `up.sh`, `compose.caddy.yaml`, `Caddyfile` y `README.md`. Reutiliza las mismas pilas que la prueba integral y solo añade Caddy. El web con el catálogo queda sin salida a la red, detrás del reenviador (D29-03 f). Caddy solo expone `/research`, `/research/retiro`, la API del formulario y la instantánea fijada, y marca cada petición como pública. `up.sh` se detiene sin `THEMIS_H11_PUBLICATION_ACT` |
| 5 | Prueba integral única | §2 |
| 6 | Privacidad e integridad | §3 |
| 7 | Condiciones pendientes | §5 |

## 2. Prueba integral (una sola ejecución, respuestas sintéticas)

`scripts/research/check_form.ps1 -Variant H11` (nuevo valor del ejecutor existente) sobre PostgreSQL 17 y la pila completa, en proyectos desechables nuevos que se eliminaron después. Campaña `SYN-CAMP-her06-*` con `SYN-INSTR-S1-v0.1` y el pin `H11-UED-SEL-1.0.0`.

| Fase | Resultado |
|---|---|
| Apertura de la campaña S1 con el catálogo real | Correcta |
| HTTP del canal A (apertura, eventos, admisión, K02, código, estado, retiro, rechazos y origen ajeno) | 31 comprobaciones, 0 fallos |
| HTTP de S1 con el catálogo real | 21 comprobaciones, 0 fallos:<br>- el pin coincide con la huella;<br>- los bytes servidos coinciden;<br>- `no-store` y `noindex`;<br>- `Host` ajeno rechazado;<br>- 7 rutas admitidas y 9 combinaciones incoherentes rechazadas, entre ellas el RUC o el nombre en lugar del tipo y un campo de identificador |
| Caída de la base y reintento con la misma K02 | 503 incierto; después `admitted` y `duplicate`. 0 fallos |
| Recorrido en Edge, escritorio | Todo correcto:<br>- hoja con la fuente del SRI y el aviso de datos, sin marcador de fuente;<br>- 18 pantallas hasta Q16;<br>- atribución visible;<br>- catálogo listo, 20 resultados;<br>- la confirmación solo muestra tipo y actividad;<br>- envío admitido por la API real y código de retiro mostrado;<br>- retiro recibido en `/research/retiro`;<br>- 0 peticiones a otros orígenes, 1 descarga del catálogo, el código nunca en una URL, sin almacenamiento ni cookies |
| Recorrido en Edge, móvil emulado (CPU 4 veces más lenta) | Igual de correcto; catálogo listo 9,5 s después de llegar a Q16 (el script llega en segundos; una persona tarda minutos) |

En la consola solo aparece el 404 de `favicon.ico`, que ya existía. No se abrió ninguna captura con datos reales: los scripts solo devuelven recuentos y valores lógicos.

## 3. Privacidad e integridad (comprobaciones indispensables)

Todas resultaron conformes, con 0 fallos en la fase `Finish` y las consultas adicionales:
- **K02:** guardada solo como huella de 32 bytes (12 de 12).
- **Campaña pausada:** no disponible y rechaza envíos.
- **AC-17:**
  - la API solo tiene `research_app`, el secreto de derivación y la variante;
  - el web no tiene ninguna variable `RESEARCH_*` y no está en la red científica.
- **Prueba 9:** la API rechaza las credenciales de migrador, operador y administrador.
- **AC-18:** sin claves, códigos ni respuestas en los registros de la API, el web y el clúster.
- **AC27-01:** ninguna línea por petición científica.
- **Corpus científico:**
  - 12 respuestas, todas con códigos;
  - 0 valores con forma de RUC y 0 valores largos;
  - V18 solo con códigos del diccionario;
  - el pin guarda el código, el formato y una huella de 64 caracteres, nunca el contenido.
- **D29-03 (f):** el web con el catálogo solo está en la red interna, sin puertos ni ruta por defecto. Solo el reenviador publica, en `127.0.0.1`.
- **Despliegue (configuración combinada con valores ficticios):**
  - el web queda sin puertos y solo en `backend`, sin `RESEARCH_*`, con el acta de publicación vacía;
  - Caddy, solo en `frontend`, publica 80 y 443;
  - `up.sh` pasa `sh -n`.
- **Regla de publicación:** las pruebas unitarias comprueban que, con la marca pública, el web no sirve la instantánea sin el acta de publicación.

**Pruebas afectadas:**
- **Web:** 96 de 96 pruebas de Node; `npm run lint` y `npm run typecheck` sin errores; `next build` correcto en la prueba integral.
- **Python:** Ruff y mypy estricto en los scripts tocados y en `src` y `tests`.

**No verificado:**
- el `Caddyfile` y `up.sh` en un VPS real, porque descargar Caddy es una operación de red externa;
- la actualización de un clúster r0006 o r0007 existente a r0008.

## 4. Cómo se despliega (cuando se autorice)

[`deploy/pilot-s1/README.md`](../deploy/pilot-s1/README.md). La orden es una sola, `sh deploy/pilot-s1/up.sh up`, con el dominio, la carpeta del catálogo en el servidor y las dos actas.

**Costo:** el del VPS de la decisión B-1, de unos 6 a 8 € al mes, más el dominio.

## 5. Condiciones pendientes para autorizar participantes reales (lista consolidada)

> **033:** registro histórico. La lista vigente es [R1-LAUNCH-CONDITIONS.md](R1-LAUNCH-CONDITIONS.md).

Ninguna puede resolverla un agente, salvo la parte técnica del grupo D, una vez tomadas las decisiones.

**A. Autorizaciones del responsable**
1. **Acta de publicación del catálogo H11** (`THEMIS_H11_PUBLICATION_ACT`): publicar las 576 201 organizaciones para cada participante, con la atribución definitiva (L-1) y la versión anclada.
2. **Aceptación formal de ADR-0030** y de este registro.
3. **B-1:** alojamiento y dominio; contratar exige autorización expresa.
4. **Decisiones de 027** (§4): B-3 (aprobador CP-12 y plazo de retiro), B-4 (parámetros, SBU y cantón), B-5, B-6 (congelar la versión del texto) y B-7 (CIIU).
5. **Autorización de R1** (CP-09) y preregistro (CP-04).

**B. Revisiones externas** (camino crítico)
6. **Ética (D-25)**, con la hoja S1 P-v0.2.
7. **Jurídica (D-26, D-24, CP-18):**
   - responsable del tratamiento y canal de derechos;
   - base de licitud;
   - plazos de retiro, conservación y respaldos;
   - transferencia internacional según la ubicación del servidor;
   - texto de los marcadores;
   - publicación del catálogo y su licencia.
8. **Fase cognitiva CP-10** con S1, más una prueba con lector de pantalla (R-H6-4) y otra en un teléfono físico de gama baja (PIL-06).

**C. Instrumento**
9. **Congelamiento:** versiones de R1 sin el prefijo `SYN` para el instrumento S1, el consentimiento, el diccionario y la campaña, con la huella del texto final.
10. **Perfil de producción:** una base y un modo que no sean `themis_research_test` ni `synthetic_test`, más el ADR que habilite datos reales (Puerta B), porque hoy el código los rechaza a propósito.
11. **PA-16-F y PA-23** sobre la versión congelada; PP-14.

**D. Técnico, tras las decisiones**
12. **Selector:**
    - F29-M01: fijación del selector y su instrumento;
    - F29-M04 y M05;
    - V-04, V-10, V-11 (obligatorio con datos reales), V-12 a V-14;
    - verificación CIIU de las actividades registradas.
13. **MNE-12:**
    - purga según D-24 con `research-operate` (027);
    - rotación de los registros a 30 días (P10-10);
    - cuentas nominales (B-07);
    - respaldo cifrado diario;
    - ensayo de incidentes.
14. **Primer despliegue:** fijar el digest de Caddy y validar el `Caddyfile` y `up.sh` en el servidor (PIL-08); verificar CP-05, CP-17 y PA-24 en el canal real.
15. **R-E2-3, R-E2-5 y LIM-M10-5.**

## 6. Al backlog (no indispensable para hoy)

PIL-01 a PIL-06 (027), PIL-07 a PIL-10 y, nuevo:

| ID | Ítem | Prior. |
|---|---|---|
| PIL-11 | `favicon.ico` (hoy 404) | P3 |
| PIL-12 | Prueba de extremo a extremo de la marca pública con Caddy real | P1 en el primer despliegue |
