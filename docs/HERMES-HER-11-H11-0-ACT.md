# THEMIS — Acta H11-0 de HER-11: alcance, comprobación de metadatos y pendientes previos a la descarga

**Estado:** **preparada en 025-A; firma del responsable pendiente.** Recoge las decisiones de PROMPT 025 y 025-A.
- **No autoriza** la descarga del catastro, la Puerta B ni la implementación del modo H11.
- **Rama:** `work/her-11-sri`, desde `main` en `45041f9`, sin integrar.
- **ADR:** [ADR-0029](adr/0029-modo-h11-prueba-local-fuente-real.md), *Propuesto*.
- **Sustituye en lo pertinente a:** la [preparación de HER-11](HERMES-HER-11-PREPARATION.md) (§2, §4 y §5).
- **Referencias jurídicas:** las que se citan quedan **pendientes de verificación** (D-26).

## 1. Decisiones del responsable (025 y 025-A)

| ID | Decisión |
|---|---|
| H0-01 | **Alcance reducido:** buscador local, una provincia, P1, sin campaña, sin persistencia científica y sin participantes reales |
| H0-02 | **Provincia provisional:** Los Ríos (D-H11-1, provisional) |
| H0-03 | **Autorizado y ejecutado:** descargar y examinar solo el diccionario y los metadatos oficiales; preparar esta acta y ADR-0029; crear `work/her-11-sri`; definir el contrato mínimo y sus pruebas sintéticas |
| H0-04 | **Valores de tipo:** solo con respaldo documental; nada de inferencias por los dígitos del RUC |
| H0-05 | **Entorno sintético ordinario:** intacto. El modo H11 futuro debe estar aislado, limitado a `localhost` y deshabilitado por defecto |
| H0-06 | **Sin autorizar:** registros reales, la Puerta B, R1, PostgreSQL, campañas y proveedores automáticos |

**Consecuencia de H0-01.** Sin persistencia no se usa `ued_store`, así que V-04 y V-11 ya no condicionan esta prueba (paso H11-1 de la preparación). Siguen abiertos para cualquier uso con la base del directorio.

## 2. Metadatos oficiales examinados (25-12-2026)

Se descargaron fuera del repositorio y del Drive de la memoria. Son documentos de metadatos y no contienen registros de contribuyentes.

| Archivo | Origen | Identificador | SHA-256 |
|---|---|---|---|
| `SRI_RUC_DD.xlsx` | Enlace «Diccionario de variables Estadística Catastro» de `sri.gob.ec/datasets`, el mismo que el recurso `SRI_RUC_DD` del portal nacional | DD-08-2022-V01 | `b3440164c8be6d7c50190544dcf14ad30a1f7bccba48289fb15d7bb437b4a717` |
| `SRI_RUC_PM.xlsx` | Recurso `SRI_RUC_PM` de la ficha de Los Ríos en `datosabiertos.gob.ec` | PM-08-2022-V01 | `d329413ebeb2cad670a08ffa841b5e62ecfe3099eeb2ba61d0b9b390519995f7` |
| `SRI_Diccionario_Catastro.xlsx` | Enlace «Diccionario de variables RUC» de `sri.gob.ec/datasets` | DD-05-2021-V01 | `65e5c1a37f0e5581307fd34fc05feb535104d5b9d68cad895b753f093e744633` |

**Hallazgos:**
1. **Etiquetas cruzadas.** En `sri.gob.ec/datasets`, el enlace rotulado «Diccionario de variables RUC» lleva al diccionario del dataset *Inscripciones y cierres* (DD-05-2021-V01). El diccionario del catastro del RUC es el rotulado «Estadística Catastro» (DD-08-2022-V01).
2. **Columnas.** DD-08-2022-V01 describe 21 columnas, las de `RAW_COLUMNS` en `themis.hermes.ued.sri_ruc`. En el diccionario, `RAZON_SOCIAL` lleva un espacio inicial; el contrato recorta los nombres de columna.
3. **Valores no documentados.** `TIPO_CONTRIBUYENTE` («Descripcion Tipo de contribuyente», texto de 10 a 17 caracteres) **no enumera sus valores**. Tampoco los enumeran `ESTADO_CONTRIBUYENTE` (de 6 a 10), `ESTADO_ESTABLECIMIENTO` (3) ni `CLASE_CONTRIBUYENTE`. Tampoco se documenta el formato de `CODIGO_CIIU` (de 7 a 9). **No hay respaldo documental para separar las sociedades de las personas naturales.**
4. **Inconsistencia.** `NUMERO_ESTABLECIMIENTO` figura con longitud 1, lo que no casa con un número de establecimiento de varias cifras. No se usa.
5. **Metadato:**
   - licencia **CC-BY-4.0**, frente a la ficha web, que solo dice «Creative Commons Attribution»;
   - actualización mensual;
   - «Anonimización: No»;
   - responsable: el buzón de servicios digitales del SRI publicado en la ficha;
   - creación: 8-9-2022 (número de serie de Excel 44812).
6. **Ficha de Los Ríos:** actualización del 7-8-2026; el CSV se distribuye comprimido en ZIP. Ni la codificación ni el delimitador están documentados.

## 3. Pendientes previos a la descarga del catastro (lista única)

Ninguno está resuelto. Los que tienen ✱ bloquean la descarga. Los demás bloquean la importación o la prueba.

### 3.1 Licencia

| ID | Pendiente | Quién |
|---|---|---|
| L-1 | Fijar el texto de atribución: «Fuente: Servicio de Rentas Internas (SRI), Catastro RUC – Los Ríos, datos abiertos, CC BY 4.0, versión del ‹fecha›». Debe mostrarse en la página de la prueba | Responsable |
| L-2 | Registrar la discrepancia entre la ficha («Creative Commons Attribution») y el metadato («CC-BY-4.0»), y tomar el metadato como referencia | Responsable |
| L-3 | Dejar constancia de que la licencia regula la reutilización del conjunto y no sustituye a la normativa de protección de datos (pendiente de verificación, D-26) | Responsable |

### 3.2 Minimización

| ID | Pendiente | Quién |
|---|---|---|
| M-1 ✱ | **Valores oficiales de `TIPO_CONTRIBUYENTE`** que identifican a las sociedades y a las personas naturales, con su respaldo documental. Vías: (a) consulta escrita del responsable al buzón del SRI publicado en la ficha; (b) otra documentación oficial del SRI que el responsable aporte. **Sin M-1 no se descarga**, porque el archivo no podría minimizarse sin inferir | Responsable |
| M-2 | Valores oficiales de `ESTADO_CONTRIBUYENTE`, por la misma vía. Sin ellos, toda fila se rechaza por `invalid_value` | Responsable |
| M-3 | Formato de `CODIGO_CIIU`. Opcional: sin él, V20 queda «no derivada» | Responsable |
| M-4 | Codificación y delimitador del CSV. Hay que preguntarlo junto con M-1, o bien aceptar que el procedimiento de minimización solo examine la línea de cabecera y rechace cualquier cabecera que no sea exactamente la de DD-08-2022-V01 | Responsable |
| M-5 ✱ | **Procedimiento de minimización (D-H11-3):**<br>- lectura en flujo y comprobación de la cabecera exacta (21 columnas);<br>- descarte de las personas naturales leyendo antes que nada `TIPO_CONTRIBUYENTE`;<br>- rechazo total ante un valor de tipo desconocido;<br>- salida en UTF-8 con las 5 columnas de `SRI-RUC-CONTRACT-1`;<br>- solo recuentos y huellas por pantalla.<br>Se prueba con datos `SYN` y lo aprueba el responsable. **No está implementado** | Agente, previa autorización; aprobación del responsable |
| M-6 | Confirmar que la entrega minimizada de Los Ríos cabe en los límites del contrato (20 MB, 200 000 filas). Se mide en la minimización, antes de importar | Prueba |

### 3.3 Custodia

| ID | Pendiente | Quién |
|---|---|---|
| C-1 ✱ | **Ubicación (D-H11-2):** carpeta local fuera del repositorio, fuera de Google Drive y fuera de cualquier carpeta sincronizada (OneDrive incluido) | Responsable |
| C-2 ✱ | **Cifrado del disco.** El equipo usa Windows 11 Home, sin BitLocker. Hay que confirmar el cifrado del dispositivo o elegir una alternativa | Responsable |
| C-3 ✱ | **Conservación y borrado (D-H11-4).** Propuesta: borrar el ZIP, el CSV original, la entrega minimizada, la versión del catálogo y la instantánea al cerrar HER-11 y, en todo caso, en un plazo de 30 días desde la descarga, con constancia por huellas | Responsable |
| C-4 | **Evidencia admitida:** solo huellas, recuentos, tamaños y tiempos. Ningún nombre ni RUC en el repositorio, los registros, los commits ni la memoria de la colmena | Responsable y agente |

### 3.4 Tratamiento y autorizaciones

| ID | Pendiente | Quién |
|---|---|---|
| T-1 ✱ | **Excepción acotada a la Puerta B** (AGENTS.md §4.4): una provincia, P1, solo el buscador local, sin personas participantes ni publicación, con caducidad al cerrar HER-11. La Puerta B **no se abre** | Responsable |
| T-2 ✱ | **Autorización de la descarga manual** del ZIP de Los Ríos por el responsable (AGENTS.md §10), con su SHA-256, fecha y URL (40-7) | Responsable |
| T-3 | Aceptación de ADR-0029 | Responsable |
| T-4 ✱ | **Finalidad y riesgo.** Declarar que la finalidad es una prueba técnica del buscador. Aceptar expresamente que la revisión jurídica (D-26) y la compatibilidad de la finalidad (40-6) se aplazan a R1. Esto difiere de la preparación (§5, A-H11-1 y A-H11-2), que las exigía antes de ejecutar | Responsable |
| T-5 | Autorización de la implementación del modo H11 (ADR-0029 D29-03) y del ajuste del selector web | Responsable |
| T-6 | Confirmar que la lectura de fichas y la descarga de metadatos de esta fase caben en AGENTS.md §4.6 | Responsable |
| T-7 | Confirmar Los Ríos como provincia definitiva (D-H11-1) | Responsable |

## 4. Requisitos que corresponden a R1 y no a esta prueba

- La revisión jurídica completa (D-26), 40-6 y la Puerta B.
- 40-9, la [solicitud al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md) sobre descarga automatizada, y P2/P3.
- V-04, V-06, V-07 y V-11.
- La base del directorio (`0012`), las campañas S1, `r0006` y la K02.
- UX-05, CP-10, OV-06-12 (V18) y la accesibilidad.
- D-H11-5 (segunda versión), otras provincias y otras fuentes.
- El nombre comercial por establecimiento y la revisión de D28-07 a D28-10.

## 5. Trabajo hecho en `work/her-11-sri`

- `apps/api/src/themis/hermes/ued/sri_ruc.py`:
  - 21 columnas del diccionario, divididas en 5 conservadas y 16 descartadas;
  - contrato minimizado `SRI-RUC-CONTRACT-1` y su forma sintética `SYN-SRIRUC`;
  - vocabulario oficial `None`, con fallo cerrado;
  - mapeador.

  No está registrado en `PROVIDERS` ni hay ningún descriptor real.
- `apps/api/tests/test_hermes_ued_sri_ruc.py`: 11 pruebas solo con datos `SYN`.
- `test_hermes_ued.py`: el módulo nuevo se añade a la comprobación de adaptadores que no escriben.

## 6. Firma

Responsable: Ing. Jorge Andrés Urgilés — **pendiente**. Fecha: ‹pendiente›.
