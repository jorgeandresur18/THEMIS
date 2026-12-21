# ADR-0025: Protección frente a la reconstrucción, intervalos y publicaciones sucesivas (MNE-10)

- **Estado:** **Propuesto** (024-E.7). Exclusivamente para R0/S0. Requiere la aceptación expresa del responsable; hasta entonces el código vive en la rama `work/mne-10-r0`, sin integrar en `main`. No autoriza MNE-11, R1, datos reales, rutas de API ni publicación alguna.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Puertas B y B-R cerradas.
- **Fecha:** 2026-12-20.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redactado con asistencia de IA.
- **Requisitos relacionados:** RF-38; RNF-17; RB-17; PA-20, PA-23; protocolo MNE-05 §15.2 (reglas 2 a 4 y 7); hallazgos F-01, O-E6-1 y O-E6-2 y desviación DV-M09-01 del [acta de cierre de MNE-09](../MNEMOSYNE-MNE-09-CLOSURE.md).
- **Relación con otros ADR:** **sustituye parcialmente** a [ADR-0024](0024-analisis-descriptivo-instantaneas-supresion.md), sin editar su texto aceptado:
  - D9-03, puntos 4, 5 (igualdades entre recuentos), 7 y 8 (exención de los ceros por definición): los sustituyen D10-01 a D10-04 y D10-08;
  - D9-03, «fuera del alcance»: los intervalos, la divulgación de atributos y las publicaciones sucesivas pasan a estar cubiertos (D10-04 a D10-07);
  - D9-05: versión de análisis `SYN-ANALYSIS-S0-v0.2`, N_val declarado (D10-05) y el bloque `divulgacion` (D10-09).

  El resto de ADR-0024 sigue vigente. Respeta ADR-0008, ADR-0010, ADR-0013 y ADR-0021. Ninguna dependencia ni extensión nueva: solo biblioteca estándar. Ningún cambio de esquema.

## Contexto

El cierre de MNE-09 (024-E.6) dejó, solo para R0/S0:
- **F-01:** N_val quedaba siempre suprimido, porque N_apl(CD-1) = N_val por definición y NAp(CD-1) es un cero primario cuya compañera era N_val.
- **DV-M09-01:** desviación provisional de RB-17 (N_val no se declara), que debía resolverse en MNE-10.
- **O-E6-1:** los ceros por definición quedaban suprimidos y exentos de la auditoría, en lugar de tratarse como lo que son: valores que cualquiera conoce.
- **O-E6-2:** solo se registraban igualdades entre pares de recuentos. Las identidades por definición de más de dos términos (por ejemplo, SE(V06b) + yes(V06a) = n) no se registraban.

El protocolo §15.2 exige, además, proteger frente a la reconstrucción por intervalos (regla 3), la divulgación de atributos (regla 4) y las publicaciones sucesivas (PA-20). PA-23 pide evaluar el riesgo de reidentificación antes de R1.

## Decisión

### D10-01. Identidades completas entre recuentos (`analysis/identities.py`)
Sustituye las igualdades por pares. Cada registro aporta su **firma**: el conjunto de recuentos que lo contienen. Una relación lineal entre recuentos se cumple para cualquier conjunto válido de respuestas si y solo si se anula sobre la firma de todo registro válido. Se exige sobre todas las filas de la instantánea **y** del universo sintético de ADR-0024 (20 000 registros válidos):
1. forma escalonada reducida de las firmas distintas, módulo el primo 2^61 − 1;
2. una relación por cada columna libre, con coeficientes elevados a enteros de mínimo valor absoluto;
3. comprobación exacta de cada relación sobre cada firma. Si alguna falla, `IdentityError` y no se publica nada.

El resultado es una base completa: contiene toda identidad por definición (márgenes, saltos, configuraciones, geografías anidadas o equivalentes, sumas de más de dos términos). Una coincidencia del universo solo añade relaciones y, por tanto, supresión: **nunca exime de nada**. En la referencia: 20 391 firmas, rango 519 y 1 601 identidades, con coeficientes en {±1, ±2}.

### D10-02. Ceros estructurales como constantes publicadas (F-01, O-E6-1)
Un recuento 0 demostrado imposible por `ZeroProver` (enumeración exhaustiva de las reglas del instrumento, sin cambios desde 024-E.6) es una **constante**:
- se publica como 0, nunca se suprime y nunca es compañera;
- el atacante la conoce y la auditoría la trata como conocida;
- se cuenta en `divulgacion.ceros_estructurales` y se declara en `declaraciones.ceros_publicados`.

Desaparece la exención «a priori»: ningún otro cero queda exento. Un cero de los datos que no esté demostrado es una celda primaria más. Una celda fijada por las relaciones, las constantes y los valores conocidos, sin ninguna celda que suprimir, **falla cerrada**.

### D10-03. Celdas que el documento nunca muestra
Los recuentos que existen solo para expresar relaciones (subconjuntos excluidos, partes de anidamientos, complementos) son incógnitas, no publicaciones. Antes se trataban como publicados, lo que sobreprotegía. Ahora:
- son ocultas por construcción (`ledger.hidden`);
- las de `n < k` deben quedar **indeterminadas** (`ledger.guarded`): la auditoría lineal las protege igual que a las suprimidas;
- no se les exige INT-1 (D10-04), que se aplica a las celdas que el documento muestra como suprimidas. Se declara como riesgo residual.

### D10-04. Auditoría de intervalos INT-1 (protocolo §15.2, regla 3)
Para cada celda que el documento muestra suprimida con `n < k` (las primarias y, en la auditoría conjunta, las sensibles de D10-07) debe existir un **certificado**: dos soluciones **enteras y no negativas** de todas las relaciones, con los mismos valores publicados, que solo muevan celdas ocultas y en las que la celda difiera en al menos `k`. Así el atacante nunca puede acotarla en un intervalo de anchura menor que `k`.
- **Búsqueda:**
  1. un ascenso entero a lo largo de las direcciones del espacio nulo de las relaciones restringidas a las celdas ocultas, con movimientos auxiliares, hasta 200 movimientos;
  2. si no basta, el programa lineal exacto (símplex con fracciones y regla de Bland, hasta 5 000 pivotes). **Solo cuenta si su punto es entero**: un atacante puede usar la integralidad.
- **Remedio:** se suprime la celda elegible más cercana, por relaciones entre celdas ocultas, según el orden de compañeras, y se repite la auditoría completa. Si no hay ninguna, `LedgerError` y no se publica nada.
- Los certificados siguen siendo válidos al crecer la supresión: un valor publicado solo puede desaparecer.
- Los certificados quedan en la traza, y el verificador independiente los comprueba con sus propias relaciones.
- La búsqueda es heurística: puede no encontrar un certificado que existe. Ese error es conservador (más supresión o ninguna publicación), nunca una fuga.
- Toda solución entera encontrada certifica también las demás celdas que mueve: el conjunto oculto es el mismo.
- **Presupuesto de trabajo** (`MAX_AUDIT_WORK` = 60 000 pivotes y rondas de búsqueda por auditoría): si se agota, la auditoría falla cerrada. Se cuenta en pasos, no en segundos, así que el resultado es reproducible. La referencia usa 2 370 y la auditoría conjunta 300 → 433 usa 28 676.

### D10-05. N_val declarado (RB-17; resuelve DV-M09-01)
- N_val (`all|n`) es una celda **protegida**: se elige la última como compañera. También se protegen las celdas unidas a ella por una relación de dos incógnitas (por ejemplo, N_val por versión cuando hay una sola versión), porque suprimir una obligaría a suprimir la otra.
- Si, aun así, N_val queda suprimido, **no se publica nada** (`AnalysisError`). Una salida sin N_val no cumple RB-17.
- Consecuencia: una instantánea vacía, o con N_val < k, no produce salida. En MNE-09 se publicaba todo suprimido.

### D10-06. Divulgación de atributos ATR-1 (protocolo §15.2, regla 4)
En una fila publicada de un resultado sensible (V05, V06a, V06b, V06c y CD-1 a CD-5), el grupo es **homogéneo** si menos de `k` respuestas sustantivas difieren del valor dominante. Cada celda de su minoría debe estar oculta y tener un certificado INT-1 con cota superior de al menos `k`. Así nadie puede afirmar que todos o casi todos comparten el valor. Si no es así, `AnalysisError`. INT-1 ya lo garantiza; esta comprobación lo verifica explícitamente y cuenta los grupos en `divulgacion.grupos_homogeneos_protegidos`.

### D10-07. Publicaciones sucesivas (PA-20, protocolo §15.2 regla 3)
Una campaña puede congelarse en pausa y otra vez tras reanudarse. La segunda publicación se audita **junto con** las anteriores:
- **Entradas:** cada publicación previa (instantánea y documento JSON publicado). Debe ser de la misma campaña, anterior y **anidada**: sus respuestas, como multiconjunto, están todas en la actual (no hay retiros antes de MNE-11).
- **Reproducción:** cada documento previo se recalcula con esta versión de análisis, en orden y con sus propias previas, y debe coincidir **byte a byte**. Si no, no se publica nada: sin conocer exactamente lo publicado no se puede auditar.
- **Libro conjunto:** las celdas previas entran con sus relaciones e identidades, como conocidas si se publicaron y ocultas si no. Para cada recuento, la diferencia entre ambas publicaciones es una celda oculta (`actual = previa + diferencia`), sensible si es menor que `k`, salvo la de N_val, publicada dos veces. Si ninguna respuesta se añadió entre ambas, las diferencias de recuentos son ceros conocidos.
- **Efecto:** ninguna celda suprimida entonces o ahora se recupera, y ningún grupo pequeño de respuestas añadidas puede aislarse. En consecuencia, una nueva publicación con menos de `k` respuestas nuevas no se produce.
- **Comando** (`analyse_snapshot.py analyse`): toda otra instantánea de la campaña debe declararse, como publicación previa (`--previous CODIGO=RUTA`) o como no publicada (`--unpublished CODIGO`). Si no, el comando se detiene. El manifiesto lista las previas con su huella (`publicaciones_previas`).

### D10-08. Evaluación interna PA-23 (`analysis/reidentification.py`)
Una evaluación agregada del riesgo de reidentificación de una instantánea, **nunca publicada** (comando `assess`). Mide, por combinación de cuasi-identificadores, las clases de equivalencia de respuestas que comparten todos los valores: respuestas únicas, respuestas en clases menores que `k`, tamaños de clase y clases de al menos `k` homogéneas en E1. Las combinaciones son:
- QC-01 a QC-03: cantón, provincia o región × sector × remuneración × antigüedad;
- QC-04: sector × remuneración × antigüedad;
- QC-05: cantón de quienes trabajan en un lugar fijo;
- QC-06: provincia;
- QC-07: provincia de quienes trabajan en remoto;
- QC-08: provincia × modalidad × jornada;
- QC-09: región × modalidad.

Incluye además la exposición de cada tabla. No devuelve filas ni valores de clase. Organización, naturaleza jurídica (V18) y procedencia (V19) no aplican: son de S1, con el selector inactivo.

### D10-09. Salida
- Versión de análisis `SYN-ANALYSIS-S0-v0.2`.
- `declaraciones`:
  - `tamano_N_val`: el número;
  - `desviaciones_provisionales`: ninguna (DV-M09-01 resuelta);
  - `ceros_publicados`;
  - `riesgo_residual` actualizado.
- `divulgacion`:
  - `relaciones_explicitas`, `identidades` y `ceros_estructurales`;
  - `supresion_por_intervalos` y `grupos_homogeneos_protegidos`;
  - `auditoria_conjunta`: celdas y relaciones auditadas, incluidas las de publicaciones previas.

### D10-10. Verificación independiente (`scripts/research/check_disclosure.py`)
- **Identidades propias:** el espacio columna de las firmas, en aritmética módulo 2^31 − 1 con pivote en la mayor clave, expresando cada celda no pivote como combinación de las pivote. No usa el primo, el orden ni el código del motor.
- **Ceros publicados:** todo cero publicado, y toda constante del motor, debe estar en su catálogo de reglas del instrumento.
- **Certificados INT-1:** los verifica sobre sus propias relaciones.
- **Escenarios:** la referencia y sus variantes, dos publicaciones sucesivas (300 y 433 respuestas) y un universo de 300 registros (el motor puede negarse o publicar, pero lo publicado no debe filtrar nada frente a las identidades completas).
- **Mutaciones que debe detectar:**
  - ceros de los datos tratados como estructurales;
  - el motor sin identidades completas;
  - certificados INT-1 falsos.

## Criterios metodológicos nuevos que requieren aceptación

| Id | Criterio | Decisión |
|---|---|---|
| CM-01 | Identidades completas sobre datos ∪ universo; una coincidencia solo añade supresión | D10-01 |
| CM-02 | Ceros estructurales publicados como 0 y conocidos por el atacante; sin otra exención | D10-02 |
| CM-03 | Celdas nunca mostradas: incógnitas; las menores que k, indeterminadas, sin INT-1 | D10-03 |
| CM-04 | INT-1: anchura ≥ k con soluciones enteras no negativas; remedio por la vecina más cercana; falla cerrada | D10-04 |
| CM-05 | N_val protegido y, si no puede declararse, ninguna salida (también la instantánea vacía) | D10-05 |
| CM-06 | ATR-1: grupo homogéneo si menos de k respuestas difieren del valor dominante; resultados sensibles V05, V06a-c, CD-1 a CD-5 | D10-06 |
| CM-07 | Auditoría conjunta de publicaciones anidadas; diferencias sensibles bajo k; reproducción byte a byte; declaración de toda instantánea de la campaña | D10-07 |
| CM-08 | Combinaciones QC-01 a QC-09 y métricas de PA-23; evaluación interna, nunca publicada | D10-08 |
| CM-09 | Las salidas de `SYN-ANALYSIS-S0-v0.1` no se reproducen con v0.2: no pueden usarse como publicaciones previas | D10-07, D10-09 |
| CM-10 | Presupuesto de trabajo determinista de la auditoría (60 000 pasos); agotado, no se publica nada | D10-04 |

Decisiones del responsable que esta propuesta no toma (PA-23): conservar, agregar o retirar V16 y V02 en las tablas, y los umbrales de riesgo aceptables antes de R1. Véase [la implementación de MNE-10](../MNEMOSYNE-MNE-10-IMPLEMENTATION.md).

## Alternativas consideradas
- **Mantener las igualdades por pares** y añadir a mano las identidades de más términos: incompleto por construcción (O-E6-2).
- **Seguir suprimiendo los ceros estructurales:** mantiene F-01 y la exención «a priori», que exige demostrar más de lo necesario.
- **Programación lineal entera exacta para INT-1:** daría la cota exacta del atacante, pero exige una dependencia (resolutor) o un algoritmo de ramificación costoso. Los certificados bastan para demostrar la anchura; su búsqueda incompleta solo es conservadora.
- **Auditar publicaciones sucesivas solo por diferencia de N_val:** no protege las celdas suprimidas recuperables por diferencia.
- **Publicar sin N_val cuando no puede declararse:** incumple RB-17.

## Consecuencias
- N_val se declara en la referencia (433) y en sus variantes.
- Utilidad: se miden antes y después sobre las mismas instantáneas sintéticas en la implementación.
- El coste de la auditoría crece: unos 25 s en la referencia (11 s en MNE-09) y unos 7 a 9 minutos en la auditoría conjunta de dos publicaciones. Una instantánea de 12 respuestas agota el presupuesto en unos 9 minutos y no publica nada.
- Las salidas cambian de bytes respecto a MNE-09; la versión de análisis lo refleja.

## Riesgo residual (declarado en cada salida)
- Cotas que exigen más que relaciones lineales, no negatividad e integralidad de las celdas (por ejemplo, la existencia de microdatos con esos márgenes).
- Celdas nunca mostradas menores que k: solo se garantiza que no queden determinadas.
- Relaciones no registradas, publicaciones de otras campañas y conocimiento externo del atacante.
- ATR-1 solo para los resultados sensibles enumerados.

## Validación pendiente
- Aceptación expresa del responsable de CM-01 a CM-10.
- Decisiones de PA-23 sobre las variables territoriales antes de R1.
- Ninguna de estas medidas autoriza R1 ni datos reales.
