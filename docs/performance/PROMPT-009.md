# PROMPT 009 — Rendimiento del directorio sintético

Alcance: HER-03 y HEP-03 para RNF-04 y el componente de carga de PA-08. La evaluación laboral de RNF-05 no forma parte de este ensayo.

## Reproducción

Desde `D:/THEMIS`, con las imágenes locales de ATLAS/DIKE/HERMES disponibles y los dos perfiles habituales en sus puertos documentados:

```powershell
python -B scripts/performance/run.py prompt-009-repeticion.json
& .\scripts\test-dike.ps1 -Http
python -B scripts/check-local.py
```

Usar un nombre JSON nuevo para cada repetición. Ejecutar la suite de regresión por separado de la carga. El ejecutor usa exclusivamente las imágenes locales (`--pull never`), sin publicar puertos en el proyecto de carga. Crea su propio proyecto, red, volumen y credenciales efímeras; elimina solo esos recursos. Antes y después lee las 36 sociedades de cada perfil habitual y compara SHA-256 de la respuesta JSON canónica.

## Catálogo e importación

`SYN-PERFORMANCE` 1.0.0 deriva las 100.000 sociedades de posiciones 1–100.000 con identificadores `SYN`, UUID deterministas y nombres generados `EMPRESA SINTÉTICA … S.A.`. La semilla `20261213` fija el orden de carga mediante la permutación `(i × 65537 + semilla) mod 100000 + 1`. Cada atributo se deriva de la posición; la distribución combina tres sectores, tres provincias y tres estados, con estado desconocido almacenado como nulo. El artefacto es CSV UTF-8 con cabecera, fin de línea LF y SHA-256 sobre los bytes exactos. El ejecutor regenera el archivo y compara las huellas; compara también todas las filas del CSV con las columnas generadas en PostgreSQL.

La carga masiva experimental usa `COPY` a una tabla de preparación desechable y `INSERT … SELECT …` transaccional a una réplica del esquema físico con columnas generadas y los mismos índices iniciales. La tabla de preparación se elimina después de verificarla. Se mide desde el inicio de `COPY` hasta el `COMMIT`, con tres cargas independientes sobre tablas truncadas; la generación, `ANALYZE` y las verificaciones quedan fuera de ese tiempo. El código y el límite de 1.000 filas de HER-02 permanecen intactos. Por ello, estos tiempos describen la carga de preparación en PostgreSQL, no una importación masiva por el endpoint de HERMES.

La réplica retiene su propia restricción de pertenencia y la vista de lectura se conecta a ella solo en el proyecto marcado como desechable. Se preservan las uniones de la vista, los permisos del rol de aplicación y las migraciones publicadas. El catálogo y los manifiestos operativos permanecen intactos.

## Metodología de las consultas

Se miden siete operaciones con la misma mezcla y los mismos parámetros en ambas vías: ID exacto, subcadena común normalizada, subcadena selectiva, subcadena sin coincidencias, filtros combinados, página profunda y ficha individual. Se comprueban conteos, orden, atributos, procedencia y un `404` fuera del catálogo. La búsqueda se mide con 1 y 10 clientes concurrentes, sin pausa entre operaciones, con tres repeticiones por grupo. Cada cliente calienta con una vuelta a las siete operaciones antes de sincronizar el inicio. En modo serial se miden 20 vueltas por repetición; a 10 clientes, cinco vueltas por cliente y repetición. El orden rota entre clientes y repeticiones.

- **SQL directo:** se capturan las sentencias SQLAlchemy y sus parámetros de las rutas reales. Se miden ejecución, transferencia y lectura de resultados con Psycopg; un listado cuenta como una operación e incluye `COUNT` y selección.
- **HTTP:** se mide desde la solicitud en una conexión persistente hasta la lectura y decodificación del JSON de FastAPI, en la red interna de Compose. No pasa por Next.js y no mide el navegador.
- **Estadística:** percentiles de rango más próximo sobre las latencias individuales reunidas de las tres repeticiones. Operaciones/s = operaciones completadas divididas entre la suma de los tiempos de pared de las repeticiones. El agregado de búsqueda reúne las seis consultas de listado; la ficha se reporta aparte.
- **Planes y recursos:** `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` de cada sentencia, fuera del intervalo cronometrado. `docker stats` toma muestras de CPU/memoria de PostgreSQL y FastAPI durante el experimento; 100% de CPU equivale aproximadamente a un núcleo y los picos entre muestras no son observables.

Se usaron imágenes ya construidas de la aplicación, PostgreSQL y dependencias fijadas. La caché de PostgreSQL/SO queda caliente tras carga, `ANALYZE`, comprobaciones y calentamiento. Las consultas repiten una mezcla fija y no incluyen escrituras concurrentes, cambios de reglas ni tráfico exterior. Los resultados caracterizan esta máquina y esta distribución; no son un compromiso de capacidad en producción.

## Regresión y controles de alcance

`scripts/test-dike.ps1 -Http`: **21 pruebas aprobadas** contra PostgreSQL, con subida de Alembic, reversión a `0001_atlas` y reaplicación hasta `0004_hermes_imports`. Pasaron las pruebas HTTP/SSR de identidad, directorio e importación HERMES con aislamiento entre los proyectos de prueba dev/demo. Ruff, formato Ruff, mypy de API, ESLint, TypeScript y la verificación de OpenAPI/tipos generados pasaron. Sigue apareciendo el aviso de deprecación de `httpx` en el cliente de pruebas. Este ensayo no agrega migraciones ni dependencias.

## Resultados observados — 2026-12-13 UTC

**RNF-04 cumplido en el entorno documentado:** p95 de búsqueda HTTP de **809,29 ms** con 100.000 filas y diez clientes concurrentes. Cada operación de búsqueda medida quedó por debajo de 2.000 ms en p95; la página profunda alcanzó 1.535,97 ms. [Evidencia JSON original](prompt-009-baseline.json): manifiesto, distribución, tiempos individuales, repeticiones, configuraciones, muestras de recursos y 13 planes completos. Ejecutor `ddf4ecd`; proyecto desechable `themis-performance-d77d4bf2f354`, eliminado al terminar.

SHA-256 del JSON publicado: `293df5e7528e23e13172adc8ea9b4f4f4bde331c2c0ee4740b5b79c2653f61fa`.

**Entorno:** Intel Core i7-10750H a 2,60 GHz (6 núcleos físicos, 12 hilos), Windows 11 build 26300, 15,82 GiB de RAM; Docker Desktop 29.10.1 con 12 CPU lógicas y 7,67 GiB visibles, sin cuotas adicionales por contenedor, Compose 5.8.1. PostgreSQL 17.12 (Alpine x86-64), Python 3.13.18, FastAPI 0.168.0, Psycopg 3.3.10, SQLAlchemy 2.1.10. PostgreSQL: `shared_buffers=128 MiB`, `work_mem=4 MiB`, `effective_cache_size=4 GiB`, `random_page_cost=4`, `max_connections=100`, `max_parallel_workers_per_gather=2`, JIT habilitado, `track_io_timing` deshabilitado. El JSON identifica las imágenes exactas.

**Dataset:** 100.000 UUID y 100.000 IDs `SYN` únicos, cero filas discrepantes frente al CSV y 3.703–3.704 sociedades en cada una de las 27 combinaciones. El CSV se generó en 0,753 s y ocupó 14.989.018 bytes. SHA-256 `18874edbe6da8aca1c8882e6a513ab6fb3245553ce88d75ca502f256f573a74b`. La relación ocupó 15,35 MiB de tabla y 11,46 MiB de índices, 26,81 MiB en total (28.114.944 bytes).

| Carga | `COPY` (s) | `INSERT` + `COMMIT` (s) | Total (s) | Filas/s |
|---|---:|---:|---:|---:|
| 1 | 1,086 | 2,944 | 4,031 | 24.809 |
| 2 | 0,610 | 2,771 | 3,382 | 29.570 |
| 3 | 0,665 | 2,479 | 3,145 | 31.801 |

### Latencia y rendimiento

| Vía | Clientes | Operaciones | Búsqueda p50 / p95 / p99 (ms) | Mezcla completa p50 / p95 / p99 (ms) | Operaciones/s |
|---|---:|---:|---:|---:|---:|
| SQL directo | 1 | 420 | 66,85 / 263,94 / 338,37 | 59,34 / 252,11 / 331,88 | 12,91 |
| SQL directo | 10 | 1.050 | 179,90 / 721,25 / 903,77 | 152,89 / 693,03 / 899,82 | 45,65 |
| API HTTP | 1 | 420 | 64,19 / 248,58 / 378,20 | 57,88 / 237,59 / 357,98 | 13,66 |
| API HTTP | 10 | 1.050 | 185,59 / 809,29 / 1.439,16 | 159,48 / 764,68 / 1.431,22 | 39,90 |

Cada celda siguiente muestra **p50 / p95 / p99 en ms** (60 muestras por operación con un cliente, 150 con diez):

| Operación | SQL, 1 | SQL, 10 | HTTP, 1 | HTTP, 10 |
|---|---:|---:|---:|---:|
| ID exacto | 2,50 / 3,83 / 14,53 | 3,53 / 20,55 / 30,39 | 7,20 / 9,73 / 15,24 | 34,82 / 100,02 / 137,11 |
| Subcadena común (100.000 coincidencias) | 83,80 / 164,99 / 189,07 | 247,73 / 410,75 / 504,20 | 79,57 / 121,63 / 164,53 | 242,78 / 495,86 / 546,63 |
| Subcadena selectiva (111) | 64,20 / 112,94 / 173,08 | 166,23 / 341,92 / 417,99 | 62,89 / 98,74 / 137,51 | 169,34 / 281,27 / 358,32 |
| Subcadena sin coincidencias | 44,28 / 79,31 / 160,64 | 117,90 / 240,35 / 305,10 | 43,98 / 77,30 / 95,92 | 136,75 / 250,10 / 332,38 |
| Filtros combinados (3.703) | 71,90 / 116,41 / 151,60 | 183,34 / 337,84 / 428,80 | 63,91 / 116,87 / 138,17 | 196,36 / 382,84 / 449,13 |
| Página 4.000 (`OFFSET 79980`) | 235,00 / 338,37 / 438,48 | 658,40 / 931,69 / 1.019,75 | 213,35 / 378,20 / 429,51 | 676,65 / 1.535,97 / 2.920,90 |
| Ficha individual | 1,50 / 3,05 / 8,30 | 1,65 / 14,24 / 27,63 | 5,62 / 7,27 / 10,16 | 34,57 / 91,26 / 150,57 |

Las vías se ejecutaron en bloques separados; las diferencias entre SQL y HTTP incluyen variabilidad temporal y no permiten restar ambos tiempos para estimar un coste fijo de FastAPI. Las tres repeticiones HTTP con diez clientes dieron 44,44, 38,73 y 37,22 operaciones/s.

### Recursos y planes

74 muestras por contenedor. Los picos son valores observados en ventanas que se solapan con la fase indicada; pueden incluir la transición a otra fase.

| Fase | PostgreSQL CPU pico / memoria pico | API CPU pico / memoria pico |
|---|---|---|
| Carga PostgreSQL | 98,19 % / 100,9 MiB | 60,88 % / 58,4 MiB |
| SQL directo, 10 clientes | 1.144,96 % / 179,9 MiB | 72,46 % / 64,89 MiB |
| API HTTP, 10 clientes | 989,43 % / 194,4 MiB | 142,46 % / 69,44 MiB |

El ID exacto usó su B-tree único (0,159 ms para conteo y 0,259 ms para selección en `EXPLAIN`); la ficha usó el B-tree de UUID (0,167 ms). La subcadena selectiva descartó 99.889 filas en el recorrido secuencial; sus sentencias individuales tomaron 23,301 y 19,661 ms. La subcadena común coincidió con toda la tabla. Su primera página usó `top-N heapsort` en memoria, mientras que la página profunda usó ordenamiento externo a disco y tomó 215,361 ms solo para la selección: 1.765 bloques temporales leídos y 2.001 escritos. Los planes se capturaron sin la carga concurrente, con buffers compartidos calientes.

### Decisión y requisitos

- **Conservar los índices actuales.** La línea base satisface RNF-04 incluso por operación. No se instaló ni se ensayó `pg_trgm`: un GIN podría beneficiar la subcadena selectiva, pero la operación que domina la cola combina coincidencia masiva, ordenamiento y desplazamiento. El p99 HTTP de la página profunda supera 2 s; el criterio de la ERS es p95. Si una carga posterior justifica otro ensayo, conviene aislar primero el costo de la paginación profunda. No existe una medición «después» porque no se aplicó ninguna optimización.
- **HER-03 verificado; HEP-03 verificado para RNF-04.** RNF-05 permanece sin medir: requiere el evaluador laboral y sus 100 pagos y 100 períodos. No se acredita HEP-03 completo ni PA-08 completo; este informe cierra el tramo de carga del directorio.
- **Aislamiento confirmado.** `check-local.py` pasó en dev/demo y ambos conservaron sus 36 sociedades y la misma huella antes y después. Las ERS v0.4, v0.5 y v0.6 mantienen sus huellas. No se cambió la ruta operativa de importación ni el esquema desplegado.
