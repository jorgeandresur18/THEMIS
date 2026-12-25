# THEMIS — HER-11: minimizador del catastro del RUC y comprobación agregada del formato (025-B)

**Estado:** **implementado y probado solo con datos sintéticos**, en la rama `work/her-11-sri`, sin integrar en `main`.
- **No autoriza** descargar el catastro, tratarlo ni abrir la Puerta B.
- **Marco:** [acta H11-0](HERMES-HER-11-H11-0-ACT.md) (firma pendiente) y [ADR-0029](adr/0029-modo-h11-prueba-local-fuente-real.md) (*Propuesto*), D29-04.
- **Referencias jurídicas:** pendientes de verificación (D-26).

## 1. Antecedente documental de `TIPO_CONTRIBUYENTE`

**Fuente:** documento PDF publicado por el IESS (`https://www.iess.gob.ec/documents/10162/38816/SRI.pdf`), de siete páginas, descargado el 25-12-2026 fuera del repositorio (SHA-256 `72af032bb8f40ddddda42654960045aff63de227b3e2057549640b003067a24d`). Es un oficio de 2007 que remite un **adendum al convenio de cooperación interinstitucional SRI–IESS**, con un anexo de estructuras de intercambio de datos. Este registro no reproduce los nombres de quienes lo firman.

**Lo que dice la página 3:**
- `TIPO_CONTRIBUYENTE`, de tipo `NOT NULL VARCHAR2(30)`, se registra «a través de una tabla con el detalle de clasificación (lov)».
- El documento lo ilustra con un **«Ejemplo»**:

  | Código | Descripción |
  |---|---|
  | 1 | PERSONAS NATURALES |
  | 2 | SOCIEDADES |
  | 21 | SECTOR PRIVADO |
  | 22 | SECTOR PUBLICO |

- La misma página da los estados `ESTADO_PERSONA_NATURAL` (ACT, STR, SDE y PAS) y `ESTADO_SOCIEDAD` (ACT, CTR y PAS), en códigos de tres letras.

**Valoración: es un antecedente y no una confirmación.**
1. Describe la estructura interna de un intercambio entre instituciones de 2007, no el conjunto de datos abiertos vigente (DD-08-2022-V01).
2. Presenta los valores como ejemplo y no como lista cerrada.
3. El catastro abierto publica la «Descripcion Tipo de contribuyente», no el código.
4. **Discrepancia:** el diccionario vigente fija para esa columna una longitud de 10 a 17 caracteres, y «PERSONAS NATURALES» tiene 18. Puede indicar que el texto vigente es otro. **No se concluye nada.**
5. Los estados vigentes (`ESTADO_CONTRIBUYENTE`, de 6 a 10 caracteres) no coinciden en forma con los códigos de 3 letras.
6. La página 2 menciona una relación entre el tercer dígito del RUC y el tipo de contribuyente. **No se usa** (H0-04).

**Consecuencias:**
- `scripts/h11/sri_ruc_vocabulary.json` recoge los valores de la página 3 con `"enabled": false` y sin codificación ni delimitador. El minimizador lo rechaza (`vocabulary_disabled`).
- `OFFICIAL_VOCABULARY` del importador sigue en `None`.
- **M-1 y M-2 siguen abiertos.**

## 2. Minimizador (`scripts/h11/sri_ruc_minimize.py`)

Es un script independiente, fuera del paquete `themis` (D28-04). Solo usa la biblioteca estándar y no accede a la red. Tiene dos órdenes.

| Propiedad | Comportamiento |
|---|---|
| Entrada | El ZIP publicado, que debe contener **un único** CSV y se lee sin extraerlo (con límite de tamaño y de razón de compresión), o el CSV directamente |
| Custodia | Rechaza entradas y salidas dentro del repositorio, en carpetas de OneDrive (variables `OneDrive*`) y en rutas con marcas de Drive o Dropbox. No imprime rutas |
| Cabecera | Debe coincidir **exactamente** con las 21 columnas de DD-08-2022-V01. El delimitador se detecta solo a partir de la cabecera: coma, barra vertical, punto y coma o tabulador |
| Codificación | Decodificación estricta en `utf-8` o `cp1252`. Un error aborta con `encoding` |
| Vocabulario | Archivo JSON con formato `H11-SRI-RUC-VOCABULARY v1`. Exige `enabled: true`, listas no vacías y sin solapamiento, codificación, delimitador y referencia documental |
| Orden de lectura | `TIPO_CONTRIBUYENTE` se lee antes que cualquier otra columna:<br>- persona natural: la fila se descarta sin tocar nada más;<br>- organización: se escriben las 5 columnas de `SRI-RUC-CONTRACT-1`;<br>- **cualquier otro valor: se aborta todo sin salida** (`unknown_type`) |
| Comparación | Exacta tras recortar espacios: sin normalizar ni adivinar. Nunca se usan el RUC ni el nombre para clasificar |
| Fila con otro número de campos | Aborta (`malformed_row`) |
| Salida | UTF-8 con comas. Se escribe en `‹destino›.partial` y se renombra solo si todo termina bien; ante cualquier fallo se borra. No sobrescribe un archivo existente |
| Informe | JSON con huellas, bytes, recuentos por fase y por valor de tipo admitido, y la referencia del vocabulario. Errores con código cerrado. Salidas: 0 (hecho), 2 (rechazado), 3 (rehusado) |
| Acta | `--act` obligatorio (identificador del acta que autoriza el tratamiento), que se copia al informe |

La salida del minimizador supera el contrato del importador. Lo comprueba la prueba `test_minimised_output_passes_the_importer_contract`.

## 3. Procedimiento de comprobación agregada del formato (P-FMT)

**Solo se ejecuta cuando estén resueltos T-1, T-2, C-1, C-2 y C-3 del acta H11-0.** Antes de esa autorización no se ejecuta sobre ningún archivo real.

1. El responsable descarga a mano el ZIP de la provincia en la carpeta de custodia (C-1) y anota su SHA-256 (`Get-FileHash -Algorithm SHA256`), la fecha y la URL.
2. Desde una copia del repositorio en esta rama, ejecuta:
   `python -I -B scripts/h11/sri_ruc_minimize.py profile --act ‹ID del acta› --input ‹ZIP›`.
   Si responde `refused: encoding`, repite con `--encoding cp1252`.
3. **El informe solo contiene agregados:**
   - huella y bytes de la entrada;
   - codificación y delimitador detectado;
   - filas y filas mal formadas;
   - para `TIPO_CONTRIBUYENTE`, `ESTADO_CONTRIBUYENTE`, `CLASE_CONTRIBUYENTE` y `ESTADO_ESTABLECIMIENTO`, los valores que tienen forma de etiqueta de categoría (mayúsculas, cifras y espacios; hasta 30 caracteres) **y aparecen al menos 10 veces**, con un máximo de 25. Del resto solo se dan el número de valores distintos y de filas;
   - máscaras de clase de carácter de `CODIGO_CIIU` (letra = `A`, cifra = `9`), con el mismo umbral;
   - histograma de longitudes de `NUMERO_RUC` y cuántos son solo cifras, sin ninguna lectura de sus dígitos;
   - longitud máxima de `RAZON_SOCIAL` y cuántas razones sociales superan los 300 caracteres.

   Nunca muestra nombres, identificadores, filas ni rutas.
4. El informe completo puede conservarse como evidencia (C-4).
5. **Criterio para habilitar el vocabulario** (lo decide el responsable en un acta):
   - **(a)** `hidden_distinct = 0` en `TIPO_CONTRIBUYENTE`, es decir, todos los valores observados son visibles;
   - **(b)** cada valor observado está asignado sin ambigüedad a «persona natural» u «organización», con respaldo documental (el antecedente del §1 más una confirmación del SRI o un documento oficial vigente);
   - **(c)** la codificación y el delimitador se copian del informe.

   Si un valor no tiene respaldo, el vocabulario queda deshabilitado. Aun habilitado, un valor no previsto aborta la minimización.
6. Solo entonces se ejecuta la orden `minimize` con un vocabulario habilitado **fuera del repositorio**. El de la rama sigue deshabilitado como antecedente.

**Riesgo residual de P-FMT:** si al menos 10 filas bien formadas tuvieran un nombre propio en la columna de tipo, ese nombre aparecería en el informe. Con la cabecera exacta y el control del número de campos es improbable, pero el responsable debe revisar el informe antes de conservarlo.

## 4. Estado de los pendientes del acta H11-0

| ID | Estado tras 025-B |
|---|---|
| M-1 | Abierto. Hay un antecedente (§1), sin confirmar. P-FMT aportará los valores observados |
| M-2 | Abierto. Antecedente de estados en códigos de 3 letras, de forma distinta a la vigente |
| M-4 | Se resolverá con P-FMT, que detecta el delimitador y comprueba la codificación |
| M-5 | **Implementado y probado con datos `SYN`**. Falta la aprobación del responsable |
| M-6 | Se medirá en la minimización |
| L-1 a L-3, C-1 a C-4, T-1 a T-7 | Sin cambios: abiertos |

## 5. Verificación

Contenedor `themis-api:test` (Python 3.13.18, Unicode 15.1), sin red:
- `test_h11_sri_ruc_minimize.py`: 15 pruebas, con 15 subpruebas;
- en total, 113 pruebas aprobadas junto con las de UED, HER-09, HER-10a y el contrato SRI;
- Ruff (comprobación y formato) sin errores;
- `mypy` sobre `src tests` sin errores, y `mypy --strict` sobre el script sin errores.

No se descargó ni se trató ningún registro real, y no se contactó con el SRI.
