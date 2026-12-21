# MNEMOSYNE MNE-11: registro de implementación (R0/S0)

- **Estado:** implementado en la rama `work/mne-11-r0`, **sin integrar en `main` y sin cierre técnico** (024-E.9 a 024-E.10.2). [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) *Propuesto*, con D11-01 a D11-09. Pendiente de verificación independiente y de aceptación por el responsable.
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
