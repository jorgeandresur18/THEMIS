# HERMES HER-08 — Verificación focalizada sobre `93d3705`

**Dictamen: FAVORABLE CON OBSERVACIONES.** No hay defectos bloqueantes para datos sintéticos en R0/S0. Cuatro observaciones de prioridad alta (O-1, O-2, O-3, O-4) deben corregirse **antes del cierre técnico de HER-08 y antes de cualquier fuente real**. Se proponen como bloque 0 de HER-09 (§6).

**HER-08 no queda cerrado técnicamente.** Tras este cotejo, el responsable aceptó [ADR-0028](adr/0028-directorio-unificado-empleadores.md) **parcialmente y solo para R0/S0**: D28-01 a D28-06 y D28-11 a D28-14, con fuentes previamente minimizadas. D28-07 a D28-10 siguen *Propuestas*.

## 1. Alcance, método e independencia

- **Objeto:** el commit `93d3705` de `work/her-07-design`, exportado con `git archive` a un directorio aparte para no depender del árbol de trabajo.
- **Fuentes de contraste:**
  - ADR-0028 (D28-02 a D28-06 y D28-12);
  - [diseño de HER-07](HERMES-HER-07-UED-DESIGN.md) §4, §5, §13 y §16;
  - [registro de HER-08](HERMES-HER-08-RECORD.md);
  - ADR-0010 y ADR-0011.
- **Dos revisiones:**
  1. Una revisión de **solo lectura** del código, las pruebas y los documentos, hecha por una sesión del agente **sin el contexto de la implementación**. No modificó nada ni ejecutó comandos.
  2. Comprobaciones ejecutadas por el agente que implementó HER-08.
- **Independencia limitada.** Ambas revisiones las hace el mismo modelo que escribió el código. Este cotejo no sustituye una verificación humana ni una verificación independiente formal.
- **Restricciones respetadas:**
  - sin pruebas pesadas ni PostgreSQL;
  - `--network none`;
  - sin cambios funcionales: solo se tocan documentos;
  - `main` y la rama E2 intactas;
  - datos exclusivamente sintéticos.

## 2. Decisiones ratificadas por el responsable

Ratificadas para R0/S0 como decisiones de diseño:

| Decisión | Contenido |
|---|---|
| **D-32** | Directorio unificado de empleadores gestionado por HERMES |
| **D-37** | Separación conceptual entre organización, establecimiento y lugar de trabajo |

- Se registran en ADR-0028, en el diseño §11.1 y en este documento.
- El acta de la ERS v0.8 no se modifica: su matriz conserva el estado histórico.
- La ratificación **no** acepta ADR-0028 ni habilita fuentes reales, el selector ni R1.

## 3. Comprobaciones ejecutadas

| Comprobación | Resultado |
|---|---|
| `test_hermes_ued.py` y `test_research_architecture.py` sobre la exportación | 42 aprobadas |
| Ruff (`check` y `format --check`) y mypy estricto, 11 archivos | Sin errores |
| **Reproducibilidad entre entornos:** dos ejecuciones en Linux con `PYTHONHASHSEED` 1 y 987654, `TZ` UTC y America/Guayaquil, `LANG` C y es_EC, y directorios de trabajo distintos | Archivos idénticos byte a byte; huella `ea150fad…a535` |
| **Reproducibilidad entre plataformas:** el anfitrión Windows (Python 3.13.17) frente al contenedor Linux (3.13.18) | Misma huella |
| Finales de línea de los datos de prueba | `.gitattributes` fija `eol=lf`: la conversión de Windows no altera las huellas de entrada |
| **Orden de las fuentes invertido** | Organizaciones y afirmaciones idénticas, pero **el manifiesto y la huella cambian** (O-1) |
| **Directorio padre de la salida inexistente** | Traza sin capturar **con la ruta** y código de salida 1, no documentado (O-2) |
| **Persona natural por otra fuente o por otra fila**, con un guion temporal fuera del repositorio | **Confirmado:** el identificador rechazado como persona natural entra como `company` si aparece en `SYN-SOC` o en otra fila de `SYN-TAX` con una clase de organización (O-3) |
| Versión de Unicode de la normalización | 15.1.0; no consta en el manifiesto (O-6) |

## 4. Correspondencia entre ADR-0028, UED-CANON v1, código y pruebas

| Elemento | Resultado |
|---|---|
| D28-02 (clases sin persona natural; solo licencia sintética) | Conforme |
| D28-03 (identidad por identificador exacto; homónimos separados) | Conforme |
| D28-04 (contrato cerrado; rechazos contados; sin archivo original) | Conforme, con O-3 y la limitación CSV (§5) |
| D28-05 (afirmaciones, conflictos, precedencia provisional) | Conforme; afirmaciones sin valor normalizado (O-8) |
| D28-06 (normalización compartida) | Conforme en HERMES. Difiere de la de DIK-03 (O-9); formas societarias sin puntos no reconocidas (O-10) |
| D28-12 (interfaz, proceso común, P2 y P3 desactivados, solo comando local) | Conforme; el descriptor y el contrato no se versionan por contenido (O-6) |
| Campos de UED-CANON v1 (§13.2) | **Conformes:** todos presentes en `canonical.py` |
| Diseño §4 frente a §13.2 | §4 admite un nombre comercial de establecimiento que v1 no tiene (O-11) |
| Separación de dominios | **Conforme:** solo biblioteca estándar; nada fuera del paquete lo importa; `themis.research` no importa `themis.hermes`; sin módulos de red ni de base de datos |
| Todo o nada en `build` | **Conforme:** todos los descriptores se comprueban antes de leer y cualquier fallo lanza `ImportRejected` antes de devolver nada |
| Todo o nada en `write` | Conforme en el diseño (directorio temporal y renombrado), pero sin prueba de un fallo durante la escritura (O-12) y con O-2 |

## 5. Limitación del procesamiento CSV (se conserva)

- El módulo `csv` divide cada línea completa en memoria antes de eliminar las columnas descartadas. Los valores descartados no llegan a ningún registro, recuento, salida ni mensaje, **pero se leen**.
- Por eso, **cualquier importación real exige una fuente previamente minimizada**:
  - solo con las columnas admitidas por su contrato;
  - sin filas de personas naturales;
  - **sin columnas descartadas en su contrato**.
- Una columna personal o una fila de persona natural en una fuente real rechazan la entrega entera.
- La minimización la hace la institución o un procedimiento aprobado fuera de THEMIS (D-26, D-40).
- Las columnas descartadas quedan reservadas a fuentes sintéticas.
- Registrado en ADR-0028 D28-04, en el diseño §4, en el registro de HER-08 §4 y en la lista 40-10 de la [evaluación de fuentes](HERMES-HER-07-SOURCES-ASSESSMENT.md).

## 6. Observaciones

| ID | Prioridad | Hallazgo | Corrección propuesta (HER-09, bloque 0) |
|---|---|---|---|
| **O-1** | Alta | El orden de las fuentes cambia la huella aunque los datos sean idénticos | Ordenar las fuentes del manifiesto por código; prueba de invariancia al orden |
| **O-2** | Alta | `write` no captura `OSError`: si falta el directorio padre, el disco está lleno o falta permiso, la traza muestra la ruta del operador y la salida es 1 | Convertir `OSError` en `ReleaseWriteError("write_failed")`, salida 3 sin ruta; prueba con un fallo a mitad de la escritura que compruebe la limpieza |
| **O-3** | Alta | Un identificador rechazado como persona natural o de clase desconocida entra por otra fuente o por otra fila | Conjunto en memoria, nunca escrito, de identificadores excluidos por clase, aplicado a todas las filas y fuentes de la versión. En contratos de fuentes minimizadas, una persona natural rechaza la entrega. Pruebas de ambas vías |
| **O-4** | Alta | `stat().st_size` es 0 en una FIFO o un dispositivo, y `read_bytes()` lee sin límite | Exigir un archivo regular y leer como máximo `max_bytes + 1` |
| O-5 | Media | Un código de fuente inválido se repite en mensajes y registros; `__context__` conserva la excepción original aunque se suprima | No repetir códigos inválidos; lanzar fuera del bloque `except` para que `__context__` sea `None`, con su prueba. **Corrección del registro:** decía «sin la excepción original encadenada», y era impreciso |
| O-6 | Media | El manifiesto solo registra `contract_version`, que es una cadena manual, y no `terms_verified_on`, la versión de Unicode ni la versión de la rutina de normalización | Huella del contrato (columnas y límites), descriptor completo, `unicodedata.unidata_version` y la versión de la rutina en el manifiesto |
| O-7 | Media | `map_soc` ignora sin aviso un sufijo de establecimiento | Rechazarlo (`invalid_value`) |
| O-8 | Documental | Las afirmaciones no llevan valor normalizado ni la versión de la fuente | Resolver en la persistencia de HER-09: cada afirmación referencia su versión de fuente |
| O-9 | Documental | La normalización del UED difiere de la de DIK-03 (puntuación y espacios), así que los `legal_name_norm` no son comparables | DIK-03 no cambia. Si alguna vez consume el UED, hace falta un ADR que sustituya a ADR-0011 |
| O-10 | Media | «SA» y «SAS» sin puntos no se reconocen como forma societaria | Añadirlas a la lista sintética y al vector compartido |
| O-11 | Documental | El diseño §4 admite nombre comercial por establecimiento; UED-CANON v1 no | Ajustar §4 a v1; un nombre por establecimiento exigiría `UED-CANON v2` |
| O-12 | Media | **Huecos de pruebas:** no hay fallo provocado dentro de `write`; la prueba «atómica» no prueba la atomicidad; la exclusión previa de la persona natural solo se compara con el identificador y el nombre; no se prueban `institution` ni `dataset` vacíos (`dataset` ni se comprueba); la prueba de arquitectura no resuelve importaciones relativas ni detecta las dinámicas, y su lista de funciones de escritura es corta | Ampliar las pruebas; comprobar también `dataset` |
| O-13 | Baja | **Escritura:** si el proceso se mata, puede quedar `.ued-partial-*`; hay una carrera entre `exists()` y `rename` (en POSIX, un directorio vacío creado entre ambos se reemplazaría); no hay `fsync` | Documentar; opcionalmente `fsync` y comprobación posterior |
| O-14 | Documental | AC28-35 dice que un campo no previsto «se descarta», pero el código rechaza el archivo entero, que es lo correcto según D28-04 | Corregir la redacción de AC28-35 |
| O-15 | Media | Para HER-10: `unicodedata.combining()` no equivale a la categoría `M` que usaría el dispositivo (`\p{M}`) | Alinear la definición en el vector compartido antes de HER-10 |

**Correcciones hechas en el registro de HER-08:**

- **AC28-04 pasa a parcial:** la fila de persona natural se rechaza, pero su identificador puede entrar por otra vía (O-3).
- **AC28-02:** se precisa que la reproducibilidad exige el mismo orden de fuentes (O-1).
- **AC28-34:** se precisa que el fallo durante `write` no está probado (O-12).

## 7. Conclusión

- **Favorable con observaciones** para continuar con datos sintéticos.
- **El cierre técnico de HER-08 queda condicionado** a corregir y verificar O-1 a O-7 y O-12.
- Antes de cualquier fuente real siguen siendo obligatorios:
  - la fuente previamente minimizada (§5);
  - D-40;
  - la revisión jurídica (D-26).

## 8. Verificación de las correcciones (bloque 0)

El responsable autorizó el bloque 0 y la aceptación parcial de ADR-0028. Se aplicó sobre `076c4ea` y se verificó con los mismos ensayos de §3, con `--network none` y sin PostgreSQL.

| Observación | Corrección | Comprobación |
|---|---|---|
| **O-1** | Fuentes ordenadas por código en el proceso y en el manifiesto | Mismos bytes con el orden invertido; prueba de invariancia |
| **O-2** | `OSError` en la escritura convertido en `write_failed`, sin ruta; salida 3 | Directorio padre inexistente: `refused: write_failed`, salida 3, sin traza ni ruta |
| **O-3** | Exclusión en memoria de los identificadores de persona natural o clase desconocida en todas las filas y fuentes; motivo `excluded_identifier` | El guion de §3 ya no los admite por ninguna de las dos vías; datos de prueba con ambas vías |
| **O-4** | Solo archivos regulares, comprobados antes y después de abrir; lectura de `max_bytes + 1` como máximo | FIFO y `/dev/zero` rechazados (`provider_not_regular_file`) sin leer |
| **O-5** | Código de fuente inválido sustituido por `None`; excepciones lanzadas fuera del `except` | `__context__` y `__cause__` vacíos; el código inválido no aparece |
| **O-6** | Manifiesto `UED-RELEASE v2`: descriptor completo, huella del contrato, `minimized`, `terms_verified_on`, versión de normalización (`UED-NORM-2`) y de Unicode | Prueba de procedencia |
| **O-7** | `SYN-SOC` rechaza el sufijo de establecimiento (`invalid_value`) | Prueba |
| **O-10** | «SA» y «SAS» sin puntos reconocidos | Vector compartido ampliado (16 casos, con falsos positivos) |
| **O-12** | Fallo provocado a mitad de la escritura y de la publicación; orden de lectura de columnas registrado; `institution` y `dataset` vacíos (`dataset` ya se comprueba); resolución de importaciones relativas; funciones de escritura y llamadas dinámicas ampliadas | 48 pruebas de HER-08 aprobadas |
| **Modo minimizado** | `Contract.minimized`: sin columnas descartadas; persona natural o clase desconocida rechazan la entrega; una licencia no sintética exige contrato minimizado (`not_minimized`) | Pruebas con datos sintéticos |
| **Versión anterior** | `publish`: versiones inmutables bajo una raíz y puntero `CURRENT` sustituido de forma atómica al final; `verify` y `current` comprueban las sumas | Fallo en los archivos o en el puntero: la versión anterior sigue vigente e intacta, sin restos |

**Resultados:**

- Ruff y mypy estricto: sin errores en 11 archivos.
- 48 pruebas de HER-08 y 8 de arquitectura aprobadas.
- Cobertura por módulo: del 93 % al 98 %.
- **Nueva huella de referencia:** `f903fea54b5d3a4f78bb427daf456ff27b0d31c9fca671f3be0ba87148c6ed7f` (Unicode 15.1.0).
  - Es idéntica en dos entornos Linux con variaciones, con el orden de las fuentes invertido y en Windows.
  - La anterior, `ea150fad…a535`, queda como referencia histórica de `93d3705`.
- Las organizaciones (15), los establecimientos (4) y las afirmaciones (122) no cambian.
- Ninguna salida contiene los identificadores excluidos ni los marcadores de las columnas descartadas.

**Siguen abiertas, sin bloquear:** O-8 (HER-09, persistencia), O-9, O-11, O-13 (documentada), O-14 (corregida en el diseño) y O-15 (HER-10).

**Conclusión:** HER-08 queda **conforme para R0/S0, sin defectos bloqueantes**. El cierre técnico formal corresponde al responsable.