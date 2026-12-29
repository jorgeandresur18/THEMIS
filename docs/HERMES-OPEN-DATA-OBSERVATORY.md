# Observatorio laboral experimental con datos oficiales abiertos (HERMES, PROMPT 039)

- **Rama:** `work/hermes-open-data`, creada desde `ce765b1` (`work/ranking-prototype`). No está integrada en `main` ni en RC1 y no se ha publicado.
- **Estado:** prototipo local. Disponible en `http://127.0.0.1:13252/observatory`. El piloto RC1 no depende de él en ningún aspecto.
- **ADR:** [ADR-0034](adr/0034-observatorio-datos-abiertos.md), en estado *Propuesto*.
- **Fecha:** 2026-12-26.

> **039-A:** las organizaciones sociales (SUIOS, SDH 2022 y SGDPN) se documentan en [HERMES-OPEN-DATA-SUIOS.md](HERMES-OPEN-DATA-SUIOS.md).

## 1. Registro de la autorización (excepción limitada a AGENTS.md §4.6)

En el PROMPT 039, el responsable autorizó lo siguiente:
- descargar fuentes oficiales abiertas de los portales enumerados más abajo;
- custodiarlas fuera del repositorio;
- procesarlas y mostrarlas en un observatorio local.

Es una **excepción limitada** a la restricción de AGENTS.md §4.6 (no hacer consultas automatizadas a portales). Tiene estos límites:

| Límite | Alcance |
|---|---|
| Portales | Solo los oficiales enumerados en `research/observatory/hermes_obs/catalog.py` (`ALLOWED_HOSTS`): `appscvsmovil.supercias.gob.ec`, `www.ecuadorencifras.gob.ec`, `www.datosabiertos.gob.ec` y los hosts de descarga que esos portales declaran. |
| Modo | Descarga manual iniciada por una persona (`scripts/observatory/download-sources.ps1`). Sin tareas programadas ni recurrentes, sin servicios de pago ni cuentas. Agente de usuario identificable (`THEMIS-HERMES-observatorio/0.1`). Presupuesto: USD 0. |
| Sin confirmación por archivo | Sí. Si una fuente falla, se continúa con las demás y se conserva la última versión válida. |
| No autoriza | Consultas de RUC individuales, *scraping* de páginas de consulta, sistemas con credenciales, datos personales ni publicación. Tampoco cambia S1 v0.4, P-v0.8, la API ni la base científica de RC1, ni su configuración de despliegue. D-RK-01 a D-RK-06 siguen abiertas. |

Cada registro de adquisición lleva `authorization: "PROMPT-039"`.

## 2. Custodia

Raíz: `D:\H11-CUSTODIA\fuentes-abiertas\`. Fuera del repositorio, con una carpeta por fuente:
- `SCVS`, `ENEMDU\2026-11`, `ENEMDU\2025-ANUAL`, `REESS\2026-05`, `IESS`, `MDT` y `SRI\<versión>`;
- `manifests\`, con un manifiesto por fuente y `acquisition-log.jsonl`, que se va ampliando;
- `procesados\`, con las construcciones y `current.json`.

Además:
- No se toca `D:\H11-CUSTODIA\servir` (solo se leen, con su huella anclada, el catálogo y el mapa DPA 2026).
- No se toca la versión del RUC anclada a RC1 (`release-nacional`), que solo se lee para registrar diferencias.
- `.gitignore` excluye `research/observatory/out/`. Ningún original ni derivado está en el repositorio.

Cada manifiesto registra:
- la institución, el portal y la URL;
- la fecha de descarga y la de publicación (`Last-Modified` o metadato CKAN);
- el **periodo estadístico**, distinto de la descarga;
- el nombre, el tamaño, el SHA-256, el formato y la validación del archivo;
- la licencia y las restricciones, la cobertura y las limitaciones;
- tras el procesamiento, los registros, la firma del esquema, el estado de validación y la construcción.

## 3. Fuentes, licencias y exposición

| Fuente | Periodo estadístico | Registros procesados | Licencia | Exposición |
|---|---|---|---|---|
| SCVS, ranking empresarial (compañías y estados financieros) | Año fiscal 2025 (historial 2008–2025; las fichas muestran desde 2015) | 342.884 compañías; 1.660.776 estados financieros | Sin licencia formal; reutilización declarada «para reportes personalizados» | Local, con atribución; publicación no autorizada |
| INEC, ENEMDU mensual (tabulados) | Noviembre de 2026 (serie mensual de 111 periodos) | 9 indicadores × 111 periodos × 5 desagregaciones | CC BY 4.0 (pie de página del portal) | Local |
| INEC, ENEMDU anual (tabulados) | Año 2025 (2018–2025; sin 2020 comparable) | 1.400 estimaciones (8 indicadores, nacional y 24 provincias) | CC BY 4.0 | Local |
| INEC, REESS (tabulados de la edición de mayo de 2026) | 2026-05, cifras provisionales (definitivas hasta 2024-12; semidefinitivas entre 2025-01 y 2025-06) | 26.752 celdas | CC BY 4.0 | Local |
| IESS, afiliados activos | Corte 2026-11 (25 meses, de 2024-11 a 2026-11) | 25 meses | CC BY (CKAN) | Local |
| SRI, catastro del RUC por provincia | Versión 2026-12-01 | 576.199 sociedades; 7.751.100 filas de personas naturales descartadas sin guardarse | CC BY (CKAN) | Local |
| MDT, contratos vigentes en el SUT | Etiqueta «2026 diciembre» (corte no declarado) | 10.704 filas | **Licencia no declarada** (CKAN vacío) | **Solo custodia**: el agregado va a `custody-only/` y la web nunca lo lee |

## 4. Validaciones realizadas (construcción 20261226T183817Z)

**Integridad**
- Todos los archivos tienen SHA-256 y validación por formato. Se comprueba que no se haya recibido un HTML en lugar del archivo y que PDF y ZIP no estén truncados (`%%EOF`, CRC).
- Se compara el tamaño anunciado con el recibido.
- Resultado: 0 fallos.

**ENEMDU mensual**
- Las cifras del Boletín de noviembre de 2026 (transcritas en `BULLETIN_2026_11`) coinciden con los tabulados: participación global 63,5; empleo adecuado 41,3 (52,2 urbano y 20,5 rural); desempleo 2,8; informal 51,8; y el resto de las comprobaciones.

**ENEMDU anual**
- El cuadro «2. Territorio» coincide con «1. Estimadores» en las 1.400 comparaciones (0 discrepancias).

**REESS**
- Provincias más las filas sin provincia (doméstico, Seguro Social Campesino, no ubicadas) = «Total Empleo registrado».
- Masa salarial de hombres + mujeres = total.
- Plazas ≥ empleo.

**IESS**
- La suma de los regímenes y la de mujeres más hombres son iguales al total en los 25 meses.
- Sin meses duplicados.

**SCVS**
- 0 expedientes duplicados y 0 compañías-año duplicadas.
- 14.428 filas del ranking sin compañía en `bi_compania`.
- 3.076 RUC omitidos por no tener forma de RUC de sociedad (13 dígitos y tercer dígito 6 o 9).
- 152 RUC compartidos por varios expedientes. No se enlazan con el SRI.
- 2 compañías declaran más de 100.000 empleados. Se muestran con aviso de posible error de captura y no se corrigen.

**SRI**
- Un solo esquema en las 24 provincias. 2 filas rechazadas por ancho.
- 392 ubicaciones sin código DPA, que no se infieren (por ejemplo, la parroquia Borbón publicada como cantón, o «ELECTRÓNICO»).
- Frente a la versión anclada a RC1 (`SRI-2025-08-04_2026-08-07`), por RUC exacto:

  | Comparación | Sociedades |
  |---|---|
  | En ambas | 576.199 |
  | Solo en la anclada | 2 |
  | Solo en la nueva | 0 |
  | Con cambio del indicador activo | 0 |

  La versión publicada el 2026-12-01 no muestra cambios observables respecto a la anclada.

**MDT** (solo custodia)
- El detalle suma el total publicado (1.313.184 contratos).
- 7 etiquetas de provincia («AZUAY (REGIMEN COSTA)», «COSTA», etc.) quedan sin código, sin inferencia.

## 5. Reglas de presentación que el código hace cumplir

- **ENEMDU mensual:** solo nacional, urbana y rural; nunca provincial. La provincia usa la ENEMDU anual, con intervalo de confianza y CV publicados. Un CV > 15 % se marca como «precisión baja» y no se colorea: es una **convención de lectura de THEMIS, no oficial**.
- **Unidades:** personas (empleo registrado) y plazas son unidades distintas y no se suman. Los empleados declarados a la SCVS no equivalen a afiliados al IESS. El empleo registrado del REESS (con el Seguro Social Campesino) no equivale a los afiliados del IESS.
- **Sin derivaciones prohibidas:** no se calcula ninguna tasa de no afiliación por diferencia, ni se infieren mora ni ilegalidad.
- **Derivados propios:** la brecha salarial (H−M)/H y la variación interanual del empleo registrado se rotulan «derivado por THEMIS».
- **Ingreso laboral y cobertura de seguridad social** de las personas con empleo (ENEMDU): **pendientes**. No hay tabulado oficial ni definición en la sintaxis oficial (`Sintaxis_anual_2025.zip`), y no se calculan con una definición propia.
- **Modelo empresarial:** la SCVS y la sociedad del SRI se enlazan solo por RUC exacto y único.
  - Sin datos personales: ni cédulas, teléfonos, direcciones ni representantes.
  - Sin emparejamientos aproximados ni valores completados.
  - Un valor ausente se muestra «Sin dato», nunca cero.
  - Las cifras financieras son las declaradas y no permiten inferir incumplimientos.
- **Tres conjuntos separados:** (1) datos oficiales, en este observatorio; (2) respuestas del estudio, aún inexistentes, por lo que los indicadores THEMIS aparecen como «Pendiente de datos del estudio»; (3) datos sintéticos, solo en la demostración aislada 038 (`/ranking-prototype`), que nunca se enlaza con organizaciones reales. Ninguna de las 5.592 respuestas sintéticas ni de las respuestas piloto se vincula con una organización real.
- **Preparación neutrosófica:** cada ficha registra seis componentes de evidencia por separado: calidad, ausencias, discrepancias, cobertura, incertidumbre y compatibilidad temporal. No hay función T/I/F ni puntuación global (RB-13).

## 6. Indicadores disponibles

**Panorama laboral**
- ENEMDU mensual: participación global, empleo bruto, adecuado, subempleo, no remunerado, otro no pleno, desempleo, sector formal e informal.
- REESS: empleo registrado, plazas, salario promedio por sexo, brecha (derivada) y masa salarial.
- IESS: afiliados por régimen, sexo y edad.
- Tejido empresarial: SCVS por segmento y sociedades activas en el RUC.
- Sectores CIIU 4.1: REESS y SCVS, juntos pero sin combinarse.

**Explorador territorial**
- Por provincia: los 8 indicadores de la ENEMDU anual; empleo registrado, plazas y variación interanual (REESS); compañías con estado financiero (SCVS).
- Por provincia y cantón: sociedades activas (SRI).
- El mapa de píxeles incluye Galápagos, con buscador, tablas, comparación de hasta tres provincias y estados «Sin dato» y «Precisión baja».

**Explorador empresarial**
- 580.170 organizaciones: 338.913 en la SCVS y en el SRI, 3.971 solo en la SCVS y 237.286 solo en el SRI.
- Filtros por razón social o RUC, provincia, cantón, sección CIIU, segmento, fuente y estado en el RUC.
- Paginación en el servidor (el navegador nunca descarga el índice completo).

## 7. Procesamiento reproducible

Todo el procesamiento usa Python con la biblioteca estándar, en `research/observatory/hermes_obs`:
- **Adquisición y validación** (`acquire`, `validate`): SHA-256. Si un recurso falla, se conserva su versión válida anterior (`kept_previous`).
- **Normalización por fuente:** `enemdu`, `reess`, `iess`, `mdt`, `scvs` y `sri`.
- **Construcción** (`build`):
  - importación incremental (una fuente con huellas de entrada sin cambios reutiliza su resultado);
  - detección de cambios de esquema;
  - última versión válida por fuente si una falla;
  - puntero atómico `current.json` y conservación de las 3 últimas construcciones.
- **Ensamblado** (`assemble`): agregados ligeros e índice consultable en el servidor.

## 8. Cómo actualizar

```powershell
& .\scripts\observatory\update-data.ps1          # descarga, valida, procesa (incremental)
& .\scripts\observatory\update-data.ps1 -SkipDownload   # solo reprocesa lo ya custodiado
& .\scripts\observatory\start-observatory.ps1 [-Rebuild]  # http://127.0.0.1:13252/observatory
& .\scripts\observatory\stop-observatory.ps1
```

El servidor solo recibe sus propias variables: `THEMIS_WEB_PORT`, `THEMIS_OBSERVATORY_DATA_DIR` y `THEMIS_OBSERVATORY_TERRITORY_DIR`. Ninguna es del piloto, de sus secretos, del perfil público ni de las actas H11.

## 9. Pendientes estrictamente necesarios

1. **Licencias.**
   - SCVS: confirmar las condiciones formales de reutilización antes de cualquier publicación.
   - MDT: hasta que se declare la licencia, sigue solo en custodia.
2. **ENEMDU mensual:** significado de la marca «ENEMDU*», que el INEC asigna a 75 de los 111 meses (desde 2020-09), pendiente de verificación con el INEC.
3. **Ingreso laboral y cobertura de seguridad social** (ENEMDU): requieren un tabulado oficial o una definición operativa oficial.
4. **Calidad del código:** Ruff y mypy no están instalados en el equipo (Docker no estaba en ejecución). Las pruebas de `pytest` y `node --test` pasan, pero Ruff y mypy deben ejecutarse antes de integrar.
5. **ADR-0034:** aceptación formal pendiente.

## Apéndice: archivos descargados

Rutas relativas a `D:\H11-CUSTODIA\fuentes-abiertas\`. Las huellas completas están en los manifiestos.

#### SCVS (8 archivos, 446.0 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `SCVS/reporte.html` | condiciones |  | 22.469 | `c100809d5ff6a619` | no declara |
| `SCVS/bi_compania.csv` | datos |  | 53.398.888 | `c4f7239225d591ee` | no declara |
| `SCVS/bi_segmento.csv` | diccionario |  | 112 | `0caa8bb9a58dc08d` | no declara |
| `SCVS/bi_ciiu.csv` | diccionario |  | 402.466 | `4b42e75c59408901` | no declara |
| `SCVS/bi_ranking.csv` | datos |  | 373.356.651 | `ad29c7980199e7ac` | no declara |
| `SCVS/ranking_2025.xlsx` | datos |  | 18.087.337 | `0f01e577c720e98e` | no declara |
| `SCVS/referencia_indicadores.pdf` | metodologia |  | 622.533 | `100b38d305360e66` | no declara |
| `SCVS/indicadores_sector.csv` | datos |  | 115.846 | `90a08bcd93159314` | no declara |

#### ENEMDU-M (9 archivos, 11.8 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `ENEMDU/2026-11/empleo-noviembre-2026` | condiciones |  | 111.041 | `9b13836d322480fe` | no declara |
| `ENEMDU/2026-11/202611_Tabulados_Mercado_Laboral_CSV.zip` | tabulados |  | 98.854 | `d7fb6df6f179d4d7` | 2026-12-15 |
| `ENEMDU/2026-11/202611_Tabulados_Mercado_Laboral_EXCEL.XLSX` | tabulados |  | 1.209.003 | `9d80dde074ed5a8e` | no declara |
| `ENEMDU/2026-11/2_BDD_DATOS_ABIERTOS_ENEMDU_2026_11_CSV_FINAL.zip` | datos |  | 1.533.672 | `5cb23025b0749911` | 2026-12-21 |
| `ENEMDU/2026-11/202611_Diccionario_de_variables_ENEMDU.zip` | diccionario |  | 36.252 | `aa454db5bad8f93a` | 2026-12-15 |
| `ENEMDU/2026-11/202611_Guia_de_usuario_BDD_ENEMDU.pdf` | documentacion |  | 4.633.436 | `0126bbc890ac7315` | no declara |
| `ENEMDU/2026-11/202611_Metodologia_ENEMDU.pdf` | metodologia |  | 1.425.537 | `a0e8fb72b0db40a2` | no declara |
| `ENEMDU/2026-11/202611_Diseno_Muestral_ENEMDU.pdf` | metodologia |  | 1.742.308 | `1a78101bad0c5078` | no declara |
| `ENEMDU/2026-11/202611_Boletin_empleo.pdf` | documentacion |  | 987.586 | `fe41a0b43c3cb38c` | no declara |

#### ENEMDU-A (10 archivos, 26.3 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `ENEMDU/2025-ANUAL/enemdu-anual` | condiciones |  | 72.080 | `0ad594b92e7870ba` | no declara |
| `ENEMDU/2025-ANUAL/ENEMDU_Tabulados_anual_2025-CSV.zip` | tabulados |  | 140.641 | `1cec576fbf544e0d` | 2026-02-25 |
| `ENEMDU/2025-ANUAL/ENEMDU_Tabulados_anual_2025-EXCEL.zip` | tabulados |  | 3.454.843 | `f969666762d3ab4b` | 2026-02-26 |
| `ENEMDU/2025-ANUAL/2_BDD_DATOS_ABIERTOS_ENEMDU_2025_CSV.zip` | datos |  | 13.860.758 | `a2dc06b14b84ac29` | 2026-02-27 |
| `ENEMDU/2025-ANUAL/Diccionario_de_variables.zip` | diccionario |  | 37.905 | `ec8d257e7012de02` | 2026-02-24 |
| `ENEMDU/2025-ANUAL/Guia_de_usuario_BDD_ENEMDU_anual_2025.pdf` | documentacion |  | 4.092.072 | `830436421a6e79e4` | no declara |
| `ENEMDU/2025-ANUAL/Disenio_Muestral_ENEMDU_Anual_enero-diciembre_2025.pdf` | metodologia |  | 1.815.578 | `0f11aa422597ea2a` | no declara |
| `ENEMDU/2025-ANUAL/Boletin_tecnico_anual_enero-diciembre_2025.pdf` | documentacion |  | 753.685 | `1e6561f8126299b9` | no declara |
| `ENEMDU/2025-ANUAL/Sintaxis_anual_2025.zip` | metodologia |  | 6.438 | `873049c52eec09ac` | 2026-02-23 |
| `ENEMDU/2025-ANUAL/Principales_resultados_de_Mercado_Laboral_y_Pobreza_Anual_2025.pdf` | documentacion |  | 2.049.376 | `d752770ac3486900` | no declara |

#### REESS (9 archivos, 456.0 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `REESS/2026-05/registro-empleo-seguridad-social` | condiciones |  | 85.602 | `0e9ad9b452a2baf7` | no declara |
| `REESS/2026-05/05_2026_REESS_Tabulados_CSV.zip` | tabulados |  | 6.606.608 | `39a7fa425d363488` | 2026-07-13 |
| `REESS/2026-05/05_2026_REESS_Tabulados_Excel.zip` | tabulados |  | 23.134.933 | `f4e5e800e9613a56` | 2026-07-13 |
| `REESS/2026-05/05_2026_REESS_Diccionario_Variable.xlsx` | diccionario |  | 1.049.721 | `f193f271b511e397` | no declara |
| `REESS/2026-05/05_2026_REESS_Guia_uso_BDD.pdf` | documentacion |  | 950.302 | `30bc61a5fdf614a7` | no declara |
| `REESS/2026-05/05_2026_Boletin_REESS.pdf` | documentacion |  | 2.086.860 | `ccc80f848778e184` | no declara |
| `REESS/2026-05/04_2026_REESS_Metodologia.zip` | metodologia |  | 3.569.273 | `42be5c992c0a194e` | 2026-06-15 |
| `REESS/2026-05/04_2026_REESS_Fichas_Indicadores.zip` | metodologia |  | 2.510.808 | `bf11d3df07acab1c` | 2026-06-10 |
| `REESS/2026-05/202507_202605_REESS_MENSUAL_BDD_PROVISIONALES.zip` | datos |  | 415.962.979 | `95c502bea2048b48` | 2026-07-27 |

#### IESS (26 archivos, 0.1 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `IESS/dd_iess_ayc-001-v1.ods` | diccionario |  | 4.379 | `904a14c2ae2748e1` | 2021-08-27 |
| `IESS/2024-12-09-reporte-estadistico-noviembre-2024.csv` | datos | 2024-11 | 3.071 | `a4a97299c2fb4e2c` | 2024-12-26 |
| `IESS/reporte-estadistico-afiliados-diciembre-2024.xlsx` | datos | 2024-12 | 20.322 | `989b13f57f228adf` | 2025-01-17 |
| `IESS/reporte-estadistico-afiliados-enero-2025.csv` | datos | 2025-01 | 2.865 | `88b3a337ededa167` | 2025-02-14 |
| `IESS/reporte-estadistico-febrero-2025.csv` | datos | 2025-02 | 3.045 | `96d6f235922f7650` | 2025-03-14 |
| `IESS/reporte-estadistico-afiliacion-marzo-2025.csv` | datos | 2025-03 | 3.037 | `d18f2f914bec6faf` | 2025-04-09 |
| `IESS/reporte-estadistico-abril-2025.xlsx` | datos | 2025-04 | 20.214 | `05bfb7514b7aabae` | 2025-05-26 |
| `IESS/reporte-datos-estadisticos-mayo-2025-.csv` | datos | 2025-05 | 3.035 | `90de64a9c6675bdf` | 2025-06-06 |
| `IESS/reporte-estadistico-junio-2025.csv` | datos | 2025-06 | 3.038 | `12d1a26823d18eb7` | 2025-08-05 |
| `IESS/reporte-estadistico-julio-2025.csv` | datos | 2025-07 | 3.041 | `1ddcd9f5dc8a0fda` | 2025-08-05 |
| `IESS/reporte-estadistico-agosto-2025.csv` | datos | 2025-08 | 3.051 | `bdd413ae0df0ccb4` | 2025-09-23 |
| `IESS/reporte-estadistico-septiembre-2025.csv` | datos | 2025-09 | 3.048 | `b965c36827f961fc` | 2025-10-15 |
| `IESS/reporte-estadistico-octubre-2025.csv` | datos | 2025-10 | 3.049 | `f2d2dfce86c4c9ac` | 2025-11-14 |
| `IESS/2025-12-12-reporte-estadistico-nov-2025.csv` | datos | 2025-11 | 3.051 | `9c70017c15b0c744` | 2025-12-12 |
| `IESS/reporte-estadisticos-afiliacion-diciembre-2025-.csv` | datos | 2025-12 | 3.045 | `0bff28a171536007` | 2026-01-22 |
| `IESS/reporte-estadistico-enero-2026.csv` | datos | 2026-01 | 2.939 | `7f86d446e792303e` | 2026-03-02 |
| `IESS/reporte-datos-estadisticos-febrero-2026.csv` | datos | 2026-02 | 2.935 | `e8a20a8b3784d50d` | 2026-03-30 |
| `IESS/reporte-estadistico-afiliacion-marzo-2026.csv` | datos | 2026-03 | 2.935 | `88582ffaa56a88ba` | 2026-04-13 |
| `IESS/reporte-estadistico-afiliacion-abril-2026.csv` | datos | 2026-04 | 3.036 | `05d3cb2d2b956828` | 2026-05-15 |
| `IESS/reporte-estadistico-mayo-2026-.csv` | datos | 2026-05 | 3.036 | `89580c81d845491e` | 2026-06-30 |
| `IESS/reporte-estadistico-junio-2026.csv` | datos | 2026-06 | 3.038 | `b19743a96e9a5081` | 2026-07-28 |
| `IESS/reporte-estadistico-julio-2026.csv` | datos | 2026-07 | 3.254 | `fba1de2f1a07ceae` | 2026-08-14 |
| `IESS/reporte-estadistico-agosto-2026-.csv` | datos | 2026-08 | 3.232 | `8667919215e9401e` | 2026-09-09 |
| `IESS/reporte-estadistico-septiembre-2026-.csv` | datos | 2026-09 | 3.052 | `57203939efcafc3f` | 2026-10-15 |
| `IESS/reporte-estadistico-octubre-2026.csv` | datos | 2026-10 | 3.055 | `dc2c121efdb53de7` | 2026-11-16 |
| `IESS/afiliados_activos_iess_periodo_noviembre_2026_rev00.csv` | datos | 2026-11 | 3.075 | `2f4d6c21383211d0` | 2026-12-15 |

#### MDT (5 archivos, 1.4 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `MDT/ficha-metodologica-contratos.pdf` | metodologia |  | 186.122 | `ef560b7c09ba5878` | 2023-01-18 |
| `MDT/ficha-metodologica_-contratos.pdf` | metodologia |  | 186.122 | `ef560b7c09ba5878` | 2023-01-18 |
| `MDT/mdt_contratosvigentessistemaunicotrabajo_2026diciembre.csv` | datos |  | 1.034.223 | `89827b7742b06220` | 2026-12-16 |
| `MDT/mdt_contratosvigentessistemaunicotrabajo_dd_2021octubre.ods` | diccionario |  | 5.065 | `aad793cc909aa6d6` | 2022-01-21 |
| `MDT/mdt_contratosvigentessistemaunicotrabajo_pm_2021agosto.ods` | metodologia |  | 4.778 | `505e53fe7933e5f1` | 2021-08-27 |

#### SRI (26 archivos, 618.7 MB)

| Archivo | Papel | Periodo | Tamaño (bytes) | SHA-256 (16 primeros) | Publicado en el portal |
|---|---|---|---:|---|---|
| `SRI/2026-12-01/SRI_RUC_Bolivar.zip` | datos |  | 6.028.184 | `67e581c20ec83e8a` | 2026-12-01 |
| `SRI/2026-12-26/SRI_RUC_DD.xlsx` | diccionario |  | 21.870 | `b3440164c8be6d7c` | 2022-09-27 |
| `SRI/2026-12-26/SRI_RUC_PM.xlsx` | metodologia |  | 24.212 | `d329413ebeb2cad6` | 2022-09-27 |
| `SRI/2026-12-01/SRI_RUC_Cañar.zip` | datos |  | 7.062.962 | `70689a0039e99f0f` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Carchi.zip` | datos |  | 5.513.466 | `a7e593b9120bef33` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Chimborazo.zip` | datos |  | 16.748.357 | `95e061f7d70a86d4` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_El_Oro.zip` | datos |  | 23.841.327 | `e9071afb659b99e0` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Cotopaxi.zip` | datos |  | 14.001.261 | `b29381d20b802802` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Santo_Domingo.zip` | datos |  | 19.733.493 | `d2002d57af3b9a03` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Tungurahua.zip` | datos |  | 22.590.030 | `306086b2da4f5c55` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Zamora_Chinchipe.zip` | datos |  | 4.750.084 | `1914a1bb170b9fe2` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Santa_Elena.zip` | datos |  | 9.562.200 | `66e687d4c6176f93` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Pastaza.zip` | datos |  | 4.417.812 | `ac9d8a8a51598311` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Orellana.zip` | datos |  | 6.365.381 | `06e31a0e365ebef0` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Napo.zip` | datos |  | 4.162.806 | `1b1e0d80774d9283` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Morona_Santiago.zip` | datos |  | 5.746.817 | `94658a1390583840` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Manabi.zip` | datos |  | 47.123.046 | `5a9d4b04d1a9fa8b` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Los_Rios.zip` | datos |  | 22.493.406 | `75f2496e16f508bd` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Loja.zip` | datos |  | 18.358.793 | `8ff7794fb53d2931` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Imbabura.zip` | datos |  | 17.619.234 | `0d5c1ae6c9771a19` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Galapagos.zip` | datos |  | 2.035.465 | `2cc9e65d8efbdb18` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Esmeraldas.zip` | datos |  | 16.069.456 | `96fe31c382706014` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Sucumbios.zip` | datos |  | 8.098.651 | `468cf4c94985f00b` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Azuay.zip` | datos |  | 29.846.797 | `1deb71f7022ef6d5` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Guayas.zip` | datos |  | 149.475.944 | `78a96d149e7e98e2` | 2026-12-01 |
| `SRI/2026-12-01/SRI_RUC_Pichincha.zip` | datos |  | 157.031.168 | `7b560761eb41dadf` | 2026-12-01 |
