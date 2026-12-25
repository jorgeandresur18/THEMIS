# ADR-0029: Modo H11 para una prueba local del buscador con una fuente P1 real

- **Estado:** Propuesto. Aceptación preparada, sin firmar, en la [autorización única](../HERMES-ADR-0029-ACCEPTANCE.md) (025-G), solo para el directorio local de HER-11.
- **Fecha:** 2026-12-25. Revisión 2 (025-F): D29-11. Revisión 3 (025-G): alcance nacional progresivo, contrato `SRI-RUC-CONTRACT-2` con el nombre comercial y tope de la instantánea H11.
- **Decisores:** Ing. Jorge Andrés Urgilés (responsable). Redacta un agente de programación por encargo (PROMPT 025-A).
- **Requisitos relacionados:** RB-14, RNF-24, RNF-25, ADR-0010, ADR-0028 (D28-04, D28-07, D28-10, D28-12), HER-11, D-33, D-40, D-H11-1 a D-H11-4. Acta [H11-0](../HERMES-HER-11-H11-0-ACT.md).

## Contexto

La cadena del UED (HER-08 a HER-10b) se cerró solo para R0/S0 y solo acepta datos sintéticos. Esa restricción se aplica en varias capas:
- el modelo canónico (`SYN[0-9]{10}`, «SINTÉTICA», `SYN-PROV`);
- el descriptor (código `SYN-`, licencia `synthetic`);
- la versión del catálogo y la instantánea (`SYN-UED`, `SYN-UED-SEL`, `not_synthetic`);
- el selector web (`employer.ts`).

El responsable aceptó en 025-A una primera prueba reducida, con estas condiciones:
- se prueba solo el buscador, en local;
- una provincia (Los Ríos, de forma provisional) y P1;
- sin campaña, sin persistencia científica ni PostgreSQL y sin participantes.

La fuente es el catastro del RUC del SRI. Su diccionario oficial (`DD-08-2022-V01`) y su metadato (`PM-08-2022-V01`, licencia CC-BY-4.0, frecuencia mensual, «Anonimización: No») describen 21 columnas e incluyen personas naturales en el mismo archivo. El diccionario **no enumera los valores** de `TIPO_CONTRIBUYENTE` ni de `ESTADO_CONTRIBUYENTE`.

## Decisión

| ID | Decisión |
|---|---|
| D29-01 | **Alcance.** El modo H11 sirve solo para HER-11: P1 y el buscador en el equipo del responsable. Revisión 3: primero una provincia (Los Ríos) para validar; después, con los mismos contrato y salvaguardas, hasta las 24 provincias en una sola entrega minimizada. Quedan fuera la campaña, la base científica, la base del directorio (`0012`), la publicación, DEV, DEMO, cualquier despliegue y cualquier proveedor automático (P2/P3). |
| D29-02 | **El entorno sintético ordinario no cambia.** Las comprobaciones de RB-14 siguen siendo las mismas por omisión: `PROVIDERS`, `MAPPERS`, el modelo canónico, los formatos y el selector. Toda prueba del repositorio usa solo datos `SYN`. |
| D29-03 | **Aislamiento del modo H11** (implementado en 025-C con autorización del responsable y probado solo con datos `SYN`; módulo `themis.hermes.ued.h11`):<br>(a) está deshabilitado por defecto y solo lo activa una opción explícita de línea de órdenes junto con una variable de entorno con el identificador del acta que lo autoriza;<br>(b) usa códigos propios (`H11-UED-x.y.z`, `H11-UED-SEL-x.y.z`) que nunca coinciden con `SYN-`, y fuera del modo se rechazan;<br>(c) rechaza toda ruta de entrada o salida situada dentro del repositorio;<br>(d) el selector solo carga una instantánea H11 cuando la página se sirve desde `localhost` o `127.0.0.1` y el pin llega por una variable de entorno local, con la instantánea fuera del repositorio, montada en solo lectura, sin copia en `apps/web/public` versionado;<br>(e) el servidor de la prueba escucha solo en la interfaz de bucle local;<br>(f) (025-E) el contenedor web que contiene la instantánea está en una red Docker interna, sin ruta de salida ni puerto publicado; solo un reenviador TCP de solo lectura publica el puerto, en `127.0.0.1` (procedimiento §4.7). La línea de órdenes se ejecuta sin red. |
| D29-04 | **Minimización previa fuera de THEMIS** (D28-04). Un procedimiento aprobado (D-H11-3) lee el archivo publicado, conserva solo las columnas de D29-05 y descarta las filas de personas naturales con los **valores oficiales documentados** de `TIPO_CONTRIBUYENTE`, antes de cualquier otro tratamiento. **Nunca se clasifica por los dígitos del RUC** ni por el nombre. |
| D29-05 | **Contrato `SRI-RUC-CONTRACT-2`** (revisión 3; minimizado; implementado en `themis.hermes.ued.sri_ruc`, no registrado):<br>- columnas: `NUMERO_RUC`, `RAZON_SOCIAL`, `TIPO_CONTRIBUYENTE`, `ESTADO_CONTRIBUYENTE`, `CODIGO_CIIU` y `NOMBRE_FANTASIA_COMERCIAL`, esta última admitida pero no obligatoria;<br>- las otras 15 columnas del diccionario no llegan a THEMIS: fechas, lugares, número y estado del establecimiento, y marcas tributarias;<br>- límites: 256 MiB y 3 000 000 de filas, para todo el país en una entrega. La instantánea H11 tiene un tope de 160 MiB; el ordinario, 32 MiB, no cambia;<br>- una columna adicional rechaza la cabecera;<br>- una persona natural o un tipo desconocido rechaza la entrega entera. |
| D29-06 | **Vocabulario oficial obligatorio.** Los valores de tipo y estado solo se fijan con un respaldo documental oficial citado. Mientras falte, `OFFICIAL_VOCABULARY` es `None` y no se puede construir ningún mapeador real (fallo cerrado). En el modo H11 los valores se leen de un archivo de configuración fuera del repositorio (formato `H11-SRI-RUC-VOCABULARY v1`, compartido por el minimizador y el importador), que debe tener `enabled: true`, citar su respaldo en `reference` y asignar todos los estados. La copia del repositorio es un antecedente deshabilitado. |
| D29-07 | **Identificador.** En el modo H11, `NUMERO_RUC` (13 caracteres, según el diccionario) se trata como un valor opaco y completo, sin descomponerlo ni dar significado a sus dígitos. En la forma sintética se exige `SYN` seguido de 13 dígitos. |
| D29-08 | **Grupos.** El diccionario no documenta subtipos. Toda organización va a `other_non_natural` (V18 «Otro tipo») salvo que una fuente oficial documente otra cosa. V20 se deriva solo cuando `CODIGO_CIIU` tiene la forma canónica; si no, queda «no derivada»; también queda así cuando los establecimientos tienen actividades distintas (D29-11). Para esta prueba, V18 y V20 no se validan. |
| D29-09 | **Evidencia.** Solo se conservan huellas, recuentos, tamaños y tiempos: ningún nombre, RUC ni fila, ni en el repositorio, ni en los registros, ni en el Drive de la memoria. |
| D29-10 | **Caducidad.** El modo H11 se retira al cerrar HER-11. Su uso en R1 exige un ADR nuevo. |
| D29-11 | **Consolidación por RUC** (025-E, hallazgo H-1 del [ensayo integral](../HERMES-HER-11-INTEGRAL-REHEARSAL.md); aceptada por el responsable en 025-F). Es una regla exclusiva del modo H11: el catastro trae una fila por establecimiento, cada una con su CIIU.<br>(a) Las filas de un mismo RUC cuyos datos esenciales coinciden (clase, razón social y estado) se consolidan en una sola organización.<br>(b) Si solo difieren las actividades CIIU, incluida una no canónica frente a una canónica, la organización se conserva con la actividad **no determinada**: sin código ni esquema, que es la representación existente, de modo que V20 no se deriva.<br>(c) Cada organización así resuelta se cuenta en `activity_undetermined` (salida de `build` y manifiesto), sin registrar valores.<br>(c′) Revisión 3: el nombre comercial, que va por establecimiento, se conserva si todos los establecimientos que tienen uno coinciden. Si no coinciden, se omite y se cuenta en `trade_name_undetermined`. Nunca rechaza la organización.<br>(d) Cualquier otra diferencia sigue rechazando todas las filas de ese RUC como `conflicting_duplicate`, y una persona natural o un tipo desconocido sigue rechazando la entrega entera (D29-05).<br>(e) El modo ordinario no cambia: sus manifiestos no incluyen el recuento y sus huellas fijadas no varían. |

## Alternativas consideradas

1. **Relajar las comprobaciones sintéticas de forma general.** Se descarta: rompe RB-14 en el entorno ordinario.
2. **Probar con PostgreSQL y una campaña S1.** Se descarta para esta prueba: arrastra V-04, V-11, `r0006` y la K02 sin aportar nada a la medición del buscador.
3. **Filtrar las personas naturales por la estructura del RUC.** Se descarta: es una inferencia sin respaldo documental.
4. **Conservar el nombre comercial.** Se aplazó en la revisión 1, porque va por establecimiento y provocaba `conflicting_duplicate`. Se adopta en la revisión 3 con la regla D29-11 (c′).
5. **Un formato de instantánea compacto o un índice** para el catálogo nacional. Se descarta por ahora (YAGNI): el escenario sintético de 400 000 organizaciones cabe en 109 MB, se transfiere comprimido (11,8 MB) y busca con un p95 de 84 ms tras acotar la selección de resultados. Se reconsiderará si el catálogo real supera el tope.

## Consecuencias

- La prueba mide el tamaño real, el tiempo de carga y la latencia de búsqueda sin tocar el entorno ordinario.
- Ninguna versión del catálogo ni instantánea H11 es válida para una campaña: el CHECK de `r0006` y el selector ordinario solo admiten `SYN-UED-SEL`.
- Hasta que el SRI u otra fuente oficial documente los valores de tipo, la prueba no puede ejecutarse.
- Las organizaciones con varios establecimientos de actividades distintas aparecen en el buscador con la actividad «no derivada (NS)» (D29-11).

## Validación

**Hecho (solo con datos sintéticos):**
- Implementación del modo H11 (025-C), minimizador (025-B), ensayo integral (025-D) y ajuste final (025-E).
- Preparación técnica sintética concluida en 025-F.
- Véanse el [procedimiento](../HERMES-HER-11-H11-RUNBOOK.md) y el [ensayo](../HERMES-HER-11-INTEGRAL-REHEARSAL.md).

- Revisión 3 (025-G): varias provincias en una entrega, nombre comercial y medición a escala nacional sintética ([procedimiento](../HERMES-HER-11-H11-RUNBOOK.md) §5).

**Pendiente (responsable):** firma de la [autorización única](../HERMES-ADR-0029-ACCEPTANCE.md), con las decisiones A-1 a A-7.
