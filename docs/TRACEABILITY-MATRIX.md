# THEMIS: Matriz de trazabilidad

**Revisión:** 0.1 | **Fecha:** 13 de diciembre de 2026 | **Fase:** ATHENA | **Estado:** borrador para revisión  
**Base:** [ERS v0.8](THEMIS-ERS-v0.8.md); [acta vigente](ATHENA-ERS-v0.8-APPROVAL.md); [TEST-PLAN](TEST-PLAN.md); [BACKLOG](BACKLOG.md); ADR. Las filas indican pruebas planificadas, no resultados.

| Condición de PROMPT 019 | Requisitos y actividad | Criterio y estado |
|---|---|---|
| OBS-01 · Cabezas incompatibles del mismo identificador | RF-08/10/14, RB-07, RNF-15; incremento sobre DIK-06, DIK-08/09 | [OBS-01/CA-01](ATHENA-ERS-v0.7-APPROVAL.md#2-observaciones-obligatorias-para-el-contrato-ejecutable), extensión de `SYN-AFF-11`; selección interna cubierta en `test_evidence.py`, evaluación formal pendiente. PA-04/06 no cerradas. |
| OBS-02 · Entrega y baja | RF-11/12, RNF-01/13/14; DIK-02/09/10/12/13 | [OBS-02/CA-01](ATHENA-ERS-v0.7-APPROVAL.md#2-observaciones-obligatorias-para-el-contrato-ejecutable), extensión de `SYN-AFF-19`; condición previa a habilitación, vinculada a PA-02/13/15. |

Regla de mantenimiento (AGENTS.md §8): todo cambio que afecte a un requisito actualiza esta matriz en el mismo commit.

## 1. Requisitos funcionales

| Req. | Pri. | Componente / módulo | ADR | Especificación | Pruebas (TEST-PLAN) | PA | Backlog |
|---|---|---|---|---|---|---|---|
| RF-01 | M | DIKE `identity` | 0004 | API §3; SECURITY §3 | 3.4, 3.5 autorización, 3.7 E2E | PA-02 | DIK-01 |
| RF-02 | M | HERMES | 0010 | SAD §5.4; API §5; DATA-MODEL §4.2 | 3.4 HERMES | PA-01 | HER-01, HER-02 |
| RF-03 | M | DIKE `directory` | 0011 | API §4 | 3.4 búsqueda, 3.8 RNF-04 | PA-01, PA-08 | DIK-03 |
| RF-04 | M | DIKE `directory` | 0010 | API §4; DATA-GOVERNANCE §4 | 3.4, 3.7 CU-01 | PA-01 | DIK-03 |
| RF-05 | M | DIKE `casework` | 0006, 0010 | API §6.1 | 3.1, 3.5 | PA-02 | DIK-04 |
| RF-06 | M | DIKE `casework` | 0007 | API §6.2; DATA-MODEL §4.3 | 3.1/3.4: verificación declarada y concurrencia | PA-03 | DIK-05 |
| RF-07 | M | DIKE `casework`, regla PAY-001…003 | 0006, 0007 | DATA-MODEL §4.3 | 3.1/3.4: corte, faltantes, atraso histórico, asignaciones | PA-03 | DIK-05 |
| RF-08 | M | DIKE `casework`, regla AFF-001 | 0006 | API §6.2 | 3.1 | PA-04 | DIK-06, DIK-09 |
| RF-09 | M | DIKE `casework`, regla CON-001 | — | API §6.3 | 3.1 | PA-05 | DIK-07, DIK-09 |
| RF-10 | M | DIKE `rules`, `evaluation` | 0005, 0006 | SAD §5.1–5.2; API §7 | 3.1, 3.3 golden, 3.8 RNF-15 | PA-04, PA-06 | DIK-09 |
| RF-11 | M | DIKE `reports` | 0006 | SAD §5.3; API §7 | 3.3 golden, 3.10 | PA-06 | DIK-10 |
| RF-12 | M | DIKE `casework`, purga | 0020 | SECURITY §10 | 3.4: fallos parciales, purga, restauración, revocación | PA-02, PA-13 | DIK-04, DIK-12 |
| RF-13 | M | DIKE `audit`, `core` | 0014 | SECURITY §7 | 3.4 restricciones, 3.10 logs | PA-07 | DIK-01, HEP-04 |
| RF-14 | M | DIKE `rules` | `0010_versioned_rules` | [Registro interno DIK-08](DIKE-VERSIONED-RULES.md); API §8 prevista | `test_rule_registry.py`: vigencia, separación de funciones y manifiesto | PA-06 parcial | DIK-08 |
| RF-15 | P 0.2 | ARTEMIS | — | — | — | PA-12 | — |
| RF-16 | P 0.2 | DIKE `legal_corpus` | — | — | — | PA-12 | — |
| RF-17 | M exp. | APOLLO + adaptador DIKE | 0008, 0019 | RESEARCH-METHODOLOGY §§4–5; API §10 | 3.2 propiedades, 3.3 S01–S15 y cuatro salidas | PA-09 | APO-07 → APO-01…06 |
| RF-18 | P 0.3 | MNEMOSYNE / APOLLO | 0019 | RESEARCH-METHODOLOGY §6 | Comparación preregistrada y pareada | PA-12 | MNE-02 |
| RF-19 | P 0.4 | — | — | — | — | PA-10 | — |
| RF-20 | P 0.4 | — | — | — | — | PA-10 | — |
| RF-21 | P 0.5 | — | — | — | — | PA-10 | — |
| RF-22 | P 1.0 | — | — | — | — | PA-10 | — |
| RF-23 | M | DIKE `patronal`, regla PAT-001 | 0009, 0010 | API §9; DATA-MODEL §4.6 | 3.1, 3.4 CHECK | PA-11 | DIK-11 |
| RF-24 | M | DIKE `evaluation`, `patronal` | — | API §7, §9 | 3.1, 3.7 CU-05 | PA-11 | DIK-09, DIK-11 |
| RF-25 | P 0.3 | MNEMOSYNE | — | ERS §14.1 | — | PA-12 | — |
| RF-26 | P 0.3 | MNEMOSYNE | — | ERS §14.1 | — | PA-12 | — |
| RF-27 | P 0.2 | DIKE `patronal` | — | — | — | PA-12 | — |
| RF-28 | M | `apps/web`, ZEUS | 0009 | SAD §7 | 3.7 landing | PA-11 | ATL-11, ZEU-01 |

## 2. Requisitos no funcionales

| Req. | Componente | ADR | Pruebas | PA | Backlog |
|---|---|---|---|---|---|
| RNF-01 | `core`, DIKE `identity`, repositorios | 0014, 0017 | 3.5 matriz | PA-02 | DIK-02 |
| RNF-02 | `core`, infraestructura | 0002, 0020 | 3.10 secretos/cabeceras; SECURITY §13 cifrado y transporte antes de B | PA-07, PA-13 | ATL-05/06/11/13, HEP-04 |
| RNF-03 | Transversal | 0020 | 3.10 logs; política de derechos y revisión documental | PA-07 | HEP-04 |
| RNF-04 | `directory`, BD | 0011 | 3.8 carga | PA-08 | HER-03, HEP-03 |
| RNF-05 | `evaluation` | 0006 | 3.8 | PA-08 | HEP-03 |
| RNF-06 | `apps/web` | — | 3.8 axe + manual | PA-08 | HEP-02 |
| RNF-07 | CI | — | 3.8 cobertura | PA-08 | ATL-10 |
| RNF-08 | ATLAS | 0003, 0009 | 3.8 instalación limpia; [gobierno de entornos y migraciones](ATLAS-ENVIRONMENTS.md) (A-04/B-01, PROMPT 023-A) | PA-08 | ATL-05, ATL-07, ATL-13 |
| RNF-09 | Infra local | 0020 | 3.4 restauración; ensayo completo antes de B | PA-13 | DIK-12 |
| RNF-10 | `rules`, `evaluation` | 0013 | 3.3 golden | PA-06 | DIK-09 |
| RNF-11 | HERMES | — | 3.8 fallo de fuente | PA-08 | HER-02 |
| RNF-12 | Transversal | 0003, 0009, 0013 | Inventario | PA-14 | ZEU-03 |
| RNF-13 | BD, `core` | 0017 | 3.5 RLS | PA-15 | DIK-13 |
| RNF-14 | DIKE purga | 0020 | 3.4 purga, expiración y recuperación | PA-13 | DIK-12 |
| RNF-15 | `evaluation`, APOLLO | 0006, 0007, 0008 | 3.2, 3.3, 3.8 | PA-06, PA-09 | DIK-09, APO-01 |

## 3. Reglas de negocio

| Regla | Implementación | Pruebas |
|---|---|---|
| RB-01 | Enum `finding_status` | 3.1 todas las reglas |
| RB-02 | PAY-001, PAY-003, `payment_allocations` | 3.1, 3.2 |
| RB-03 | PAY-002, `as_of` | 3.1 |
| RB-04 | AFF-001 (sin plazos legales en 0.1), CON-001 | 3.1, PA-05 |
| RB-05 | Ausencia de inferencias desde el directorio | Revisión + 3.1 |
| RB-06 | `legal_rule_versions` CHECK + activación | 3.5 |
| RB-07 | Servidor fija `declared`; verificación simulada solo de escenarios autorizados | 3.4 rechaza nivel enviado; PA-03/09 |
| RB-08 | Sin funciones de calificación en 0.1 | API §13 |
| RB-09 | Separación D2/D3; textos de limitación | 3.7 CU-05, PA-11 |
| RB-10 | NULL ≠ 0; PAT-001 respecto de `as_of` | 3.1, 3.4 |
| RB-11 | Fuera de 0.1 | — |
| RB-12 | Separación BD / `research/` | Revisión documental |
| RB-13 | Ausencia de puntuación global | 3.6 contrato (ningún campo `score`) |
| RB-14 | Manifiesto verificable e integridad entre fuentes, casos y certificados; sin campos libres de identidad | 3.4/3.5, PA-01/02/11 |
| RB-15 | Adaptador APOLLO sin escritura en `findings` | 3.9 arquitectura, 3.4 |

## 4. Decisiones aprobadas y ADR

| Decisión | ADR | Documentos |
|---|---|---|
| D-01 | — (nomenclatura) | ERS §13, AGENTS.md §5 |
| D-02 | 0001 | ERS §1.2 |
| D-03 | 0003 | SAD §7 |
| D-04 | 0004 | SECURITY §3 |
| D-05 | 0017 | SECURITY §5, DATA-MODEL §6 |
| D-06 | 0009 | SAD §7, ROADMAP |
| D-07 | 0010 | DATA-GOVERNANCE §4 |
| D-08 | 0019 (antecedente 0015) | RESEARCH-METHODOLOGY §4 |
| D-09 | — | README, AGENTS.md §1; visibilidad pública según [ATLAS-PUBLIC-REPOSITORY-DECISION](ATLAS-PUBLIC-REPOSITORY-DECISION.md) |
| D-10 | — (herramienta de pruebas) | TEST-PLAN §2 |
| D-11 | 0010 | DATA-MODEL §4.2 |
| D-12 | 0020 (antecedente 0016) | SECURITY §10, DATA-GOVERNANCE §6 |
| D-13 | - | ERS v0.5 |
| D-18 | 0021 (aceptado solo para R0/S0, 024-C.5; sustituye parcialmente 0001 en el número de bases) | SAD §4.1, §7, §11; [acta de aceptación](HERMES-ADR-0021-ACCEPTANCE.md) |
| PROP-CNT-01, PROP-CNT-02, V-02 | 0022 y complemento S0 v0.3 (aceptados solo para R0/S0) | [Acta 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md); PCA-01 a PCA-08, AC22-01 a AC22-09 y SYN-C3-01 a SYN-C3-26, verificación planificada |
| HER-04 parcial · RF-29/RB-18, RF-35/RNF-18 y RF-36/RB-21 | ADR-0021 §2, §3, §5 y §8 | Puerto y huellas del instrumento (`scripts/check-research-port.py`); separación de imports (`test_research_architecture.py`); preverificación de volcado/diario (`test_research_restore_inputs.py`). Evidencia parcial: no acredita AC-03, AC-05, AC-08, AC-11, AC-21, AC-26 ni las PA relacionadas. |
| HER-04 · integración CASA (024-C.12) · RF-29/RF-30, RF-31, RF-35/RNF-18, RF-36/RB-21, RNF-16/RNF-22 | ADR-0021 §4–§10 y ADR-0022 §3–§8 | `scripts/research/check_postgres.py` (5) y `check_postgres_extended.py` (53: SYN-C3-01 a 24, N22-01 a 04, matriz de privilegios, esquema); compuerta con 12 alteraciones; respaldo, restauración, 11 negativas y 4 fallos inyectados; `scan_logs.py`. Estado por criterio en el [registro de integración](HERMES-HER-04-CASA-INTEGRATION.md#estado-de-los-criterios-adr-0021-con-las-sustituciones-de-adr-0022). No acredita PA-16, CP-12 ni B-07. |
| HER-04 · complemento CASA (024-C.13) · RF-35/RNF-18, PA-19, RF-36/RB-21 | ADR-0021 AC-01, AC-02, AC-10, AC-11, AC-15, AC-19 y pruebas 1, 2, 17 y 21 | `storage/version_gate.py` (`verify_extensions`) y `test_research_version_gate.py`; `check_gate.ps1` (T01 a T15); `check_domain_separation.ps1`; `check_postgres_extended.py` (55); `check_postgres_resumption.py`. Precisión AC-10 pendiente de aceptación ([documento](HERMES-AC-10-PLPGSQL-PRECISION.md)). |
| HER-04 · bloqueantes del dictamen 024-C.14 (024-C.15) · RF-36/RB-21, RNF-18, RF-29/RF-31 | ADR-0021 §8.2, §8.4, §9, AC-11, AC-19, AC-26 [A-2]; ADR-0022 §3 | **A-2:** `compose.archive.yaml` (volúmenes externos), `lifecycle/pg_archive.py` (`VolumeEvidence`, respaldo, intención sintética), `lifecycle/restore.py` (`restore_from_evidence`), `scripts/research/archive.py` y `check_archive.ps1` (E01 a E10 y F01 a F14). **AC-19:** `storage/versions.py` (`AnchoredVersions`), `storage/submissions.py` (`submit(versions=…)`), `domain/instrument.py` (`instrument_from_payload`), `domain/rules.py` (`validate_record(items=…)`), `lifecycle/inventory_manifest.py` (anclajes de prueba independientes), `scripts/research/fixtures/` y `check_postgres_resumption.py` (fases anterior y posterior al reinicio); pruebas unitarias `test_research_versions.py`, `test_research_submissions.py` y `test_research_pg_archive.py`. No acredita PA-16 ni PA-22. |
| HER-04 · remediación R-AC19-01 del dictamen 024-C.16 (024-C.16.1) · RF-29/RF-31 | ADR-0021 AC-19; ADR-0022 §3 | `domain/rules.py`: V13 se valida con los códigos de la versión, y `require_supported_items` rechaza las estructuras no representables (RL-03), sin recurrir a S0 v0.2. `storage/versions.py` y `lifecycle/inventory_manifest.py` aplican ese rechazo en el resolvedor y en la compuerta de arranque. Pruebas: `test_research_version_rules.py` y la fase `VersionRules` de `check_postgres_resumption.py`. No acredita PA-16. |
| HER-04 · cierre técnico R0/S0 (024-C.16.2 y 024-C.17) · RF-29/RF-30, RF-31, RF-35/RNF-18, RF-36/RB-21, RNF-16/RNF-22 | ADR-0021 AC-01 a AC-27 con las sustituciones de ADR-0022; precisión AC-10 (P-AC10-01 a 03) | [Acta de cierre](HERMES-HER-04-CLOSURE.md): estado por criterio en §5 y evidencia de la verificación independiente final en §4. Trasladados a HER-06 como condiciones de aceptación: AC-17, AC-18 (aplicación), prueba 9 y separación OpenAPI. Condicionados a HER-05, MNE-09 y MNE-11. No acredita PA-16, PA-22, CP-12 ni B-07. |
| HER-05 · cierre técnico R0/S0 (024-D.10 y 024-D.11) · RF-33, RF-34 (parcial), RF-31, RF-35/RNF-18, RNF-16/RNF-22; PA-18 (mecanismo) | S0 v0.4 (DC4-01 a DC4-12, matriz L0–L10, DV-01 a DV-13); ADR-0023 (AC23-01 a AC23-19, N23-01 a N23-09), ambos aceptados solo para R0/S0 en 024-D.7 ([acta](HERMES-HER-05-DESIGN-ACCEPTANCE.md)); paquete H5-01 a H5-19 | `intake/` (L0 a N3, secuencia y simulación), `storage/batches.py`, `r0002_batch_intake`, `init-research.sh` (rol importador), `scripts/research/import_batch.py`, `check_batches.py`, `build_reference_batch.py`, `check_history.ps1`, `inventory_evidence.ps1`; O-1 en `pg_archive.py`, `archive.py` y `check_*.ps1`. Pruebas unitarias: `test_research_intake.py`, `test_research_batches.py`, arquitectura, `test_research_pg_archive.py`, `test_research_restore_inputs.py` y `test_research_version_rules.py`. Verificación en PostgreSQL 17.12 ejecutada en CASA en 024-D.9 ([registro CASA](HERMES-HER-05-CASA-INTEGRATION.md)) y reproducida por la verificación independiente 024-D.10. [Registro](HERMES-HER-05-IMPLEMENTATION.md). [Acta de cierre](HERMES-HER-05-CLOSURE.md): H5-01 a H5-19, AC23-01 a AC23-19 y N23-01 a N23-09 satisfechos para R0/S0; precisión OC-04 (`transaction_timeout` por la configuración del rol); M-1 a M-5 no bloqueantes. Mecanismos de RF-33, RF-34 (parcial) y PA-18 verificados solo para R0/S0 con datos sintéticos; no acredita PA-16, PA-18 ni RF-33 a efectos de R1. |
| HER-06 · **cerrado técnicamente R0/S0** (024-E.3, [acta](HERMES-HER-06-CLOSURE.md); D6-01 a D6-08 aceptadas; riesgos residuales R-H6-1 a R-H6-4; PROMPT HER-06) · RF-32 (prototipo R0), RF-29/RF-30, RNF-21 (parcial), RNF-22 | ADR-0021 §2.2, §3, §7, §10: AC-17, AC-18 (aplicación), prueba 9, separación OpenAPI (V-04, V-05); OV-07-12; decisiones D6-01 a D6-08 | `themis.research.admission` (`settings`, `service`, `routes`, `wiring`), `core/main.py` (raíz de composición), `apps/web/app/research/`, `research-prototype/research-service.ts`, proxy `api/v1/[...segments]`; `packages/contracts/openapi.json`. Pruebas: `test_research_form.py`, `test_research_architecture.py`, `test_route_matrix.py`, `research-service.test.mjs`, `research-prototype.test.mjs`; E2E `scripts/research/check_form.ps1`, `check_form_http.py`. `submission-gate.ts` (V-06). Verificado con PostgreSQL 17.12 y Edge headless ([registro](HERMES-HER-06-IMPLEMENTATION.md)) y de forma independiente (024-E.2, 024-E.3). No acredita PA-16, PA-24 ni CP-15/CP-17. |
| MNE-09 · **cerrado técnicamente para R0/S0** (024-E.6, [acta](MNEMOSYNE-MNE-09-CLOSURE.md); [ADR-0024](adr/0024-analisis-descriptivo-instantaneas-supresion.md) *Aceptado* solo para R0/S0; ceros por definición demostrados por las reglas, `structural.py`; DV-M09-01: RB-17 no satisfecha) · RF-37, RF-38, RF-41 (parciales); PA-20, PA-21 (mecanismo) | Protocolo §13 (T-01 a T-15, SA-01 a SA-03) y §15.2 (k = 10, reglas 1 a 3, 5 y 6); ADR-0021 AC-25 y prueba negativa 5; O-A | `themis.research.analysis` (`snapshot`, `tables`, `disclosure`, `report`), `storage/snapshots.py`, migración `r0003_snapshots`, `scripts/research/analyse_snapshot.py`. Pruebas: `test_research_analysis.py`, `test_research_architecture.py`; contraste con los oráculos de MNE-08 `check_analysis.py`; verificador independiente de divulgación `check_disclosure.py` (024-E.5); PostgreSQL 17 `check_snapshots.py`, `check_postgres_extended.py`, `check_gate.ps1` (T10b), `check_history.ps1 -E1Revision r0002_batch_intake` ([registro](MNEMOSYNE-MNE-09-IMPLEMENTATION.md)). No acredita PA-23 ni D-19; F-01 es una limitación provisional de R0/S0 trasladada a MNE-10. |
| MNE-10 · **cerrado técnicamente para R0/S0** (024-E.8, [acta](MNEMOSYNE-MNE-10-CLOSURE.md); [ADR-0025](adr/0025-reconstruccion-intervalos-publicaciones-sucesivas.md) *Aceptado* solo para R0/S0; limitaciones LIM-M10-1 a LIM-M10-7) · RF-38, RNF-17, RB-17; PA-20, PA-23 (evaluación interna) | Protocolo §15.2 reglas 2 a 4 y 7; F-01, O-E6-1, O-E6-2 y DV-M09-01 del acta de MNE-09 | `analysis/identities.py`, `analysis/reidentification.py`, `disclosure.py` (constantes, INT-1, presupuesto de trabajo), `report.py` (N_val, ATR-1, publicaciones previas), `storage/snapshots.py` (instantáneas de la campaña), `analyse_snapshot.py` (`--previous`, `--unpublished`, `assess`). Pruebas: `test_research_analysis.py`, `check_analysis.py`, `check_disclosure.py` (identidades propias, certificados, publicaciones sucesivas, mutaciones), `check_snapshots.py` pruebas 10 y 11 ([registro](MNEMOSYNE-MNE-10-IMPLEMENTATION.md)). |
| HER-07 — diseño documental del UED y del selector, en revisión (rama `work/her-07-design`; [diseño](HERMES-HER-07-UED-DESIGN.md), [fuentes](HERMES-HER-07-SOURCES-ASSESSMENT.md), [ADR-0028](adr/0028-directorio-unificado-empleadores.md), aceptado parcialmente solo para R0/S0; D28-07 a D28-10 *Propuestas*) — RF-43 a RF-46, RNF-24, RNF-25, RB-19, RB-22, RB-23 (inactivos) | D-32 a D-41; CF-11 a CF-15; OV-05-10, OV-05-11, OV-06-12 a OV-06-14, OV-07-14 a OV-07-18; PA-23, PA-27 a PA-30 y CP-19 a CP-22 (sin acreditar) | Solo documentos. Pruebas propuestas AC28-01 a AC28-42 para HER-08 a HER-10 (proveedores P1 a P3, transición y API en AC28-29 a AC28-42), sin implementar; riesgos R-H7-1 a R-H7-5; [solicitud al SRI](HERMES-HER-07-SRI-REQUEST-DRAFT.md) sin enviar |
| HER-08 — núcleo de proveedores y proceso común del UED, sintético y sin cierre ([registro](HERMES-HER-08-RECORD.md); ADR-0028 aceptado parcialmente solo para R0/S0; D28-07 a D28-10 *Propuestas*) — RF-44 y RNF-25 (inactivos; solo sintético), RB-23 (parcial), RF-04 (exclusión de personas naturales), ADR-0010, ADR-0011 | AC28-01 a AC28-09, AC28-12, AC28-30, AC28-31, AC28-34, AC28-35; AC28-06 (HERMES), AC28-10 y AC28-11 (parciales); PA-28 (parcial, sin persistencia) | `apps/api/src/themis/hermes/ued/` (`canonical`, `normalize`, `contract`, `provider`, `file_provider`, `sources`, `pipeline`, `release`, `__main__`). Pruebas: `tests/test_hermes_ued.py`, datos en `tests/fixtures/ued/` |
| HER-09 — persistencia, catálogo sintético, P2 y P3 simulados y cambio de proveedor, sin cierre ([registro](HERMES-HER-09-RECORD.md); ADR-0028 aceptado parcialmente solo para R0/S0) — RF-44 y RNF-25 (inactivos; solo sintético), RB-23 (parcial), RF-04 (exclusión de personas naturales; L-H9-1), ADR-0010, ADR-0011 | AC28-07, AC28-10 (parte HERMES), AC28-11, AC28-29, AC28-32, AC28-37 (parte HERMES), AC28-38, AC28-39, AC28-41; AC28-33 parcial (V-06 y pertenencia al UED); AC28-34 parcial (verificado en P1; en P2 y P3, pendiente de V-06 y V-07); PA-28 (parcial, persistencia en perfil desechable); DU-02 (medición, sin decisión) | `apps/api/src/themis/hermes/ued/` (`generator`, `measure`, `simulated`, `transition` y ampliaciones), `apps/api/src/themis/hermes/ued_store.py`, `apps/api/migrations/versions/0012_ued_directory.py`, `infra/postgres/ued-role-grants.sql`. Pruebas: `tests/test_hermes_ued_her09.py`, `tests/test_hermes_ued_store.py` (`scripts/test-ued.ps1`) |
| HER-10a — instantánea del selector `SYN-UED-SEL`, sintética, **cerrada técnicamente R0/S0** ([acta](HERMES-HER-10A-CLOSURE.md), [registro](HERMES-HER-10A-RECORD.md); D28-07 y D28-10 aceptadas solo en lo que afecta a la instantánea, R0/S0; DU-10) — RF-44 y RNF-25 (inactivos; solo sintético), RNF-24 (preparación del formato), RB-14, ADR-0011 (D28-06, `UED-NORM-3`, O-15) | AC28-13, AC28-10 (instantánea), AC28-26, AC28-36, AC28-40 (en HERMES), AC28-42; AC28-06 (HERMES y definición del navegador en Node); DU-02 (medición, sin decisión) | `apps/api/src/themis/hermes/ued/snapshot.py`, `normalize.py` y `__main__.py`. Pruebas: `tests/test_hermes_ued_her10a.py` y el vector `tests/fixtures/ued/normalization-vectors.json` |
| HER-10b — selector local sintético, variante S1 `SYN-INSTR-S1-v0.1`, **implementado, sin cierre** ([registro](HERMES-HER-10B-RECORD.md); D-35, D-36, D-41 opción L provisional, D28-07 y D28-08 solo R0/S0; OV-06-12 a OV-06-14 resueltas documentalmente para S1 sintética) — RF-43, RF-44 (inactivos; solo sintético), RNF-24, RB-14, RB-22, RB-23, RL-04 (i) | AC28-14 a AC28-25 (salvo AC28-20 y AC28-21 en navegador real, pendientes del recorrido), AC28-26, AC28-28 (por rechazo del análisis de S1), AC28-40 (apertura), AC28-42; AC28-06 en Node; AC28-27 no aplica (opción L); PA-27 a PA-30 solo en sintético; CP-21 para el canal real | `themis/research/domain/{instrument,inventory,rules}.py`, `admission/`, `storage/postgres.py`, migración `r0005_campaign_selector`; `apps/web/app/research-prototype/{employer.ts,employer-selector.tsx,choice.tsx,flow.ts,form.tsx}`; instantánea `apps/web/public/research-selector/SYN-UED-SEL-1.0.0.json`. Pruebas: `tests/test_research_s1.py`, `test_research_form.py`, `test_hermes_ued_her10a.py`, `apps/web/tests/research-selector.test.mjs`; `scripts/research/check_form.ps1 -Variant S1` |

## 5. Cobertura

- **DIK-03:** RF-03/04 bajo catálogo cerrado: API y fichas SSR ejercitadas por la suite PostgreSQL y `scripts/check-identity-http.py`; RB-14 se aplica con `0003_synthetic_directory` y permisos de lectura.
- **HER-01/HER-02:** RF-02, RF-13 y RB-14 para registro cerrado, CSV normalizado, resultado idempotente y auditoría; PA-01 cubierto para `SYN-DIRECTORY` mediante pruebas de API/PostgreSQL y HTTP/SSR. RNF-11 se comprueba alterando la huella del manifiesto en una base desechable: el servidor avisa del fallo y la ficha conserva la última versión y fecha autorizadas.
- **HER-03 / HEP-03:** [PROMPT 009](performance/PROMPT-009.md) acredita RNF-04: 100.000 filas verificadas, diez clientes, p95 de búsqueda HTTP de 809,29 ms (SQL directo: 721,25 ms). Queda verificado el tramo de carga del directorio de PA-08; RNF-05 no se midió y PA-08 completo queda pendiente.
- **PROMPT 010:** DIK-02 / RNF-01: matriz de rutas de expedientes y aislamiento por propietario en `test_casework.py`. DIK-04: RF-05 para expedientes básicos y tramo de rectificación de RF-12; el borrado requiere DIK-12. DIK-13: migración `0005_synthetic_cases` y pruebas de permisos y contexto del rol real con RLS en ambos modos. PA-02 y PA-15 quedan limitadas al alcance disponible; faltan recursos hijos y activación antes de la Puerta B.
- **PROMPT 011:** DIK-12 / RF-12 / RNF-14 y PA-13 sintéticos: [procedimiento](DATA-LIFECYCLE.md), `0006_deletion_recovery`, `test_lifecycle.py` y humo de respaldo/restauración por Compose. RNF-09 operativo, cadencia de tareas, cifrado y validación de Puerta B siguen pendientes; no se acredita la purga de módulos aún no implementados.
- **PROMPT 012:** `0007_case_finance` y `test_finance.py` cubren el registro de RF-06 y las asignaciones de RF-07, incluido RB-02 y verificación declarada RB-07. DIK-05 y PA-03 quedan parciales: faltan la evaluación reproducible con `as_of` explícito, saldo al corte, vencimiento, atraso histórico y tratamiento de fechas desconocidas. DIK-12 extiende la purga por expediente y la prueba de restauración a los hijos financieros. RNF-09 operativo, la automatización de retención y Puerta B siguen pendientes.
- **PROMPT 013:** `0008_case_periods`, `test_periods.py` y `apps/web/tests/coverage.test.mjs` cubren el registro previsto por RF-08 / DIK-06 y la comparación descriptiva de RB-04. PA-04 queda parcial porque faltan RF-09–10, el cuestionario y AFF-001 formal. La matriz de rutas (DIK-02), RLS preparado (DIK-13) y la purga/restauración sintética (DIK-12) se amplían a ambas colecciones. No se atribuye evidencia de acreditación a una declaración ni se deduce ausencia acreditada de un vacío.
- **PROMPT 023-B:** `0011_temporal_attribution`. A-03 → RF-08, PA-04 (dominio diario común; `test_periods.py::test_common_daily_domain`). A-01 → RF-08/10, RB-10 (`test_evidence.py`: respaldo documental positivo/negativo, vigencia desconocida, transcripción). A-02/M-01 → RF-14, RB-06, RNF-01 (`test_rule_registry.py`). M-02/M-03 → RF-08 y atribución R2 (`test_evidence.py::test_attribution_follows_the_employer_at_record_time`). OBS-01/CA-01 exacto con permutación (`test_obs01_ca01_exact_and_independent_of_read_order`). A-04 → `scripts/check-environments.py`. Ver [remediación](DIKE-REMEDIATION-023B.md). PA-04/06/15 siguen abiertas.
- **Corrección de atribución (B-02):** el commit `77a6793` (PROMPT 020) pertenece a la extensión probatoria de **DIK-06/DIK-04** con controles DIK-02/12/13. **No** implementa DIK-07, que es el cuestionario versionado (RF-09, PA-05) y sigue pendiente.
- **PROMPT 020:** `0009_affiliation_evidence` y `test_evidence.py`: RF-08 y RB-07, atribución exacta y procedencia sintética; RNF-01/13/14 y RF-12, permisos mínimos, RLS, baja y purga de nuevas dependencias. RF-10/14 y RNF-15 reciben insumos revisionados; las reglas activas, evaluación e instantáneas quedan pendientes. Las pruebas del [modelo interno](DIKE-AFFILIATION-EVIDENCE.md) no cierran PA-04, PA-06 ni PA-15.

- **DIK-01:** RF-01, y alcance de identidad/auditoría de RF-13 y RNF-01–03: `apps/api/tests/test_identity.py`, `test_route_matrix.py`, `scripts/test-dike.ps1` y `scripts/check-identity-http.py`. Los controles de propiedad de expedientes, RLS, retención y restauración requieren sus módulos y pruebas posteriores.
- RF obligatorios (M) de 0.1: **18 de 18** con componente, prueba y PA (RF-01…14, 17, 23, 24, 28).
- RNF: **15 de 15** con prueba o verificación documental.
- DIKE verifica RF-12/RNF-14 con copias sintéticas en 0.1; Puerta B exige además el ensayo operativo RNF-09 y RLS RNF-13.

## 6. Trazabilidad del dominio B en la ERS v0.8

Las secciones 1 a 5 conservan la trazabilidad heredada. Esta sección traza los requisitos añadidos a los componentes previstos, a las [PA planificadas y no ejecutadas](TEST-PLAN.md#41-aceptación-planificada-del-dominio-b) o a los [criterios CP de la Puerta B-R](MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md#7-criterios-de-aceptación-de-la-recopilación-piloto). MNE-05, MNE-06 y MNE-07 están cerrados documentalmente para R0/S0. La [matriz ítem → variable → análisis de MNE-07](MNEMOSYNE-MNE-07-TRACEABILITY.md) corresponde al paquete verificado en 024-B.3.3-R. El [acta de cierre](MNEMOSYNE-MNE-07-CLOSURE.md) registra la armonización pendiente V12/Q13 y V14/Q15.01 antes del congelamiento. La armonización se aprobó en 024-B.6.1 ([complemento S0 v0.2](MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md)), sin congelar el instrumento para R1. MNE-08 está cerrado técnicamente para R0/S0 desde 024-B.6.5 ([acta](MNEMOSYNE-MNE-08-CLOSURE.md)), solo con datos sintéticos: RF-42 parcial; PA-16 no acreditada ([registro](MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md#5-trazabilidad)). C-02 condiciona RF-43 a RF-46, RNF-24 y RNF-25, RB-22 y RB-23, PA-27 a PA-30 y las precisiones de RB-19 y PA-23 sobre el selector. **[024-C.5]** El [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md), aceptado solo para R0/S0, traza RF-29, RF-30, RF-31, RF-34 a RF-36, RF-41, RNF-16 a RNF-19, RNF-22, RB-16, RB-18, RB-19, RB-21, PA-16, PA-17, PA-19, PA-22 y PA-24 a sus criterios AC-01 a AC-27 y a 30 pruebas negativas. Son criterios **planificados**: ninguno está satisfecho y ninguno acredita una PA. Ninguna funcionalidad de investigación está implementada. **[024-C.17]** HER-04 está cerrado técnicamente para R0/S0. El estado por criterio está en el [acta de cierre §5](HERMES-HER-04-CLOSURE.md#5-estado-de-los-criterios-adr-0021-con-las-sustituciones-de-adr-0022); ninguna funcionalidad de investigación está integrada en la aplicación y ninguna PA queda acreditada.

| Req. | Horizonte | Componente propuesto | PA | Backlog propuesto |
|---|---|---|---|---|
| RF-29, RF-30 | R0 | Instrumentos y diccionario (S0 v0.2 con el complemento HARM-01/HARM-02, 024-B.6.1) | PA-16 | MNE-06, MNE-07, MNE-08, HER-06 |
| RF-31 | R0 | Consentimiento separado | PA-17 | MNE-07 |
| RF-32 | Prototipo R0 · canal R1 | Formulario propio | PA-24; CP-05, CP-17 | HER-06, MNE-14 |
| RF-33, RF-34 | R0 | HERMES, importación de investigación | PA-18 | HER-05 |
| RF-35 | R0 | Almacenamiento separado (ADR-0021 §2 a §4, §9 y §10; AC-01 a AC-04, AC-10; aceptado R0/S0; implementado y verificado en local en 024-C.12 a 024-C.16.2 y cerrado técnicamente para R0/S0 en 024-C.17) | PA-19 | HER-04 ([acta de cierre](HERMES-HER-04-CLOSURE.md)) |
| RF-36 | Sintético R0 · real R1 | Retiro (diseño del diario y de la restauración en ADR-0021 §8; AC-11, AC-26) | PA-22 | MNE-11 (**cerrado técnicamente para R0/S0** en 024-E.10.8, [acta](MNEMOSYNE-MNE-11-CLOSURE.md); [ADR-0026](adr/0026-retiro-sintetico-con-codigo.md) *Aceptado* solo para R0/S0, dos publicaciones como máximo por campaña; PA-22 solo en su mecanismo sintético: código, solicitud, aplicación con diario, congelamiento, registro de publicaciones; `test_research_withdrawal.py`, `check_withdrawal.py`); infraestructura del diario y compuerta en HER-04 (A-2 incluida): volúmenes `research-lifecycle-data` y `research-backup` y `check_archive.ps1` (024-C.15; A-2 acreditado en 024-C.16; HER-04 cerrado para R0/S0 en 024-C.17) |
| RF-37, RF-41 | R0 | Análisis, preregistro y manifiesto | PA-21 | MNE-05, MNE-09 |
| RF-38 | R0 | Agregación con supresión | PA-20 | MNE-09 |
| RF-39 | R0 experimental | APOLLO investigación | PA-25 (tras APO-07 y APO-08) | APO-08 |
| RF-40 | R0, publicación OBS | Indicadores candidatos | PA-26 | MNE-15 |
| RF-42 | R0 | Generador de respuestas sintéticas (`research/mnemosyne/`, 024-B.6 a 024-B.6.3; parcial: retiro, RL-09/RL-10, agregación y canal A trasladados) | PA-16 (evidencia sintética parcial, no satisfecha) | MNE-08 (cerrado R0/S0, 024-B.6.5); traslados autorizados a HER-04 a HER-06 y MNE-09 a MNE-11 (el retiro, MNE-11, requiere HER-04) |
| RNF-16, RNF-17 | R0 | Diccionario y evaluación de reidentificación | PA-20, PA-23 | MNE-06, MNE-10 |
| RNF-18 | Antes de R1 | Aislamiento del corpus (ADR-0021: clúster propio como separación equivalente solo en R0, DH4-03; AC-01, AC-04, AC-11) | PA-19 | HER-04 (R0/S0); RLS definitivo antes de R1 |
| RNF-19, RNF-23 | Antes de R1 | Conservación e incidentes | CP-08 | MNE-12 |
| RNF-20 | R0 | Reproducibilidad del análisis | PA-21 | MNE-09 |
| RNF-21 | Antes de R1 | Accesibilidad del instrumento | CP-15 | MNE-07, HER-06 |
| RNF-22 | R0 | Sin rastreadores | PA-19, PA-24 | HER-06 |
| RB-16 a RB-21 | Transversal | Dominio B | PA-16, PA-19 a PA-22 | MNE-05 a MNE-11 |
| RF-43 **[024-A.5]** | Sintético R0 · R1 | Selector de organización (fuera de MNE-07 R0/S0) | PA-27; CP-19 | HER-10; diseño condicionado por C-02 |
| RF-44, RNF-25 **[024-A.5]** | Sintético R0 · fuentes reales tras D-40 | HERMES, directorio unificado | PA-28; CP-20 | HER-07 a HER-09 |
| RF-45 **[024-A.5]** | R0 | Coincidencias | PA-29 | HER-09, HER-10 |
| RF-46, RNF-24 **[024-A.5]** | Sintético R0 · R1 | Derivación en el dispositivo y búsqueda sujeta a RNF-24 (inactivos hasta sus decisiones) | PA-30; CP-21 | HER-10 |
| RB-22, RB-23 **[024-A.5]** | Transversal | Modalidades; organización frente a establecimiento | PA-27 a PA-30; CP-22 | HER-07, MNE-06 |

**MNE-05 (cerrado documentalmente para R0/S0 en 024-B.1.5).** El [protocolo científico v0.1](MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md) y el [borrador de preregistro R0](MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md) trazan documentalmente: RF-41 (preregistro, manifiesto, desviaciones y secuencia del depósito: protocolo §§16, 17 y 20, preregistro §§12, 14 y 16); RF-37 y RB-17 (denominadores, bases nulas, matriz pregunta → análisis → tabla y análisis descriptivo sin inferencia poblacional: protocolo §13, preregistro §8); RB-16 (niveles de afirmación y configuraciones declarativas: protocolo §§5 y 7.3); RB-18 (estados NS, PNR, OM, AB, NA y SE: protocolo §12.2); RB-19 y RNF-17 (divulgación con `k = 10`: protocolo §15); RB-20 y RF-39 (separación experimental: protocolo §14); RF-35 y RB-12 (separación de dominios: protocolo §15.3). El [registro de cumplimiento](MNEMOSYNE-MNE-05-OBSERVATIONS-COMPLIANCE.md) documenta OV-05-01 a OV-05-11 y conserva las verificaciones trasladadas. PA-21 sigue planificada y no ejecutada.

**MNE-06 (cerrado documentalmente para R0/S0 en 024-B.2.6).** El [diccionario de variables v0.1](MNEMOSYNE-DATA-DICTIONARY-v0.1.md) traza RF-30 (variables, categorías, estados NS, NA y PNR, justificación, riesgo y regla de agregación: §§2–4, 7 y 11.2.1), RB-18 (matriz variable × estado y regla SE/AB: §§4–4.1), RNF-16 (minimización y necesidad, con M02 excluida: §§2.4 y 7), RNF-17 (regla de agregación por variable: §3), RF-34 (reglas de validación y limpieza: §5.4), RF-41 (contadores agregados y versiones: §§3 y 8) y PA-24 (sin marcas temporales por respuesta: §3 M01). La [especificación del catálogo territorial](MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md) traza el catálogo de RF-30 con la DPA 2026 aportada y verificada por la sesión redactora en 024-B.2.2 (§9; catálogos derivados locales, fuera del repositorio), pendiente de verificación independiente. El [registro de cumplimiento OV-06](MNEMOSYNE-MNE-06-OBSERVATIONS-COMPLIANCE.md) documenta OV-06-01 a OV-06-14. PA-16 sigue planificada y no ejecutada.

Cobertura planificada: los 18 RF nuevos (RF-29 a RF-46) tienen PA o criterio de la Puerta B-R. PA-25 no aplica hasta APO-07 y APO-08; PA-27 a PA-30 están inactivas para ejecución por C-02. PA-23 y RNF-17 se aplican junto con la [interpretación vinculante de OV-06-09](DATA-GOVERNANCE.md#71-control-de-divulgación). RB-05 y RB-12 se verifican también mediante revisión documental. Criterios de remediación por hallazgo en [ATHENA-REVIEW-RESOLUTION.md](ATHENA-REVIEW-RESOLUTION.md).
