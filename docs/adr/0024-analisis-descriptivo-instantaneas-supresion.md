# ADR-0024: Análisis descriptivo sobre instantáneas congeladas con supresión (MNE-09)

- **Estado:** **Aceptado exclusivamente para R0/S0** (024-E.6, tras el dictamen independiente FAVORABLE CON OBSERVACIONES; [acta de cierre de MNE-09](../MNEMOSYNE-MNE-09-CLOSURE.md)). No autoriza MNE-10, MNE-11, R1, datos reales, rutas de API ni publicación alguna.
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
- `structural`: ceros por definición demostrados a partir de las reglas del instrumento (024-E.6);
- `universe`: universo sintético que solo añade relaciones (024-E.5);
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
- **Orden físico** (corrección DB-1 de 024-E.4): las filas se escriben ordenadas por `sort_key`. Su posición física (`ctid`, que el analista puede leer y que conservan los volcados) sigue esa clave y no el orden de llegada de `corpus` (ADR-0021 §6.1). PostgreSQL puede colocar una fila pequeña en el espacio libre de una página anterior, pero eso depende del tamaño de las filas, nunca de su llegada. `check_snapshots.py` mide ambas correlaciones. `xmin` es único para toda la instantánea.
- **Sal conservada aparte, sin concesión explícita a ningún rol** (precisión DB-2). La leen:
  - `research_owner` y su miembro `research_migrator`;
  - el superusuario de arranque;
  - `research_backup`, por el `pg_read_all_data` de HER-04 que necesita para los volcados; por eso la sal viaja en los respaldos.

  Así queda abierta D-19 (qué hace un retiro con las instantáneas congeladas) para MNE-11. El analista no la ve.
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
2. **Supresión complementaria «menor celda compañera»** (decisión del responsable): mientras una relación aditiva tenga una sola celda suprimida, se suprime su menor celda no suprimida, hasta un punto fijo. A igual recuento se prefiere la celda presente en menos relaciones, la que arrastra menos supresión, y después la clave (024-E.5).
3. **Todo o nada** («nivel superior», regla 3): T-12, T-13, SA-01 y SA-02 se publican completas o se omiten. Para SA-01 y SA-02 evita que un subconjunto excluido pequeño arrastre la supresión, celda a celda, a las tablas principales.
4. **Auditoría lineal exacta** (regla 3), en dos pasadas:
   - **Método:** forma escalonada reducida con fracciones exactas. Cada fila conserva su combinación de origen (testigo). Para cada celda determinada se suprime la menor celda publicada de su testigo, y se repite hasta que no quede ninguna.
   - **(a) Con todas las relaciones, igualdades registradas incluidas (punto 5).**
   - **(b) Solo con las relaciones explícitas.**

   Una celda fijada por las relaciones solas, sin ningún valor publicado, no puede protegerse suprimiendo más. **Solo queda exenta si es un cero por definición demostrado a partir de las reglas del instrumento** (punto 8, 024-E.6): su valor lo conoce cualquiera (F-01). Esas celdas se cuentan en `divulgacion.suprimidas_fijadas_por_las_relaciones`. Cualquier otra celda así es incierta, porque una igualdad registrada puede ser una coincidencia. En ese caso la auditoría **falla cerrada** y no se publica nada.
5. **Relaciones registradas:**
   - márgenes, filas y columnas;
   - la misma cantidad en varias tablas;
   - cantón ⊂ provincia ⊂ región;
   - diferencias con los análisis de sensibilidad;
   - cotas de SA-03 y sus complementos;
   - desgloses ocultos (`desconocida_o_varias`, cantón en su propia provincia o en otra);
   - **invariantes de contadores** (SDC-1 y SDC-4): CNT-06 = N_val + CNT-10 por versión y en total; CNT-01 = Σ CNT-01c cuando se cumple (si no se cumple, no reconstruye nada exacto);
   - **igualdades entre recuentos** (SDC-2): cada recuento de registros conserva el conjunto de filas que cuenta. Dos recuentos se registran como iguales si cuentan las mismas filas de la instantánea **y** las mismas filas de un universo sintético de respuestas válidas (`analysis/universe.py`: 20 000 registros deterministas, cada uno admitido por `validate_record` y `derive`). Toda igualdad por definición se cumple en ambos, así que queda registrada. Cubre, entre otras:
     - CD-3 V = contrato dependiente con E1 en T-03;
     - los saltos V06a→V06b/V06c;
     - N_apl(CD-x) = N_val;
     - los subconjuntos de SA-01 y SA-02 frente a T-01 y T-15.

     **Lo inverso no está demostrado** (024-E.6): una igualdad que se cumple en el universo puede ser una coincidencia del muestreo. Por eso estas igualdades **solo añaden relaciones**, lo que amplía la supresión, y **nunca conceden una exención** (punto 4). Una igualdad que solo se cumple en los datos (típicamente, dos ceros) no se registra (024-E.5, SDC-6).

   El registro rechaza toda relación aritméticamente incoherente.
6. **Proporciones:** solo con numerador y denominador publicados. Primero se aplica la supresión y después «n.c.», de modo que «n.c.» nunca revela una base nula suprimida (SDC-3). Con k = 10 toda base nula es primaria, así que no se publica ningún «n.c.».
7. **Verificación independiente** (`scripts/research/check_disclosure.py`). Es distinta de la auditoría del motor:
   - lee los valores del documento JSON publicado, con «n.c.» como base nula revelada;
   - deduce por su cuenta las igualdades (iguales en los datos y en el universo) y los invariantes;
   - exceptúa solo los ceros de su propio **catálogo de reglas del instrumento**: IL-1, saltos, cantón en su provincia y aplicabilidad de CD-1 a CD-5. Es un método distinto de la enumeración del motor. Exige que toda celda exenta por el motor, y toda celda fijada por las relaciones solas, esté en el catálogo;
   - comprueba cada relación explícita sobre las filas;
   - elimina en aritmética modular.

   Se ejecuta sobre la referencia y sobre variantes de reconstrucción (retiros, categoría vacía, dos canales). Después, con un universo de 300 registros que omite combinaciones válidas: el motor debe negarse a publicar, y la mutación que restablece la exención por el universo debe detectarse. Detecta las regresiones de SDC-2, SDC-3, SDC-4 y SDC-6. La de SDC-1 hoy no es observable, porque N_val está siempre suprimido (F-01); una prueba unitaria exige su relación.
8. **Ceros por definición** (`analysis/structural.py`, 024-E.6). Cada recuento registra su definición: las condiciones con que `tables.py` selecciona sus filas, con las variables que lee. Para las derivaciones se declaran las variables que `derive` lee (`DERIVED_INPUTS`). `ZeroProver` declara un recuento cero por definición solo si ninguna combinación de esas variables lo satisface:
   - enumera **exhaustivamente** los dominios completos de la versión: códigos, estados, unidades del catálogo y subconjuntos de V13;
   - usa el propio `validate_record`, cuyas reglas solo acoplan dos bloques (territorio V17/V02/V16 y saltos V06a/b/c);
   - enumera por separado las condiciones sin variables comunes.

   Ante cualquier duda (variable desconocida, dominio excesivo, error) no demuestra nada. Una prueba exige que cada definición seleccione exactamente las filas de su recuento. En la referencia y sus variantes, los 235 ceros exentos quedan demostrados, y coinciden con los del catálogo del verificador.

Fuera del alcance, y declarado en cada salida como riesgo residual:
- la divulgación por intervalos (no negatividad e integralidad);
- las relaciones no registradas (por ejemplo, particiones por definición que no son igualdades ni relaciones explícitas);
- la divulgación de atributos (regla 4, PA-23/MNE-10);
- la comparación entre publicaciones sucesivas.

TS-10 se cumple en sentido estricto: una tabla de unidades inferiores nunca se publica con hermanas suprimidas.

### D9-04. Tablas y alcance analítico
- **Se generan:**
  - T-01 a T-15;
  - SA-01 (excluye IL-1);
  - SA-02 (excluye prácticas remuneradas). Por construcción no se puede publicar: su T-03 conserva la fila `paid_internship`, de base 0 por definición, que es primaria y obliga a omitir el grupo (consecuencia de F-01, SDC-5);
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
- **Declaraciones RB-17:** población alcanzada (no la población objetivo), N_val (hoy siempre suprimido: DV-M09-01), fechas, sesgos, desviaciones del preregistro (ninguna), desviaciones provisionales (DV-M09-01), carácter empírico, riesgo residual y lo no ejecutado.
- **Misma instantánea, mismos bytes,** cualquiera que sea el orden de lectura y la versión de Python (3.12 y 3.13 verificadas).

### D9-06. Ejecución local
- Dos servicios de un solo uso del perfil científico desechable (`analysis`), cada uno con **una sola** credencial y tras la compuerta de arranque:
  - `research-freeze` (operador);
  - `research-analyse` (analista).
- **Escritura:** `research-analyse` escribe solo las salidas agregadas. Crea cada archivo en exclusiva, sin sobrescribir nunca, y si algo falla borra lo que creó en esa ejecución, de modo que no deja salidas parciales (corrección DB-3).
- **Fallos:** se informan sin parámetros ni texto del servidor.
- Ninguna ruta de `api` ni `web` consume el análisis.

## Alternativas consideradas
- **Descartar la sal tras congelar:** se rechaza porque decidiría D-19 por anticipado.
- **Huella del contenido calculada en PostgreSQL:** se rechaza porque la forma canónica vive en Python. La inmutabilidad la garantizan los disparadores, y la huella figura en el manifiesto.
- **Supresión celda a celda de los análisis de sensibilidad:** se rechaza. Con 404 filas de referencia arrastraba N_val y las bases de T-02 a la supresión.
- **Compañera por vecindad en la auditoría:** se rechaza en favor de la compañera del testigo. La vecindad no siempre rompía la combinación y escalaba a celdas grandes (1 987 de 2 163 celdas suprimidas, antes de 024-E.4).
- **Catálogo manual de igualdades por definición:** se rechaza en favor de la igualdad de conjuntos de filas en los datos y en el universo sintético. Un catálogo manual omite casos.
- **Registrar toda igualdad de conjuntos de filas de los datos, incluidas las coincidencias** (primera versión de 024-E.5): se rechaza (SDC-6). Igualaba cualquier cero de los datos a un cero por definición y lo eximía de la auditoría.
- **Eximir los recuentos vacíos en los datos y en el universo sintético** (`aaf7cb6`): se rechaza (024-E.6). Una igualdad observada en 20 000 registros no demuestra una identidad universal: una combinación válida que el muestreo no contenga quedaría exenta.
- **Seleccionar las identidades «seguras» por orden de registro:** se rechaza. Depende del orden y no distingue una definición de una coincidencia.
- **Exceptuar de la regla de compañera los ceros fijados por definición:** no se adopta. Evitaría suprimir N_val, pero es el tratamiento de los ceros estructurales que el responsable trasladó a MNE-10 (024-E.4).
- **Persistir las tablas en `aggregate`:** se aplaza a MNE-10, si procede.

## Consecuencias
- **Supresión elevada.** Es consecuencia directa de las reglas 2 y 3 con las relaciones completas. Con la referencia en memoria de MNE-08 (433 filas; huellas fijadas en `check_analysis.py`) se suprimen 1 825 de 2 165 celdas, 1 009 de ellas primarias, y se omiten T-12, T-13, SA-01 y SA-02. Las cifras del lote admitido en PostgreSQL (404 filas) figuran en el registro de implementación.
- **F-01, aceptado por el responsable en 024-E.4 como limitación provisional exclusivamente para R0/S0.** Los ceros son primarios aunque lo sean por definición, y eso obliga a suprimir totales grandes.
  - NAp(CD-1) = 0 siempre, y N_apl(CD-1) = N_val por definición. La regla de compañera suprime, por tanto, **N_val en toda salida**. Así, las salidas de MNE-09 no declaran el tamaño que exige RB-17, y lo dicen en su riesgo residual.
  - Antes de 024-E.4, N_val se publicaba solo porque el motor no conocía esa identidad, y el cero era entonces recuperable.
  - **DV-M09-01** (decisión del responsable, 024-E.6): la falta de la declaración de N_val queda registrada como desviación provisional de RB-17, exclusiva de R0/S0, y declarada en cada salida (`desviaciones_provisionales`). Se resuelve definitivamente en MNE-10. RB-17 no se declara plenamente satisfecha.
  - Este ADR no relaja la regla. Pasan a MNE-10: el tratamiento de los ceros estructurales, la supresión excesiva, la protección frente a la reconstrucción mediante totales, intervalos y tablas relacionadas, y PA-23.
- Un análisis ya congelado depende solo de su instantánea. Un respaldo restaurado conserva las instantáneas, y PRH-5 lo verifica.
- Para los roles que leen la sal, esta permite vincular una fila de instantánea con su K01, pero todos ellos ya leen `corpus`. No añade exposición.

## Validación
- **024-E.4:** dictamen consolidado NO CONFORME, con DB-1, SDC-1, SDC-2 y SDC-3 como bloqueantes. Corregidos en 024-E.5 junto con DB-2, DB-3, SDC-4 y SDC-5 (documental). La verificación focalizada de 024-E.5 confirmó las correcciones: base de datos FAVORABLE; divulgación FAVORABLE CON OBSERVACIONES. Halló además SDC-6, no bloqueante, corregido en el mismo incremento: solo se registran identidades por definición, comprobadas sobre el universo sintético. Quedan pendientes la verificación de SDC-6 y la aceptación expresa del responsable.
- **024-E.6:** la verificación de `aaf7cb6` concluyó que el universo sintético seguía concediendo exenciones. Se corrigió con los ceros demostrados por las reglas (D9-03, puntos 4, 5 y 8) y se registró DV-M09-01. El dictamen independiente fue **FAVORABLE CON OBSERVACIONES**, sin bloqueantes y sin fugas, también frente a contraejemplos propios. El responsable acepta este ADR exclusivamente para R0/S0. Las observaciones figuran en el [acta](../MNEMOSYNE-MNE-09-CLOSURE.md).
- **Trasladado a MNE-10:** F-01 (ceros estructurales y supresión excesiva), la protección frente a la reconstrucción mediante totales, intervalos y tablas relacionadas, y PA-23.
- **Trasladado a MNE-11:** D-19 y la exclusión de retiros en `freeze`; la comprobación de `withdrawal` debe incluir funciones (`pg_proc`), no solo relaciones.
