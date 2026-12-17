# THEMIS — Paquete de revisión 024-C.8: contadores y admisión del dominio B

- **Estado:** **paquete para verificación independiente.** Ningún documento del paquete está aceptado.
- **Origen:** PROMPT 024-C.7 (complemento) y PROMPT 024-C.8 (ADR-0022 y paquete), TRABAJO, 17-12-2026, por autorización expresa del Ing. Jorge Andrés Urgilés.
- **Ámbito:** exclusivamente R0/S0. No autoriza la implementación de HER-04, migraciones, dependencias, servicios ni datos. Puertas B y B-R cerradas.
- **Base Git:** `99afb271d372767309b546e282e1e0e787a3ed49` (HEAD = `origin/main`). Los documentos del paquete no están versionados ni confirmados.

## 1. Composición

| Elemento | Documento |
|---|---|
| Complemento de contadores S0 v0.3 (revisión 2) | [`MNEMOSYNE-S0-v0.3-COUNTERS-ADDENDUM.md`](MNEMOSYNE-S0-v0.3-COUNTERS-ADDENDUM.md) |
| ADR-0022, propuesto | [`adr/0022-armonizacion-contadores-admision.md`](adr/0022-armonizacion-contadores-admision.md) |
| Matriz PCA-01 a PCA-08 | §2 de este documento |
| Casos sintéticos documentales | Complemento §11 (definición) y ADR-0022, «Trazabilidad de los casos sintéticos» (criterios y pruebas) |
| Huellas SHA-256 | §3 y [`HERMES-ADR-0022-REVIEW-SHA256.txt`](HERMES-ADR-0022-REVIEW-SHA256.txt) |
| Condiciones pendientes para implementar HER-04 | §4 |

## 2. Matriz PCA-01 a PCA-08

| PCA | Punto de ADR-0021 | Tipo | Decisión de origen | Complemento | ADR-0022 | Criterios y pruebas | Casos SYN-C3 |
|---|---|---|---|---|---|---|---|
| PCA-01 | §7.4, fila 7 y nota «Rechazos sin contador» (consentimiento) | Sustituye | DC3-02 | §4.1, §7 | §2, §3 | AC22-01, AC22-03; 18′ | 02, 03, 04, 10, 12, 14 |
| PCA-02 | §7.4, fila 1 `closed_early` y nota (terminación) | Sustituye | DC3-03 | §4.2, §7 | §2, §3 | AC22-01; 19′, N22-01 | 13, 14, 15, 16 |
| PCA-03 | §7.4, nota de `reject_invalid`; §7.3 (firma) | Sustituye / complementa | DC3-07 (ASIM-B, propuesta) | §8 | §5.2, §8 (I-02) | AC22-04; N22-01, N22-04 | 11, 12, 16 y todas las de «ambas vías» |
| PCA-04 | §7.2 (casilla `NULL`); §7.5 (`record_event`) | Confirma / complementa | DC3-01; DC3-07 (AV-06, AV-07, propuestas) | §3 | §4 | AC22-02, AC22-03, AC22-08; 18′, N22-02, N22-03 | 04, 05, 07, 08, 15, 17, 22, 23 |
| PCA-05 | AC-23 (lista de códigos); prueba 25 | Sustituye | DC3-02 a DC3-04 | §5 | §6 | AC22-05; 25′ | 23 |
| PCA-06 | Prueba 18, segunda frase | Sustituye | DC3-02 | §4.1 | Pruebas 18′ | 18′ | 02, 03, 04 |
| PCA-07 | Anexo C.3, V-03 | Complementa | Derivada de DC3-07 | §8 | §7 | — (riesgo declarado) | — |
| PCA-08 | Anexo C.3, V-05; AC-23; pruebas 18 y 19 | Complementa | Derivada de V-05 | §11 | Trazabilidad; 18′, 19′, N22-01, N22-02 | AC22-01 a AC22-09 | 01 a 26 |

**No se modifican:** el resto de ADR-0021, el anexo B, DH4-01 a DH4-08, A-1, A-2, V-01, V-04, V-06, V-07, PROP-CNT-03 ni ningún documento cerrado de MNE-05 a MNE-08.

## 3. Huellas SHA-256

**Documentos del paquete** (el manifiesto incluye además la huella de este documento):

| Documento | SHA-256 |
|---|---|
| Complemento S0 v0.3, revisión 1 (024-C.7) | `8ea948399358236a403385a35b37e68a64234a7efc668d527d97fea0859205a4` (histórica) |
| Complemento S0 v0.3, revisión 2 (024-C.8) | `b2493cc95fd6f3a12c1c35cc1944d8589e2398448893483c7671778124f66b6b` |
| ADR-0022, propuesto | `7ab27aff9d0ff6e256f23aa055ea12def7174b777dd15cdf6b625de5f384de59` |

**Documentos protegidos, comprobados sin cambios en 024-C.8:**

| Documento | SHA-256 o resultado |
|---|---|
| ADR-0021 (versión aceptada, coincide con el acta) | `a87e9652ffe70273dafd11c4a1a6a20c4557b242e913ccd5facea786363f0ad2` |
| Manifiesto MNE-07 | `87b3167b7b900f251f5f797fa1beb04c781059c514ed3ae1d1a212a377e8aebe`, 7/7 |
| Manifiesto MNE-08 | `adaa3e9c351b4cc4364d9e9e26a07dd9528c1f1612bd92577550ec85e98348d5`, 20/20 |
| Complemento S0 v0.2 | `3f9df45d130377bcb8bafd377df1959d2d8c8da30177606aa4f4898a8161a7fb` |
| Diccionario MNE-06 v0.1 | `b479b496bc904d37486fd3fc085ae6c90bc7c643c21e369f41c5b45d3c7bc48c` |
| Protocolo MNE-05 v0.1 | `f645a96d0c6d544215791ba41471044e329d7a639940096186d7d0dfcee8e948` |

**Fuentes locales** (fuera de Git): los 20 insumos del [handover](handover/2026-12-16-TRABAJO-CASA.md) coinciden en tamaño y SHA-256 en `C:\Users\Diseño\Downloads\docs` (ubicación original) y en `E:\Mi unidad\docs`, respaldo confirmado por el responsable en 024-C.8. No son necesarias para este paquete.

## 4. Condiciones pendientes para implementar HER-04

| # | Condición | Estado |
|---|---|---|
| 1 | Verificación independiente conjunta del complemento S0 v0.3 y del ADR-0022 | Pendiente |
| 2 | Aceptación expresa del complemento, con AV-06, AV-07 y ASIM-B; con ella queda resuelto PROP-CNT-02 | Pendiente |
| 3 | Aceptación expresa del ADR-0022 (PCA-01 a PCA-08); con ella queda resuelto PROP-CNT-01 en el diseño | Pendiente. Recomendada antes de la autorización de HER-04 y obligatoria antes de su cierre técnico |
| 4 | Autorización de HER-04 que incluya o excluya A-1 (sin A-1 no se satisfacen AC-05, AC-06, AC-20 ni AC-22) y A-2 | Pendiente |
| 5 | V-01 declarado provisional hasta PP-03; V-03 ampliado (ADR-0022 §7); V-05 incorporado (18′, 19′, N22-01, N22-02); V-06 declarado como adaptación; V-07 en la actualización documental | Pendiente, en la autorización |
| 6 | Condiciones 4 a 11 de ADR-0021: perfiles desechables, sin dependencias, pruebas propias, actualización documental, documentos cerrados intactos | Vigentes |
| 7 | Registro de ADR-0022 en `docs/adr/README.md` | Solo al aceptarse; no se ha editado |
| — | Fuera de HER-04: PROP-CNT-03 (HER-05), V-04 (HER-06), CNT-18 y el preregistro (antes de R1), PP-03, PP-10, PP-14, CP-12, CP-17, D-19, D-24 a D-26, D-29 y DH4-08 | Abiertas |

## 5. Preguntas para la verificación independiente

1. ¿Contradice alguna regla del complemento a MNE-05, que prevalece, o a MNE-06 sin declararlo?
2. ¿Enumera §2 del ADR-0022 todos los puntos de ADR-0021 afectados, y solo esos?
3. ¿Garantiza ASIM-B la invariancia I-02 sin almacenar K02 ni revelar más que `admit()`?
4. ¿Se conservan intactos `C_g`, los denominadores y el invariante §7.7?
5. ¿Están marcadas como propuestas todas las decisiones metodológicas no tomadas por el responsable?
6. ¿Están trazados los 26 casos y son coherentes sus resultados esperados con la matriz de §3?
7. ¿Coinciden las huellas del manifiesto?
