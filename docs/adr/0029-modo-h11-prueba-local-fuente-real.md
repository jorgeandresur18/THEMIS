# ADR-0029: Modo H11 para una prueba local del buscador con una fuente P1 real

- **Estado:** Propuesto
- **Fecha:** 2026-12-25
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
| D29-01 | **Alcance.** El modo H11 sirve solo para HER-11: una provincia, P1 y el buscador en el equipo del responsable. Quedan fuera la campaña, la base científica, la base del directorio (`0012`), la publicación, DEV, DEMO, cualquier despliegue y cualquier proveedor automático (P2/P3). |
| D29-02 | **El entorno sintético ordinario no cambia.** Las comprobaciones de RB-14 siguen siendo las mismas por omisión: `PROVIDERS`, `MAPPERS`, el modelo canónico, los formatos y el selector. Toda prueba del repositorio usa solo datos `SYN`. |
| D29-03 | **Aislamiento del modo H11** (no implementado; requiere autorización aparte):<br>(a) está deshabilitado por defecto y solo lo activa una opción explícita de línea de órdenes junto con una variable de entorno con el identificador del acta que lo autoriza;<br>(b) usa códigos propios (`H11-UED-x.y.z`, `H11-UED-SEL-x.y.z`) que nunca coinciden con `SYN-`, y fuera del modo se rechazan;<br>(c) rechaza toda ruta de entrada o salida situada dentro del repositorio;<br>(d) el selector solo carga una instantánea H11 cuando la página se sirve desde `localhost` o `127.0.0.1` y el pin llega por una variable de entorno local, con la instantánea fuera del repositorio, montada en solo lectura, sin copia en `apps/web/public` versionado;<br>(e) el servidor de la prueba escucha solo en la interfaz de bucle local. |
| D29-04 | **Minimización previa fuera de THEMIS** (D28-04). Un procedimiento aprobado (D-H11-3) lee el archivo publicado, conserva solo las columnas de D29-05 y descarta las filas de personas naturales con los **valores oficiales documentados** de `TIPO_CONTRIBUYENTE`, antes de cualquier otro tratamiento. **Nunca se clasifica por los dígitos del RUC** ni por el nombre. |
| D29-05 | **Contrato `SRI-RUC-CONTRACT-1`** (minimizado; implementado en `themis.hermes.ued.sri_ruc`, no registrado):<br>- columnas: `NUMERO_RUC`, `RAZON_SOCIAL`, `TIPO_CONTRIBUYENTE`, `ESTADO_CONTRIBUYENTE`, `CODIGO_CIIU`;<br>- las otras 16 columnas del diccionario no llegan a THEMIS, entre ellas el nombre comercial, que va por establecimiento, las fechas, los lugares y las marcas tributarias;<br>- una columna adicional rechaza la cabecera;<br>- una persona natural o un tipo desconocido rechaza la entrega entera. |
| D29-06 | **Vocabulario oficial obligatorio.** Los valores de tipo y estado solo se fijan con un respaldo documental oficial citado. Mientras falte, `OFFICIAL_VOCABULARY` es `None` y no se puede construir ningún mapeador real (fallo cerrado). |
| D29-07 | **Identificador.** En el modo H11, `NUMERO_RUC` (13 caracteres, según el diccionario) se trata como un valor opaco y completo, sin descomponerlo ni dar significado a sus dígitos. En la forma sintética se exige `SYN` seguido de 13 dígitos. |
| D29-08 | **Grupos.** El diccionario no documenta subtipos. Toda organización va a `other_non_natural` (V18 «Otro tipo») salvo que una fuente oficial documente otra cosa. V20 se deriva solo cuando `CODIGO_CIIU` tiene la forma canónica; si no, queda «no derivada». Para esta prueba, V18 y V20 no se validan. |
| D29-09 | **Evidencia.** Solo se conservan huellas, recuentos, tamaños y tiempos: ningún nombre, RUC ni fila, ni en el repositorio, ni en los registros, ni en el Drive de la memoria. |
| D29-10 | **Caducidad.** El modo H11 se retira al cerrar HER-11. Su uso en R1 exige un ADR nuevo. |

## Alternativas consideradas

1. **Relajar las comprobaciones sintéticas de forma general.** Se descarta: rompe RB-14 en el entorno ordinario.
2. **Probar con PostgreSQL y una campaña S1.** Se descarta para esta prueba: arrastra V-04, V-11, `r0006` y la K02 sin aportar nada a la medición del buscador.
3. **Filtrar las personas naturales por la estructura del RUC.** Se descarta: es una inferencia sin respaldo documental.
4. **Conservar el nombre comercial.** Se aplaza: en el catastro va por establecimiento y haría que una organización entrara en conflicto consigo misma (`conflicting_duplicate`).

## Consecuencias

- La prueba mide el tamaño real, el tiempo de carga y la latencia de búsqueda sin tocar el entorno ordinario.
- Ninguna versión del catálogo ni instantánea H11 es válida para una campaña: el CHECK de `r0006` y el selector ordinario solo admiten `SYN-UED-SEL`.
- Hasta que el SRI u otra fuente oficial documente los valores de tipo, la prueba no puede ejecutarse.

## Validación pendiente

- Aprobación de este ADR y autorización de la implementación del modo H11 (D29-03).
- Respaldo documental de los valores de `TIPO_CONTRIBUYENTE` y `ESTADO_CONTRIBUYENTE` (acta H11-0, M-1 y M-2).
- Procedimiento de minimización (D-H11-3) y decisiones de custodia y conservación (D-H11-2, D-H11-4).
- Revisión jurídica (D-26), aplazada a R1 si el responsable la acepta así (acta H11-0, T-4).
