# ADR-0024: Análisis descriptivo sobre instantáneas congeladas con supresión (MNE-09)

- **Estado:** **Propuesto.** Requiere verificación independiente y aceptación expresa del responsable. No autoriza MNE-10, MNE-11, R1, datos reales, rutas de API ni publicación alguna.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Puertas B y B-R cerradas.
- **Fecha:** 2026-12-19.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:** RF-37, RF-38, RF-41; RNF-17, RNF-20; PA-20, PA-21; protocolo MNE-05 §13 (tablas T-01 a T-16, SA-01 a SA-06) y §15.2 (reglas de divulgación); complementos S0 v0.3 y v0.4 (T-14); ADR-0021 §3, §6.1, AC-25 y prueba negativa 5.
- **Relación con otros ADR:** complementa [ADR-0021](0021-almacenamiento-cientifico-independiente.md) en lo que dejó reservado para MNE-09 (esquema `snapshot`, rol `research_analyst`, orden de AC-25) y añade un paquete a su §3. **No modifica** ningún texto aceptado. Respeta ADR-0008, ADR-0010, ADR-0013, ADR-0022, ADR-0023 y la precisión AC-10 (ninguna extensión ni dependencia nueva).

## Contexto

MNE-09 quedó autorizado en 024-E.3 §7 con el alcance del BACKLOG: análisis descriptivo reproducible y agregación con supresión. El responsable decidió (024-E.3):
- implementar motor, migración y comando de una vez y presentar este ADR con el código;
- la supresión complementaria de «menor celda compañera»;
- un formato de salida canónico (JSON) con una vista Markdown derivada, ambos con SHA-256.

ADR-0021 reservó los esquemas `snapshot` y `aggregate` y el rol `research_analyst` (solo `CONNECT`), pero su §3 no prevé un paquete de análisis.

## Decisión

### D9-01. Paquete `themis.research.analysis`
Python puro: solo biblioteca estándar y `themis.research.domain`. No importa controladores, `storage`, `admission`, marcos web ni el dominio A (prueba de arquitectura). Módulos:
- `snapshot`: modelo y validación (RL-11, sin K01/K02, versiones con huella);
- `tables`: T-01 a T-15 y SA-01 a SA-03;
- `disclosure`: control de divulgación;
- `report`: manifiesto, declaraciones y salidas.

O-A del cierre de HER-04: `derive()` usa los ítems de la versión de la instantánea y `require_derivable()` rechaza las versiones cuyos códigos de derivación difieran (sin reserva hacia S0 v0.2).

### D9-02. Migración `r0003_snapshots`
- **Tablas inmutables** (disparadores `no_mutation`, también para el propietario):
  - `snapshot.snapshots`: cabecera con campaña, estado, fechas de **día** (apertura, plazo, congelamiento; zona `America/Guayaquil`) y número de filas;
  - `snapshot.versions`: copia de las versiones usadas, con carga canónica y huella;
  - `snapshot.rows`: `sort_key`, versión, consentimiento y respuestas;
  - `snapshot.counters`: copia de `admission.counters`;
  - `snapshot.salts`.
- **Sin K01, K02, hora ni identidad física.** `sort_key = sha256(sal ‖ K01)`, con una sal de 32 bytes propia de cada instantánea (AC-25). No se copia `quality_flags`, porque IL-1 se deriva de las respuestas.
- **Sal conservada aparte, sin concesión explícita a ningún rol.** Solo la leen el propietario y `research_backup`, por su `pg_read_all_data` de HER-04, que necesita para los volcados (y por eso viaja en los respaldos). Así queda abierta D-19 (qué hace un retiro con las instantáneas congeladas) para MNE-11. El analista no la ve.
- **`snapshot.freeze(campaña, código)`**, `SECURITY DEFINER`, solo para `research_operator`:
  - toma el mismo bloqueo de campaña que la admisión y solo congela una campaña en pausa o cerrada;
  - todo o nada: verifica el número de filas y registra el evento `freeze_snapshot`;
  - se niega a congelar si el esquema `withdrawal` contiene objetos. MNE-11 debe revisar antes la exclusión de respuestas retiradas (ADR-0021 §7.5).
- **`research_analyst`:** `USAGE` sobre `snapshot` y `SELECT` sobre sus cuatro tablas, salvo `salts`. Nada más: no puede admitir, congelar ni leer `corpus`, `admission`, `ops` ni `audit`.
  - En los clústeres nuevos, `init-research.sh` le fija solo lectura por defecto y límites de sentencia. En los existentes, `scripts/research/add_analyst_defaults.sql` hace lo mismo como paso operativo.
- **`aggregate`** sigue sin usar: las salidas son archivos (D9-05).
- **Sin degradación:** la reversión es restaurar el respaldo previo. Un respaldo `r0002` se rechaza con el código `r0003`, de forma análoga a N23-08.

### D9-03. Control de divulgación (protocolo §15.2, k = 10)
1. **Supresión primaria:** toda celda con `n < 10`, incluidos los ceros (regla 2).
2. **Supresión complementaria «menor celda compañera»** (decisión del responsable): mientras una relación aditiva tenga una sola celda suprimida, se suprime su menor celda no suprimida (empates por clave), hasta un punto fijo.
3. **Todo o nada** («nivel superior», regla 3): T-12, T-13, SA-01 y SA-02 se publican completas o se omiten. Para SA-01 y SA-02 evita que un subconjunto excluido pequeño arrastre la supresión, celda a celda, a las tablas principales.
4. **Auditoría lineal exacta** (regla 3): ninguna celda suprimida puede quedar determinada por **ninguna** combinación lineal de las relaciones registradas.
   - Método: forma escalonada reducida con fracciones exactas.
   - Cada fila conserva su combinación de origen (testigo). Para cada celda determinada se suprime la menor celda publicada de su testigo, y se repite hasta que no quede ninguna.
5. **Relaciones registradas:**
   - márgenes, filas y columnas;
   - la misma cantidad en varias tablas;
   - cantón ⊂ provincia ⊂ región;
   - diferencias con los análisis de sensibilidad;
   - cotas de SA-03 y sus complementos;
   - desgloses ocultos (`desconocida_o_varias`, cantón en su propia provincia o en otra).

   El registro rechaza toda relación aritméticamente incoherente.
6. **Proporciones:** solo con numerador y denominador publicados. Una base nula se publica como «n.c.».

Fuera del alcance, y declarado en cada salida como riesgo residual:
- la divulgación por intervalos (no negatividad e integralidad);
- las relaciones no registradas;
- la divulgación de atributos (regla 4, PA-23/MNE-10);
- la comparación entre publicaciones sucesivas.

TS-10 se cumple en sentido estricto: una tabla de unidades inferiores nunca se publica con hermanas suprimidas.

### D9-04. Tablas y alcance analítico
- **Se generan:**
  - T-01 a T-15;
  - SA-01 (excluye IL-1);
  - SA-02 (excluye prácticas remuneradas);
  - SA-03 (cotas extremas, rotuladas «no es estimación»).
- **No se ejecutan, y se declara en cada salida:**
  - SA-04 (PP-10);
  - SA-05 (PP-08);
  - T-16 y SA-06 (solo S1);
  - V03-AGG (PP-14 sin ratificar);
  - el desglose regional de CD-1 y CD-4.
- **HE-4:**
  - conjunto legal: V04, V06a, V06b, V06c y V14_*; conjunto fáctico: V07 y V08;
  - base mínima 20 (PP-12, propuesta sin ratificar);
  - fracciones exactas; la supresión no altera su estado.
- **T-14:**
  - casilla residual solo para los códigos que la admiten en `r0002`;
  - CNT-14 y CNT-15 calculados sobre la instantánea;
  - invariante CNT-06 = filas + CNT-10 por versión, o no se analiza;
  - declaraciones de S0 v0.3 y v0.4.
- Sin valores p, inferencia ni estimaciones poblacionales.

### D9-05. Salidas reproducibles
- **Documento JSON canónico:** UTF-8, claves ordenadas, sin espacios superfluos, LF final, enteros y fracciones `n/d`, y porcentajes como cadenas redondeadas a un decimal (mitad al par). Nunca `float`, reloj ni azar.
- **Vista Markdown** derivada del JSON, que cita su huella.
- **Manifiesto:**
  - versión de análisis `SYN-ANALYSIS-S0-v0.1`;
  - código y huella SHA-256 del contenido congelado;
  - huellas de las versiones;
  - huellas del protocolo y del preregistro (borrador v0.1);
  - k y regla de supresión.
- **Declaraciones RB-17:** población alcanzada (no la población objetivo), N_val, fechas, sesgos, desviaciones (ninguna), carácter empírico, riesgo residual y lo no ejecutado.
- **Misma instantánea, mismos bytes,** cualquiera que sea el orden de lectura y la versión de Python (3.12 y 3.13 verificadas).

### D9-06. Ejecución local
- Dos servicios de un solo uso del perfil científico desechable (`analysis`), cada uno con **una sola** credencial y tras la compuerta de arranque:
  - `research-freeze` (operador);
  - `research-analyse` (analista).
- **Escritura:** `research-analyse` escribe solo las salidas agregadas, sin sobrescribir nunca ni dejar salidas parciales.
- **Fallos:** se informan sin parámetros ni texto del servidor.
- Ninguna ruta de `api` ni `web` consume el análisis.

## Alternativas consideradas
- **Descartar la sal tras congelar:** se rechaza porque decidiría D-19 por anticipado.
- **Huella del contenido calculada en PostgreSQL:** se rechaza porque la forma canónica vive en Python. La inmutabilidad la garantizan los disparadores, y la huella figura en el manifiesto.
- **Supresión celda a celda de los análisis de sensibilidad:** se rechaza. Con 404 filas de referencia arrastraba N_val y las bases de T-02 a la supresión.
- **Compañera por vecindad en la auditoría:** se rechaza en favor de la compañera del testigo. La vecindad no siempre rompía la combinación y escalaba a celdas grandes: 1 987 de 2 163 celdas suprimidas, frente a 1 611 con el testigo y la regla de todo o nada.
- **Persistir las tablas en `aggregate`:** se aplaza a MNE-10, si procede.

## Consecuencias
- **Supresión elevada en campañas pequeñas.** Es consecuencia directa de las reglas 2 y 3. Con el lote de referencia (404 filas) se suprimen 1 611 de 2 163 celdas y SA-01 y SA-02 se omiten.
- **Hallazgo F-01**, para decisión del responsable (protocolo o PA-23): los ceros que son primarios obligan a suprimir totales grandes. Por ejemplo, NAp(CD-1) = 0 suprime N_apl(CD-1) = 404. El protocolo no distingue ceros estructurales. Este ADR no relaja la regla.
- Un análisis ya congelado depende solo de su instantánea. Un respaldo restaurado conserva las instantáneas, y PRH-5 lo verifica.
- Para el propietario y para `research_backup`, la sal permite vincular una fila de instantánea con su K01, pero ambos roles ya leen `corpus`. No añade exposición.

## Validación pendiente
- Verificación independiente de la rama `work/mne-09-r0` y aceptación expresa del responsable.
- F-01 (ceros estructurales) y PA-23 (divulgación de atributos), en MNE-10.
- D-19 y la exclusión de retiros en `freeze` (MNE-11).
