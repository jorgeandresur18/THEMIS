# THEMIS — Preparación de HER-11: prueba controlada del catastro del SRI de una provincia (P1)

**Estado:** **propuesta preparada en 024-F.34**, sin aprobación. **No autoriza la ejecución.**
- **Sin obtener:** no se descargó, abrió ni importó ningún archivo real, y no se consultó ningún portal.
- **Sin cambios técnicos:** no hay código, esquema, contrato ni dependencias de HER-11.
- **Autorizaciones previas:** ejecutar HER-11 exige las del §5, la de la fuente y la del tratamiento entre ellas.
- **Referencias jurídicas:** las de este documento quedan **pendientes de verificación** (D-26).

## 1. Objetivo

Comprobar, con **una sola fuente real** y en un entorno desechable, que la cadena ya cerrada para R0/S0 funciona con un archivo oficial y no solo con fuentes `SYN`:
- proveedor P1, proceso común y versión del UED (HER-08 y HER-09);
- instantánea `UED-SEL` (HER-10a);
- selector S1 (HER-10b).

La fuente es el catastro del RUC del SRI, en su publicación de datos abiertos por provincia. Las respuestas del cuestionario siguen siendo **exclusivamente sintéticas**.

El incremento persigue tres cosas:
- medir el tamaño real de la proyección (40-8, opción L frente a K);
- verificar la minimización y el filtrado de personas naturales con datos reales;
- detectar lo que las fuentes sintéticas no anticipan.

## 2. Alcance propuesto

| Dentro | Fuera |
|---|---|
| Un archivo provincial del catastro del RUC, obtenido **a mano** por el responsable de la publicación oficial de datos abiertos (P1, diseño HER-07 §13) | P2 y P3, la consulta de RUC en línea, cualquier descarga automatizada o *scraping* (AGENTS.md §4.6, RNF-25) |
| Una sola provincia, elegida por el responsable (D-H11-1) | Otras provincias y otras fuentes (Supercias, SEPS, entidades públicas, SUIOS) |
| Contrato de fuente `SRI-RUC` para P1 y su tabla de correspondencia con V18 y V20, con pruebas sobre datos `SYN` en el repositorio | Datos reales en el repositorio, en sus pruebas o en sus registros |
| Importación, versión, medición e instantánea en **perfiles desechables** | DEV, DEMO y `main` como lugar de datos |
| Campaña S1 desechable con **respuestas sintéticas** (`SYN`) sobre la instantánea real, sin participantes | Personas, R1, análisis o publicación de S1 y PA-23 de S1 (sigue detenido por F29-A03) |

## 3. Riesgos específicos

1. **Personas naturales.** El catastro las incluye en el mismo conjunto, a menudo con el nombre del negocio igual al personal (evaluación de fuentes §3). Deben excluirse **antes de cualquier tratamiento**, con una entrega previamente minimizada (ADR-0028 D28-04, comprobación 40-10).
2. **Repositorio público.** Ni el archivo, ni sus derivados, ni la instantánea, ni las muestras pueden entrar en Git ni en sus registros. Fuera del repositorio solo se conservan huellas y recuentos agregados.
3. **Instantánea con nombres reales.** El selector descarga la instantánea completa en el navegador. Solo puede servirse en un perfil desechable y local, nunca en `apps/web/public` versionado ni en un despliegue.
4. **Procedencia.** Con V-04 (F29-M06) abierto, una entrega reutilizada conserva los metadatos de obtención de la primera, así que no hay trazabilidad fiable de una fuente real.
5. **Errores con datos reales.** V-11 (R-H9-5) deja propagar excepciones de `persist`, que podrían arrastrar valores a los registros.
6. **Licencia y finalidad.** La licencia declarada (CC BY, según el SRI) y su compatibilidad con la protección de datos y con la finalidad de investigación están pendientes de verificación (40-2, 40-6, D-26).

## 4. Pasos propuestos (solo tras el §5)

| Paso | Contenido | Evidencia |
|---|---|---|
| H11-0 | Registro de las autorizaciones del §5 y de las decisiones D-H11-1 a D-H11-5 | Acta |
| H11-1 | Corrección de V-04 y V-11, con pruebas sintéticas | Commit y pruebas |
| H11-2 | Contrato `SRI-RUC` (P1): columnas admitidas, columnas descartadas sin leer, filtrado de personas naturales y correspondencia con V18 y V20, todo probado con archivos `SYN` que imitan solo la forma | Commit y pruebas |
| H11-3 | Obtención manual del archivo provincial por el responsable, fuera del repositorio, con su SHA-256, fecha y URL de la ficha (40-1, 40-5, 40-7) | Huella, sin contenido |
| H11-4 | Minimización previa según el procedimiento aprobado (40-10) | Huella de la entrega minimizada y recuentos agregados |
| H11-5 | Importación P1 en un perfil desechable, versión del UED, medición (40-8) e instantánea | Huellas, recuentos y tiempos; ningún valor |
| H11-6 | Campaña S1 desechable con respuestas `SYN`: selector, envío, retiro y recuperación | Registro sin K02, códigos ni nombres |
| H11-7 | Retirada de los perfiles y tratamiento del archivo real según D-H11-4 | Constancia de retirada |

## 5. Autorizaciones y decisiones previas (ninguna concedida)

| ID | Requisito |
|---|---|
| A-H11-1 | **Autorización de la fuente**: D-40 completada para el catastro del RUC (40-1 a 40-10) y D-33, fuente principal |
| A-H11-2 | **Autorización del tratamiento**: revisión jurídica (D-26) de la licencia, de la finalidad y de la protección de datos, incluido el filtrado de personas naturales |
| A-H11-3 | **Datos reales antes de la Puerta B.** AGENTS.md §4.4 limita el proyecto a datos sintéticos hasta la Puerta B, que sigue cerrada. Un directorio real de entidades es un dato real. Hace falta una decisión expresa del responsable: abrir el tramo correspondiente de la Puerta B o registrar una excepción acotada a HER-11. **Este documento no la resuelve** (AGENTS.md §3: conflicto informado, no resuelto en silencio) |
| A-H11-4 | ADR o revisión de ADR-0028 para la primera fuente real (ADR-0028 está aceptado solo parcialmente y para R0/S0; D28-07 a D28-10 siguen *Propuestas* fuera de la instantánea sintética) |
| A-H11-5 | Autorización expresa de HER-11, con su alcance, y de la red solo para la descarga manual del responsable (AGENTS.md §10) |
| D-H11-1 | Provincia de la prueba (propuesta: una provincia con un volumen moderado, para medir sin exponer más de lo necesario) |
| D-H11-2 | Dónde residen el archivo y los perfiles: disco local cifrado, fuera de Drive y del repositorio |
| D-H11-3 | Quién y cómo hace la minimización previa (40-10) |
| D-H11-4 | Plazo de conservación y borrado del archivo real y de sus derivados |
| D-H11-5 | Si la prueba debe repetirse con una segunda versión publicada, para ejercitar el historial (HER-09) |

## 6. Criterios de aceptación propuestos

| ID | Criterio |
|---|---|
| AC-H11-01 | Ninguna persona natural llega al UED, a la instantánea ni a los registros. Se prueba con `SYN` y se comprueba con recuentos agregados sobre el archivo real |
| AC-H11-02 | El repositorio, los registros y la evidencia no contienen nombres, RUC ni filas reales, solo huellas y recuentos |
| AC-H11-03 | La procedencia de cada entrega P1 queda registrada por entrega (V-04 resuelto) |
| AC-H11-04 | Una fila rechazada no deja valores en los registros (V-11 resuelto) |
| AC-H11-05 | La instantánea se construye solo con la entrega P1 verificada (restricción de V-06 y V-07) y su huella coincide con la fijada por la campaña desechable |
| AC-H11-06 | La campaña desechable admite solo respuestas `SYN`, que llevan únicamente V18, P18, V20 y PAR. S1 no se analiza ni se publica |
| AC-H11-07 | La medición registra el tamaño de la instantánea, el tiempo de carga y la latencia de búsqueda en el equipo de referencia (40-8, F29-M08) |
| AC-H11-08 | Al terminar no queda ningún perfil, volumen ni copia del archivo fuera de lo decidido en D-H11-4 |

## 7. Relación con otros pendientes

- **No depende de** la remediación de prioridad 1 de 024-F.29 (M01, M02, M04 y M05), salvo M06, que es V-04 y se incluye en H11-1.
- **No habilita:** R1, el ofrecimiento de S1 a personas (UX-05), CP-10 ni el congelamiento del instrumento.
- **Siguiente paso:** las decisiones del §5. Mientras no se tomen, HER-11 sigue preparado y sin autorizar.
