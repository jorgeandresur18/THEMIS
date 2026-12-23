# MNEMOSYNE MNE-11: registro de implementación (R0/S0)

- **Estado:** **cerrado técnicamente, exclusivamente para R0/S0, en 024-E.10.8** ([acta](MNEMOSYNE-MNE-11-CLOSURE.md)), sobre `98adf9c`, tras el cotejo independiente favorable 024-E.10.7, e integrado en `main`. ADR-0026 aceptado solo para R0/S0. El acta prevalece sobre los rótulos de estado de este registro. Historial (024-E.9 a 024-E.10.6): implementado en la rama `work/mne-11-r0`.
  - En 024-E.10.5, la verificación independiente encontró el hallazgo bloqueante B-1: falta la desigualdad D ≥ 0 con tres o más publicaciones.
  - En 024-E.10.6, el responsable autorizó reducir el alcance a **dos publicaciones como máximo por campaña** (D11-10, §6).
  - **Preparado para un último cotejo independiente focalizado** (§6.4).

  [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) está *Propuesto*, con D11-01 a D11-10. La auditoría de tres publicaciones de §2.4 y §4.1 queda como antecedente: **no se habilita ni se acredita**.
- **Ámbito:** exclusivamente R0/S0 y datos sintéticos. Sin dependencias nuevas. DEV y DEMO intactos. R1, datos reales, HER-07 y el selector de empleador no se inician. Puertas B y B-R cerradas.
- **Base:** `main` = `5580b50` (cierre de MNE-10).

## 1. Qué cambia

| Pieza | Cambio |
|---|---|
| `r0004_withdrawal` (migración científica) | `withdrawal.codes`, `applied_entries` y `failed_attempts`; `admission.admit` con la huella del código (7.º parámetro); `admit_batch` con huella por fila; `withdrawal.request`, `pending` y `apply`; `snapshot.freeze` negado con retiros pendientes; registro inmutable `snapshot.publications` (D11-04 a D11-06, D11-08) |
| `domain/withdrawal_codes.py` | Código `SYN-RET-` de 128 bits con grupo de control; solo cruza la base su `sha256` (D11-01) |
| Canal A (`admission`, web) | Código devuelto una sola vez con `admitted`; `POST /v1/research/s0/withdrawals` con respuestas uniformes y límite global; página `/research/retiro` (D11-02) |
| Canal C (`intake`, `import_batch.py`) | Un código por K02, entregado dentro de la transacción (`--codes-out`) (D11-03) |
| `withdrawal/` y `scripts/research/withdraw.py` | Servicio de un solo uso `research-withdraw`: intención en el diario, borrado, `applied`; reconciliación idempotente; fallo cerrado (D11-04) |
| `analyse_snapshot.py` | Publicaciones previas tomadas del registro; comando `publish` que reproduce byte a byte antes de registrar (D11-06) |
| `analysis/report.py`, `analysis/disclosure.py` | Auditoría conjunta con retiros y n publicaciones (D11-07) y su certificación eficiente (D11-09, §2) |

## 2. Cuello de botella de la auditoría conjunta (024-E.10.2)

### 2.1 Causa

En 024-E.10, la segunda publicación del caso 120 → 116 + 20 superó 38 min de CPU sin terminar. El perfilado mostró que la primera pasada INT-1 sobre el libro conjunto ejecutaba `_simplex` sobre unas 8 000 celdas ocultas y 14 387 relaciones, a razón de 2 a 49 s por llamada. Hubo más de 700 llamadas en 12 min, y una sola de `_extreme` tardó 103 s. El libro conjunto tenía 2 983 objetivos: 832 propios, 863 previos, 770 `add` y 518 `wd`.

Con la primera corrección, la tercera publicación reprodujo el mismo problema por otra vía: la búsqueda de los grupos retirados sin certificado se hacía sobre el libro de la publicación previa, que con tres publicaciones es a su vez conjunto (unas 10 000 celdas). El escenario de tres publicaciones agotó los 15 min y la prueba unitaria tardó 864 s sin publicar.

### 2.2 Corrección (ADR-0026 D11-09)

- Sobre el libro conjunto **no hay búsqueda genérica**. Solo certifican candidatos verificados de forma exacta (`_Checker`). Una celda sin certificado se amplía con más supresión, que es la dirección segura.
- Los candidatos proceden de libros pequeños:
  - el reetiquetado de cada par con retiros;
  - la elevación de los certificados y de los candidatos verificados (`Suppression.certified`) de la última publicación previa;
  - la elevación de certificados hallados en el sub-libro propio de la publicación actual;
  - para un grupo retirado sin certificado: búsqueda en el libro aislado de la publicación de origen (unas 2 000 celdas). Desde la tercera publicación, el punto se eleva en cadena a través de los libros intermedios (`_OwnProposer.lift_from`), y en el libro conjunto previo solo certifican los candidatos de su propio proponente (`Certifier`).
- Las cotas exactas del programa lineal del sub-libro (`Interval.bounded`, `Interval.ceiling`) marcan como estrechas, sin buscar, las celdas que ninguna búsqueda podría certificar.
- `_nearest` pasa por encima de una capa que solo contiene celdas protegidas (N_val) cuando hay otra más lejana. Solo cambia auditorías que, de otro modo, fallarían cerradas.

Sin retiros nada cambia: no hay candidatos ni proponente, y la llamada de MNE-10 se conserva.

### 2.3 Tiempos (CASA, Python 3.13 en el anfitrión, un proceso de un hilo)

| Caso | Antes | Después | Resultado |
|---|---|---|---|
| 120 → 116 + 20, segunda publicación | > 38 min de CPU sin terminar (024-E.10) | 82–85 s | publica: 1 188 supresiones; trabajo 16 202 |
| 120 → 116 + 20 → 143, tercera publicación | no medida (la segunda no terminaba) | 347 s | publica: 1 186 supresiones; 25 713 celdas y 33 039 relaciones; trabajo 16 968 |
| `check_disclosure`, «solo retiros» (300 → 296) | no terminaba | motor 173 s (auditoría conjunta 90 s) | publica: 1 087 supresiones; trabajo 7 703 |
| `check_disclosure`, «tres publicaciones con retiros» (300 → 376 → 426) | > 900 s sin terminar | motor 433 s en la cadena (tercera 333 s) | publica: 1 056 supresiones; trabajo 6 765 |
| Referencia MNE-10, `check_analysis.py` | — | sin cambios | huellas idénticas a MNE-10 (§4) |

El coste restante de la tercera publicación está en las rondas de `witnesses` (formas escalonadas exactas, unos 22 s por ronda en un libro de 25 000 celdas), no en INT-1.

### 2.4 Tercera publicación sin certificado (024-E.10.3, CASA)

**Síntoma.** En `SuccessiveWithdrawalTest` (150 → 176 → 203 respuestas, con retiros entre cada par), la tercera auditoría dejaba en cada ronda los mismos cuatro grupos retirados entre p1 y p3 sin certificado: `wd0#V03=act_g06|n`, `wd0#V03=act_g06|V05|N_apl`, `wd0#all|V03|act_g06` y `wd0#V09=p5|V05|unk`. Por ejemplo, `wd0#V03=act_g06|n` vale 2 con intervalo certificado [2, 10]. `_nearest` añadía entonces una supresión más por ronda (unos 45 s cada una, por `witnesses` sobre 25 713 celdas). Tras unos 1 100 s la supresión alcanzaba N_val y el análisis fallaba cerrado («N_val no puede declararse»): no se publicaba nada, que es el comportamiento seguro, pero la publicación no era posible.

**Diagnóstico** (instrumentación temporal, fuera del repositorio):
- El extremo superior sí se alcanzaba (reetiquetado). Ningún candidato verificado bajaba el grupo, aunque `stay0`, `wd0`, `add0` y el recuento actual estaban ocultos y `add0` = 3.
- El intercambio simple siempre chocaba con alguna clave de la respuesta retirada con `add0` = 0. Su variante «absorbe el recuento actual» movía ese recuento sin ajustar `stay1`/`add1` del otro par (p2 → p3), así que el verificador la rechazaba siempre.
- Un intercambio simple solo baja el grupo en 1. Con dos respuestas retiradas en la base hace falta bajarlo en 2.
- Probado y descartado por coste: INT-1 sobre el libro conjunto restringido a las celdas actuales y de los pares no terminó en más de 15 min.
- Las identidades de p3 fijan a cero celdas que ninguna fila de p3 ni del universo sintético contiene (por ejemplo, `T13:V16=SYN-P01-C02&other|V05|AB`). Una respuesta retirada que sí cae en ellas no puede volver a p3 bajo las relaciones registradas. Es conservador, y correcto.

**Corrección** (solo candidatos nuevos. Cada uno pasa por `_Checker`, sin cambio alguno en la verificación, en el presupuesto ni en el fallo cerrado):
1. Variante «recuento actual» del intercambio: el grupo `add` (o `diff`) de cada uno de los demás pares sigue el cambio.
2. Intercambio combinado: todas las respuestas retiradas de la base, a la vez.
3. Intercambio de historia (`_Lifter.swaps`): una respuesta retirada y otra presente intercambian su presencia en todas las publicaciones. La pertenencia se evalúa con las definiciones de cada publicación (`Ledger.definitions`, presentes en las 2 120 celdas de recuento), porque T-13 depende de los datos.
4. Recodificación dentro del grupo retirado (`_Lifter._recodes`): `w` se cuenta en `wd` como `v` (la misma respuesta con una variable cambiada), y `stay` y `add` lo absorben. No mueve ningún recuento publicado y conserva las celdas raras de `w`. Se eligen valores que respetan el margen restante de `stay` y `add`. Es la que certifica los cuatro grupos.

Sin retiros nada cambia (`_candidates` devuelve vacío). Las huellas de `check_analysis.py` siguen idénticas a MNE-10.

**Resultado:** la tercera publicación publica con 1 238 supresiones (189 por INT-1) y trabajo 17 480 de 60 000. El encadenamiento completo dura 604 s en CASA (Python 3.12 en el anfitrión). La segunda publicación pasa a 1 117 supresiones (antes 1 130).

## 3. Defectos corregidos en 024-E.10.2

| Defecto | Corrección |
|---|---|
| Búsqueda INT-1 genérica sobre el libro conjunto (minutos por llamada) | D11-09: solo candidatos verificados en el libro conjunto |
| Con tres publicaciones, búsqueda sobre el libro conjunto previo | `Certifier` con los candidatos del proponente previo; búsqueda en el libro aislado de origen con elevación en cadena |
| Grupos `wd` entre la primera y la tercera publicación sin candidatos, con supresión creciente sin fin | Candidatos verificados de la publicación previa conservados (`Suppression.certified`) y elevación en cadena |
| Fallo cerrado por N_val cuando la capa más cercana solo tenía celdas protegidas | `_nearest` continúa hasta la siguiente capa con una celda no protegida |
| `test_route_matrix.py` no declaraba `POST /v1/research/s0/withdrawals` | Ruta añadida al inventario (`anonymous+origin`) |
| `research-service.test.mjs` no esperaba el campo `code` | Expectativas actualizadas; prueba nueva de `withdraw` (solo el código en el cuerpo, sin credenciales, resultados uniformes) |
| `check_disclosure.py`: la mutación «certificados INT-1 falsos» no aceptaba los argumentos nuevos de `intervals` | `fake_intervals` acepta `hints`, `skip` y `search` |

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Ruff, formato y mypy estricto (`apps/api/src`, `apps/api/tests`, scripts tocados) | Sin hallazgos |
| `check_analysis.py` | 44 grupos conformes; huellas idénticas a MNE-10: JSON `c9217cafd46d357c7076906ea192317a51abdd9ce493d37c1f2f5ef01f58f612`, Markdown `f07d1ccec0de4ab99069df275cc251d6ced6283556bb19a21ceaf3f31cb9a1b2` (instantánea `b4825fda…7100e9`) |
| `check_disclosure.py`, «solo retiros» (verificador independiente) | Sin fugas; 1 366 certificados INT-1 verificados; 15 882 relaciones del atacante |
| `check_disclosure.py`, 120 → 116 + 20 (verificador independiente) | Sin fugas; 2 394 certificados verificados |
| pytest sin `test_research_analysis.py` (`themis-api:test`, sin red) | 145 aprobadas, 40 omitidas (requieren la base del dominio A) |
| Web: ESLint, `tsc`, `node --test` (prototipo, servicio, cobertura) | Sin errores; 41/41 |
| Web: `next build` | Correcto al construir `themis-web:test` sobre este árbol, sin red |

### 4.1 Verificación en CASA tras 024-E.10.3 (código de §2.4)

| Comprobación | Resultado |
|---|---|
| `SuccessiveWithdrawalTest` (Python 3.12, anfitrión) | **4/4 aprobadas** en 1 006 s: preparación 605 s, reproducción byte a byte 233 s, certificados y no determinación 169 s |
| Resto de `test_research_analysis.py` | **39/39 aprobadas** (32 subpruebas) en 158 s |
| Ruff, formato y mypy estricto (`src`, `tests`; `themis-api:test`, sin red) | Sin hallazgos (114 archivos) |
| pytest sin `test_research_analysis.py` (`themis-api:test`, sin red, árbol de solo lectura) | 145 aprobadas, 40 omitidas (requieren la base del dominio A), sin cambios |
| `check_analysis.py` | 44 grupos conformes; huellas idénticas a MNE-10 (JSON `c9217caf…f612`, Markdown `f07d1cce…b1b2`) |
| `check_disclosure.py` completo | En 024-E.10.3 se detuvo por orden del autor; completado en 024-E.10.4 (§4.2) |

### 4.2 Comprobaciones pendientes completadas (024-E.10.4, CASA, commit `6bf4a6f`, sin cambios de código)

| Comprobación | Resultado |
|---|---|
| `check_disclosure.py` (verificador independiente) | **Sin fugas** en los 8 escenarios: referencia (370 certificados INT-1), CNT-10 = 3 (370), categoría vacía (375), dos canales (372), previa de 300 (423), sucesivas 300 y 433 (1 621), solo retiros 300 y 296 (1 366; 15 882 relaciones), **tres publicaciones con retiros (5 385 certificados; 37 458 relaciones)**. El universo de 300 registros falla cerrado (no publica). Las 4 mutaciones se detectaron: ceros de los datos como estructurales, sin identidades completas, certificados INT-1 falsos y retirados sin proteger. La ejecución completa agotó el límite de 60 min durante la última mutación, que se repitió aislada con las mismas funciones del script (275 s, detectada) |
| `check_withdrawal.ps1 -Heavy -Regression` (PostgreSQL 17.12, proyectos `themis-research-m11-*-9f02d2bb`) | **0 fallos**: batería de retiro con la auditoría pesada (398 s); servicio real `research-withdraw` (aplica 1, la segunda ejecución 0, rechaza otro entorno); `verify-service`; `integration`, `extended`, `batches`, `check_gate.ps1`; `check_archive.ps1` (E01 a E10 y F01 a F14: el retirado no reaparece tras la restauración); `check_snapshots.py` (571 s). Todo lo creado se eliminó |
| `check_history.ps1 -E1Commit 5580b50 -E1Revision r0003_snapshots -Prefix themis-research-m11h` | **PRH-0 a PRH-7 conformes**, 0 fallos (r0003 → r0004, con reversión a B0). Recursos conservados detenidos bajo `themis-research-m11h-*` como evidencia; la evidencia anterior no se tocó |
| `check_form.ps1` `Up`, `Finish` y `Down` | **0 fallos**: el canal A emite el código `SYN-RET`, el reintento no lo emite, hay respuestas uniformes de retiro (código emitido, repetido, desconocido, grupo de control erróneo) y se recupera tras la caída de la base; campaña pausada, AC-17, prueba 9 y AC-18. Proyectos retirados |

## 5. Para la verificación independiente final

1. Revisar los candidatos de §2.4 (`swaps`, `_recodes`, intercambio combinado). La garantía no depende de ellos (cada uno se comprueba de forma exacta), pero sí la posibilidad de publicar.
2. Coste medido: `SuccessiveWithdrawalTest` tarda unos 17 min; `check_disclosure.py` completo, más de 60 min en un solo proceso. Ambos son deterministas y están acotados por `MAX_AUDIT_WORK`.
3. Cierre técnico y aceptación de ADR-0026 por el responsable; no integrar en `main` antes.

## 6. Alcance reducido a dos publicaciones (024-E.10.5 y 024-E.10.6, CASA)

### 6.1 Hallazgo B-1 (verificación independiente 024-E.10.5)

Con tres publicaciones a < b < c, los grupos se definen por diferencia de multiconjuntos. Por cada tipo de respuesta se cumple (p_a − p_c)⁺ ≤ (p_a − p_b)⁺ + (p_b − p_c)⁺, así que el atacante conoce la desigualdad lineal **D = wd(a,b) + wd(b,c) − wd(a,c) ≥ 0** para cada recuento. Equivale a `add(a,c) ≤ add(a,b) + add(b,c)`. Ni el motor ni `check_disclosure.py` la exigen. Resultados con el código de `6bf4a6f`:

| Cadena | Datos con D < 0 | Recuentos con definiciones distintas | Certificados que incumplen D ≥ 0 | Celdas sin certificado admisible de anchura k |
|---|---|---|---|---|
| `SuccessiveWithdrawalTest` (150/176/203) | 0 | 0 | 1 600 | **41** (entre ellas, los grupos de §2.4) |
| `check_disclosure`, tres publicaciones (300/376/426) | 0 | 0 | 1 152 | 0 |

B = wd(a,c) − wd(a,b) ≥ 0 y E = stay(b,c) − stay(a,c) ≥ 0 no son desigualdades válidas en general: una respuesta idéntica puede volver a entrar, y los datos del verificador las incumplen en 123 y 2 recuentos. No se demostró una reconstrucción por debajo de k, pero INT-1 no queda acreditado con tres o más publicaciones.

### 6.2 Corrección (ADR-0026 D11-10)

| Pieza | Cambio |
|---|---|
| `analysis/report.py` | `MAX_PUBLICATIONS = 2`: `analyse_traced` rechaza dos o más publicaciones previas (`TOO_MANY_PUBLICATIONS`) antes de validar, reproducir o escribir |
| `scripts/research/analyse_snapshot.py` | `analyse` y `publish` se detienen si la campaña ya tiene dos publicaciones registradas (código 1, sin salida) |
| `r0004_withdrawal/02_publications.sql` | `record_publication` rechaza la tercera bajo el bloqueo de la campaña; `CHECK (position BETWEEN 1 AND 2)` con `UNIQUE (campaign, position)`. Se modifica r0004, que no está integrada y solo se aplicó en perfiles desechables |
| `test_research_analysis.py` | `SuccessiveWithdrawalTest` pasa a dos publicaciones y añade la tercera rechazada sin reproducir nada |
| `check_disclosure.py` | Escenario «tres publicaciones con retiros»: el verificador audita las dos primeras y exige el rechazo de la tercera, sin alterar las previas |
| `check_withdrawal.py` | `test_07b`, detallado debajo |

`check_withdrawal.py` `test_07b` comprueba que la tercera se rechaza:
- por la función, sola o con intentos concurrentes;
- por el `CHECK`, aunque se omita la función;
- por los comandos.

Además, que de dos segundas publicaciones concurrentes solo se registra una, y que el registro y la auditoría quedan intactos. Los rechazos directos de `test_07` se prueban ahora en sesiones de lectura y escritura, porque el analista es de solo lectura por defecto y antes podían fallar por esa causa.

Con una o dos publicaciones no cambian los documentos, `ANALYSIS_VERSION` ni las huellas. El código para tres o más publicaciones se conserva, inalcanzable.

**Pendiente antes de habilitar tres o más publicaciones** (autorización expresa y nueva verificación):
1. la celda D por terna y recuento, en el motor y en el verificador;
2. una mutación que la suprima;
3. volver a ejecutar las cadenas de tres publicaciones.

LIM-M10-1 sigue abierta para ellas.

### 6.3 Verificación focalizada (CASA, sobre el árbol de 024-E.10.6)

| Comprobación | Resultado |
|---|---|
| Ruff, formato y mypy estricto (`apps/api/src`, `apps/api/tests`) | Sin hallazgos (114 archivos) |
| Ruff en los scripts tocados (configuración de `apps/api`) | Sin hallazgos nuevos. El I001 de importaciones depende del directorio de trabajo y ya estaba en la base. El formato de los scripts no es uniforme en la base y no se ha rehecho |
| pytest sin `test_research_analysis.py` (`themis-api:test`, sin red, árbol de solo lectura) | 145 aprobadas, 40 omitidas. Una ejecución previa falló en `test_single_typing_errors_are_detected`, prueba probabilística ajena al cambio (§6.5, n.º 4) |
| `test_research_analysis.py` (Python 3.12, anfitrión) | 39/39 sin `SuccessiveWithdrawalTest`. `SuccessiveWithdrawalTest`: 5/5 en 402 s, con la tercera rechazada |
| `check_withdrawal.ps1 -Prefix themis-research-m11c` (PostgreSQL 17.12, sin `-Heavy` ni `-Regression`) | **0 fallos**: 12 pruebas (11 OK, la pesada `test_08` omitida), incluidas `test_07` y `test_07b`; servicio real `research-withdraw` y `verify-service`. Todo lo creado se eliminó |
| `check_disclosure.py`, escenario de tres publicaciones (función `third_refused`, ejecución aislada) | Las dos primeras (300 y 376 respuestas, con retiros), sin fugas: 2 261 certificados INT-1 verificados y 15 882 relaciones. La tercera se rechaza sin salida, con y sin trazas previas, y las previas quedan intactas (326 s) |
| `check_analysis.py` | 44 grupos conformes; huellas idénticas a MNE-10 (JSON `c9217caf…f612`, Markdown `f07d1cce…b1b2`) |

Sin repetir, porque el cambio no los afecta:
- `check_disclosure.py` completo y sus mutaciones;
- `-Regression`;
- `check_history.ps1`;
- `check_form.ps1`.

Motivo: el cambio solo añade un rechazo previo en el motor y en el registro. La migración r0004 se aplicó desde cero en los dos proyectos de la batería. La tabla de publicaciones está vacía al pasar de r0003 a r0004 (PRH), y `check_form.ps1` no publica. La evidencia de `themis-research-m11h-*` corresponde al texto anterior de r0004.

### 6.4 Para el último cotejo independiente focalizado

1. Que no haya ninguna vía hacia una tercera publicación: motor, comandos, función y `CHECK`.
2. Que las salidas con una y dos publicaciones no cambien.
3. Que B-1 y D ≥ 0 consten como pendientes, sin declarar acreditadas las tres o más publicaciones.

### 6.5 Observaciones no bloqueantes y limitaciones conservadas (024-E.10.5)

No bloqueantes:
1. El verificador aplica las identidades de la última publicación a todas. Es correcto porque las definiciones no dependen de los datos (0 diferencias medidas), pero conviene comprobarlo en el propio script.
2. La mutación «retirados sin proteger» se detecta porque falta el certificado, no por reconstrucción.
3. `check_disclosure.py` completo supera los 60 min en un solo proceso: conviene poder ejecutar escenarios y mutaciones por separado.
4. `test_single_typing_errors_are_detected` exige detectar los 540 errores de un carácter. Con un grupo de control de 16 bits falla en torno al 0,8 % de las ejecuciones (25 de 3 000 medidas). No afecta a la garantía, pero la prueba es inestable.
5. `withdrawal.apply` con una secuencia ya usada y una respuesta ausente devuelve `already_applied` aunque la huella sea otra.

Limitaciones previas a R1 (ADR-0026), además de RR-M11-1 a RR-M11-4:
- RR-M11-5: INT-1 es lineal; no se modelan respuestas completas.
- RR-M11-6: B-1.
- RR-M11-7: la base confía en el comando `publish`.
- RR-M11-8: TRUNCATE.
