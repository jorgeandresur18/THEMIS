# HERMES HER-08 — Núcleo de proveedores y proceso común del UED: registro

**Estado:** **implementado con datos exclusivamente sintéticos**, en la rama `work/her-07-design` a partir de `8b6b72e`, sin integrar en `main` y **sin cierre técnico**. **Verificación focalizada sobre `93d3705`: FAVORABLE CON OBSERVACIONES** ([acta](HERMES-HER-08-VERIFICATION.md)). **Bloque 0 de correcciones aplicado y verificado** (acta §8): O-1 a O-7, O-10, O-12, modo de fuentes minimizadas, publicación atómica con conservación de la versión anterior y exclusión de identificadores de personas naturales en todas las fuentes. HER-08 queda **conforme para R0/S0, sin bloqueantes**; el cierre técnico formal corresponde al responsable.

- El responsable autorizó expresamente el alcance mínimo del [diseño §16](HERMES-HER-07-UED-DESIGN.md#16-alcance-mínimo-propuesto-para-her-08-pendiente-de-aprobación).
- [ADR-0028](adr/0028-directorio-unificado-empleadores.md): *Propuesto* durante la implementación; después, aceptado parcialmente solo para R0/S0; D28-07 a D28-10 *Propuestas* (tras la [verificación](HERMES-HER-08-VERIFICATION.md)).
- **Desviación registrada:** el diseño pedía aceptar ADR-0028 (D28-01 a D28-06 y D28-12 a D28-14) y decidir D-32 y D-37 antes de HER-08. El responsable autorizó implementar sin esa aceptación previa, y el ADR se mantiene *Propuesto* por instrucción expresa. D-32 y D-37 siguen pendientes.

**Límites:**

- Sin PostgreSQL, migraciones, rutas HTTP, red ni selector web.
- Sin cambios en MNEMOSYNE, en el dominio B, en DIK-03, en `companies` ni en `SYN-DIRECTORY`.
- Sin DEV ni DEMO. La rama E2 (`work/r1-preparation-e0`) no se tocó.
- Sin dependencias nuevas: solo la biblioteca estándar de Python.
- R1 no autorizado; Puertas B y B-R cerradas.

## 1. Qué se implementó

Paquete `apps/api/src/themis/hermes/ued/`:

| Módulo | Contenido |
|---|---|
| `canonical.py` | Modelo canónico `UED-CANON v1`. Las clases de organización (`company`, `public_entity`, `eps_organization`, `nonprofit`, `other_non_natural`) no incluyen a las personas naturales, que no pueden representarse. Invariantes: identificador `SYN` + 10 dígitos, nombres «SINTÉTICA», códigos de actividad y de provincia o cantón sintéticos, establecimientos únicos. Errores con motivo cerrado y sin valores |
| `normalize.py` | Normalización compartida (ADR-0011 ampliado por D28-06): `casefold`, NFD sin marcas, puntuación, símbolos y controles convertidos en espacio, espacios colapsados. Forma societaria reconocida aparte, sin borrarla. Canonicalización del identificador (espacios, guiones, puntos, minúsculas, sufijo de establecimiento), sin dar significado a los dígitos (DU-01) |
| `contract.py` | Contratos cerrados: columnas admitidas y descartadas; una columna desconocida rechaza la entrega. Límites de tamaño y filas, UTF-8 estricto, sin NUL, CSV estricto |
| `provider.py` | Interfaz común (`describe`, `acquire`, `map`), modalidades P1, P2 y P3, descriptor con comprobaciones de fallo cerrado. **Solo P1 está habilitado**; un descriptor P2 o P3 se rechaza (`mode_not_enabled`). Solicitudes P2 (`DistributionRequest`) y P3 (`ServiceBatchRequest`, solo identificadores) declaradas para HER-09 |
| `file_provider.py` | Proveedor P1 de archivo local. No registra la ruta, que puede contener nombres de carpetas personales; el origen consta como `operator_file` |
| `sources.py` | Fuentes de prueba `SYN-TAX` (catastro tributario sintético, con personas naturales y una fila por establecimiento) y `SYN-SOC` (registro societario sintético, con columnas de representante, cargo, teléfono, dirección y capital descartadas) |
| `pipeline.py` | Proceso común. Ver §1.1 |
| `release.py` | Salida reproducible. Ver §1.2 |
| `__main__.py` | Comando local `python -m themis.hermes.ued build`; solo imprime códigos, recuentos y la huella. Salida 0 escrito, 2 rechazado, 3 destino existente |

### 1.1 Proceso común (`pipeline.py`)

1. **Descriptores antes que nada.** Se comprueban todos antes de adquirir: una fuente desactivada no se lee (AC28-01, AC28-31).
2. **Mapeo por contrato.** Cada fila da un registro canónico o un rechazo con motivo cerrado.
3. **Duplicados dentro de la misma fuente.** Las filas del mismo identificador se fusionan si sus datos de organización coinciden, y sus establecimientos se unen. Si no coinciden, se rechazan todas.
4. **Correspondencia entre fuentes** solo por identificador exacto.
5. **Afirmaciones por atributo y fuente.** Los conflictos se conservan, y la vista aplica la precedencia provisional `SYN-PREC-0.1`: `SYN-TAX` antes que `SYN-SOC`.
6. **Grupos provisionales `SYN-V18-*` y `SYN-V20-<sección>`**, con la correspondencia versionada `SYN-MAP-0.1`.
7. **Exclusión en toda la versión (bloque 0, O-3).** Los identificadores declarados persona natural o de clase desconocida en cualquier fila de cualquier fuente se excluyen de todas las fuentes; sus filas se cuentan como `excluded_identifier`. El conjunto solo existe en memoria durante la construcción.
8. **Todo o nada (AC28-34).** Cualquier fallo de cualquier fuente lanza `ImportRejected` con un código cerrado, lanzado fuera del bloque `except`: la excepción original no queda encadenada ni como contexto.

### 1.2 Salida reproducible (`release.py`)

- Cuatro archivos:
  - `organizations.jsonl` y `claims.jsonl`;
  - `manifest.json`, con la procedencia de cada fuente: modalidad, licencia, condiciones, versión del contrato, versión publicada, fecha de obtención, SHA-256 de la entrada, filas leídas y admitidas, y rechazos por motivo;
  - `SHA256SUMS`.
- JSON canónico, sin marcas de reloj.
- La huella de la versión es el SHA-256 del manifiesto.
- Escritura en un directorio temporal junto al destino y renombrado en un paso. Nunca sobrescribe. **El archivo de origen no se copia**: solo consta su huella.

## 2. Datos de prueba

`apps/api/tests/fixtures/ued/`, todos sintéticos (ADR-0010), sin números con formato de teléfono, cédula ni RUC real.

**`syn-tax-1.csv` (25 filas de datos) incluye:**

- organizaciones de cada tipo:
  - compañía con dos establecimientos en provincias distintas;
  - entidad pública con identificador y sufijo de establecimiento;
  - cooperativa, asociación de economía popular y solidaria y asociación civil;
  - fundación con nombre anterior;
  - universidades pública y sin fines de lucro;
  - otra naturaleza sin actividad;
  - compañía cerrada;
- homónimos, exactos y por forma societaria;
- variantes del identificador;
- duplicados idénticos y en conflicto;
- filas rechazadas a propósito: persona natural, clase desconocida, sin identificador, identificador sin ceros, nombre sin marca sintética y fila mal formada.

**`syn-soc-1.csv` (7 filas)** incluye coincidencias con `SYN-TAX`, un conflicto de actividad, un conflicto de clase, una compañía que solo consta aquí y un tipo de compañía desconocido.

**`normalization-vectors.json`** es el vector compartido de normalización, que reutilizará el dispositivo en HER-10.

**Versión de prueba resultante:**

- 15 organizaciones (14 en `SYN-TAX`, 6 en `SYN-SOC`, 5 en ambas);
- 4 establecimientos;
- 2 organizaciones con conflicto;
- 122 afirmaciones;
- huella `ea150fadbb52bb39d0f169bc0347b781d3e3b8cec6d9740371d0b5cc0487a535` en `93d3705` (formato `UED-RELEASE v1`);
- **tras el bloque 0:** huella `f903fea54b5d3a4f78bb427daf456ff27b0d31c9fca671f3be0ba87148c6ed7f` (formato `UED-RELEASE v2`, Unicode 15.1.0), fijada en las pruebas. Las organizaciones y afirmaciones no cambian; cambian el manifiesto y los datos de prueba, que añaden las dos vías de O-3.

## 3. Verificación

Ejecutada en TRABAJO con la imagen `themis-api:test` y `--network none`, desde una copia de trabajo en C: (Docker no monta H:). Sin PostgreSQL ni pruebas pesadas.

| Verificación | Resultado |
|---|---|
| `tests/test_hermes_ued.py` | **34 aprobadas** en `93d3705`; **48 aprobadas** tras el bloque 0 |
| `tests/test_research_architecture.py` (separación de dominios existente) | **8 aprobadas** |
| Ruff (`check` y `format --check`), 11 archivos | Sin errores |
| Mypy estricto (`--follow-imports=silent`), 11 archivos | Sin errores |
| Cobertura de líneas del paquete (complemento `_coverage`, biblioteca estándar) | 811 de 850 líneas (≈ 95 %) |

### 3.1 Criterios de aceptación

| Criterio | Estado | Prueba |
|---|---|---|
| AC28-01 | Verificado | `test_non_synthetic_licence_is_refused_without_acquiring_ac28_01`: un proveedor que falla si se lee no llega a leerse |
| AC28-02 | Verificado (bloque 0) | Salida idéntica byte a byte y huella fijada, también entre Linux y Windows y **con cualquier orden de las fuentes** (O-1 corregida); otra entrada cambia la huella registrada. La huella depende de la versión de Unicode, que consta en el manifiesto |
| AC28-03 | Verificado | Columnas descartadas ausentes de toda salida; columna desconocida rechaza el archivo; solo consta la huella del origen |
| AC28-04 | Verificado (bloque 0) | La clase se lee primero; una persona natural o una clase desconocida se rechaza sin procesar ninguna otra columna salvo el identificador, que se lee solo para **excluirlo de todas las filas y fuentes de la versión** (O-3 corregida). En una fuente minimizada, esa fila rechaza la entrega entera |
| AC28-05 | Verificado | Variantes canonicalizadas; ausente, sin ceros, alfabético o de 13 dígitos sin prefijo, rechazados |
| AC28-06 | Verificado en HERMES | Vector compartido; la parte del dispositivo es de HER-10 |
| AC28-07 | Verificado | Una organización con afirmaciones de dos fuentes |
| AC28-08 | Verificado | Duplicados en conflicto rechazados (ambas filas); idénticos fusionados |
| AC28-09 | Verificado | Homónimos exactos y por forma societaria, separados |
| AC28-10 | **Parcial** | Una fila sin identificador no se enlaza. La fuente sin identificadores (establecimientos sanitarios, `SYN-HEALTH`) es de HER-09 |
| AC28-11 | **Parcial** | Nombre anterior declarado por la fuente y organización cerrada conservada. El historial entre versiones necesita la persistencia de HER-09 |
| AC28-12 | Verificado | Conflictos de actividad y de clase conservados, con precedencia aplicada |
| AC28-30 | Verificado | Los módulos de adaptador no importan el proceso ni la salida y no llaman a funciones de escritura |
| AC28-31 | Verificado | Licencia, modalidad P2 o P3, condiciones, contrato, origen y código de fuente: cada defecto desactiva el proveedor |
| AC28-34 | Verificado (bloque 0) | Fallo en la adquisición, a mitad del mapeo o **a mitad de la escritura**: ninguna versión ni directorio parcial; en la publicación, la versión anterior sigue vigente e intacta. La excepción original no se conserva ni como `__context__` (O-5 corregida) |
| AC28-35 | Verificado para P1 | Columna no prevista; P3 queda para HER-09 |

**Comprobaciones adicionales:**

- **Ausencia de datos personales y de valores rechazados** en las cuatro salidas, en los registros (`themis.hermes.ued`), en la salida del comando y en los mensajes de error. Se comprueba con marcadores distintivos en las columnas descartadas y en las filas rechazadas.
- **La ruta del archivo** no aparece en ninguna salida.
- **Arquitectura:**
  - el paquete solo usa la biblioteca estándar y no importa módulos de red, base de datos, procesos ni `asyncio`;
  - nada fuera del paquete lo importa: no hay ruta HTTP ni consumidor de investigación;
  - `themis.research` sigue sin importar `themis.hermes`.

## 4. Limitaciones

1. **Columnas descartadas (limitación conservada).** El módulo `csv` divide la línea completa en memoria. Los valores descartados se eliminan justo después, antes de cualquier procesamiento, registro o recuento, pero los bytes sí se leen. Por eso, **cualquier importación real exige una fuente previamente minimizada** (ADR-0028 D28-04): solo con las columnas admitidas, sin personas naturales y sin columnas descartadas en su contrato. Una persona natural o una columna personal en una fuente real rechazan la entrega entera. Las columnas descartadas quedan reservadas a fuentes sintéticas.
2. **Todo en memoria.** Hay un límite de 20 MiB y 200 000 filas por fuente, ajustable por contrato, sin medición de rendimiento. Para catálogos reales habrá que decidir en HER-09 un procesamiento por flujo y medirlo.
3. **Precedencia, correspondencia y formas societarias provisionales y sintéticas.** Los grupos `SYN-V18-*` y `SYN-V20-*` no son los códigos del diccionario de MNEMOSYNE, que define OV-06-12.
4. **Sin historial entre versiones.** Cada versión se construye solo desde sus fuentes: no hay bajas ni cambios de nombre detectados entre versiones (AC28-11 parcial).
5. **La fecha de obtención la declara el operador** y no se verifica.
6. **La huella garantiza la integridad**, no la autenticidad. No hay firma de las versiones.
7. **El filtrado de personas naturales depende de la columna de clase de la fuente.** No se usa ningún indicio de los dígitos, cuya estructura real no está verificada.
8. **El comando trabaja con rutas locales.** No está integrado en los guiones de ciclo de vida.
9. **AC28-06** solo está verificado del lado de HERMES.
10. **La huella depende de la versión de Unicode** de Python (hoy 15.1.0). Consta en el manifiesto; otra versión puede dar otra huella aunque los datos sean los mismos.
11. **La exclusión de personas naturales vale dentro de cada versión.** Una versión posterior construida sin la fuente que declaró la persona natural no la conoce. Hasta la persistencia de HER-09 no hay exclusiones entre versiones.
12. **Carrera entre comprobar y renombrar el destino** (O-13): se ha estrechado, pero no se ha eliminado. En POSIX, `rename` sobre un directorio vacío creado en ese intervalo lo sustituiría. Es aceptable para un comando local de un solo operador.

## 5. Alcance propuesto para HER-09 (pendiente de autorización)

| Bloque | Contenido | Criterios |
|---|---|---|
| Persistencia | Esquema y migración del UED en un **perfil desechable** del dominio A (PostgreSQL 17), con fuentes, versiones de fuente, organizaciones, establecimientos, afirmaciones inmutables, recuentos de rechazo, conjuntos de precedencia y versiones del catálogo. Sin DEV ni DEMO. Requiere autorización del esquema (AGENTS.md §10) y actualizar DATA-MODEL | AC28-02 y AC28-07 a AC28-12 sobre la base |
| Historial | Nombres anteriores y bajas detectados entre `SYN-UED 1.0.0` y `1.1.0`, sin reescribir versiones | AC28-11 completo |
| Fuentes sintéticas | `SYN-EPS`, `SYN-NFL`, `SYN-PUB` y `SYN-HEALTH`. Esta última no tiene identificador de titular | AC28-10 completo |
| Generador | Catálogo sintético de volumen ajustable para medir el tamaño de la instantánea (DU-02) y el procesamiento por flujo | Medición documentada |
| P2 simulado | Distribución servida por un servidor local en la interfaz de bucle invertido, sin red externa: dirección fija, tamaño, tipo, límite de expansión, redirecciones rechazadas y huella | AC28-29, AC28-32 |
| P3 simulado | Servicio local por lotes de identificadores, con límites de lote y frecuencia, sin texto de búsqueda | AC28-29, AC28-33, AC28-35 |
| Transición | Proveedor `SYN-TAX2`, importación en sombra, comparación agregada, cambio de precedencia y vuelta atrás; instantáneas anteriores intactas | AC28-37 a AC28-41 |

**Condiciones de HER-09:**

- Para simular P2 y P3 hay que permitir módulos de red en adaptadores concretos, solo con la interfaz de bucle invertido. La prueba de arquitectura que hoy los prohíbe se ajustaría de forma explícita y limitada.
- Sigue sin haber fuentes reales, red externa, rutas HTTP ni selector. La instantánea del selector y su formato son de HER-10.

**Prerrequisitos que siguen abiertos:**

- aceptación de ADR-0028;
- D-32 y D-37;
- autorización expresa de HER-09 y de su esquema.
