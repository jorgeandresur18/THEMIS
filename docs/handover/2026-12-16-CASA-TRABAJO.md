# THEMIS — Relevo CASA → TRABAJO (16 de diciembre de 2026)

**PROMPT 024-A.13.** La [ERS v0.8](../THEMIS-ERS-v0.8.md) está vigente desde el **16 de diciembre de 2026**. ATHENA queda cerrada para esta línea base. El responsable autorizó publicar la activación de 024-A.12 y este relevo. El commit de activación es `2f793aed9681ea6057c54cd8fa9db9b67c082190`. Las Puertas B y B-R permanecen cerradas.

## 1. Verificación y activación

- **024-A.11, HEPHAESTUS:** revisión documental puntual, independiente de la redacción de 024-A.4 a 024-A.9, de solo lectura y sin delegación. El responsable comunicó el dictamen en 024-A.12: **«APROBADO CON OBSERVACIONES — LISTO PARA ACTIVACIÓN CON CONDICIONES DOCUMENTADAS.»** VA-01 (PA-23) y VA-02 (PA-30) fueron satisfactorios. El [acta §§5, 9 y 11](../ATHENA-ERS-v0.8-APPROVAL.md#5-hallazgos-de-las-revisiones) registra esa procedencia; el informe íntegro no forma parte del repositorio. El dictamen anterior de 024-A.8 también consta como comunicado por el responsable, sin informe versionado. En 024-A.11 se cotejó la conservación de la cita del autor en Git; la solicitud original de 024-A.9 no está versionada para un cotejo literal independiente.
- **024-A.12, ATHENA:** activación expresa por el responsable conforme al acta §11. Se conservó la candidata intacta y se creó una edición vigente separada, con **46 RF, 25 RNF, 23 RB y 30 PA (124 identificadores únicos)**. Los **73 identificadores históricos** se conservan en sus **84 filas literales**.
- **024-A.13, CASA:** comprobación previa a la publicación de las nueve huellas de activación, las 18 huellas del acta anterior (incluidas las nueve históricas), equivalencia normativa, cláusulas C-01 a C-08, decisiones y trazabilidad. Publicación autorizada exclusivamente para estos documentos.

## 2. Huellas de referencia

| Documento | SHA-256 |
|---|---|
| `docs/THEMIS-ERS-v0.8.md` | `07CB5C8BD6C19A605A3FBEFAF4A25B0BBB046BB74515C5DFCCD33CCB6DFAEA9C` |
| `docs/ATHENA-ERS-v0.8-APPROVAL.md` | `CD02E35EA499E97F5C4873C8ED1C28C744A023CFE70E7DBA5E172E9CF15B5E7F` |
| `AGENTS.md` | `8212828934B59CEF48EED1F48A7EC689A39A96DF274B5656D251E834619596E4` |
| `docs/ROADMAP.md` | `04858A0E2642D43E5F593808A393C355BEA0753BF7C2EE3DF12C19ACD835BCD3` |
| `docs/BACKLOG.md` | `7FB6ACA1F8B4110091FA950FAB5B001FBF3584AA5AC03BB40876CD7AB603E54F` |
| `docs/TRACEABILITY-MATRIX.md` | `ECA517A3F71D84D883339CE91DA40D343D4291C82ADB8DED71C239123E8E9193` |
| `docs/TEST-PLAN.md` | `CEE51AA7119DCA69733950B825769C960250EA309788A8D7C94B576026D5D46B` |
| `docs/THEMIS-SAD-v0.1.md` | `5B615D76C25314AC43FD354D06C390A875B63214B095EBCE39C12F4BFC9DAC72` |
| `docs/DATA-GOVERNANCE.md` | `1279628FD21489EAD68880DF8D881AC4AFEAAA711FEEBAF92C916963B48540A4` |
| `docs/THEMIS-ERS-v0.8-CANDIDATE.md` (conservada) | `53F05E7FD043DE29D9DF9DCB968D75839EC5F8C753C90B58990F7237A8270E69` |
| `docs/R2-TEMPORAL-ADDENDUM-CANDIDATE.md` (texto vigente por referencia) | `CDB35627C2AC7E1EF2D29E310F42EB40B19C9809A5382FA6292927B0C17F3D86` |

Las nueve huellas históricas y las nueve candidatas constan en el [acta §§3.1–3.2](../ATHENA-ERS-v0.8-APPROVAL.md#3-huellas-sha-256). Este relevo conserva una referencia externa a la huella del acta vigente.

## 3. Decisiones, bloqueos y pruebas

- **Formalizadas (10):** D-14 (ERS v0.8), D-15 (adenda temporal R2), D-16 (R0 documental con ejemplos sintéticos), D-20 (provincia y cantón opcionales), D-21 (excluir tamaño del lugar de trabajo), D-22 (excluir edad y género), D-23 (`k = 10` inicial), D-31 (ratificación del push anterior), D-35 (diseño documental del selector) y D-36 (categorías alternativas para organizaciones no encontradas). **Pendientes (18):** D-17 a D-19, D-24 a D-30, D-32 a D-34 y D-37 a D-41. Véase el [acta §4](../ATHENA-ERS-v0.8-APPROVAL.md#4-matriz-de-decisiones-d-14-a-d-41).
- **DIKE:** la [adenda temporal](../R2-TEMPORAL-ADDENDUM-CANDIDATE.md) es complemento normativo y prevalece en su dominio temporal sintético; los documentos aprobados de R2 conservan sus huellas. N-01, N-02 y D-30 siguen pendientes; DIK-09 y AFF-001 ejecutable siguen sin autorizar. OBS-02 sigue pendiente antes de exponer resultados probatorios.
- **MNEMOSYNE:** MNE-05 a MNE-07 planificados y aún sin autorización individual. No hay funcionalidad de investigación implementada. El UED y el selector siguen condicionados por C-02, sus decisiones y ADR; D-35 y D-36 cubren solo diseño documental. APO-07 sigue pendiente y APO-08 es una propuesta. La cooperación institucional queda fuera del alcance funcional.
- **Observaciones vinculantes:** rigen C-01 a C-08 y el [registro de observaciones de R0](../MNEMOSYNE-R0-BINDING-OBSERVATIONS.md). [DATA-GOVERNANCE §7.1](../DATA-GOVERNANCE.md#71-control-de-divulgación) precisa OV-06-09: `n ≥ k` es necesario, pero insuficiente. Se exige supresión complementaria y evaluar reidentificación residual, reconstrucción por diferencias y represalias; una categoría puede suprimirse aunque supere el umbral.
- **Pruebas:** [PA-16 a PA-30](../TEST-PLAN.md#41-aceptación-planificada-del-dominio-b) planificadas y no ejecutadas. PA-25 depende de APO-07 y APO-08; PA-27 a PA-30 están inactivas para ejecución por C-02. La aceptación documental y la futura verificación sintética no sustituyen la validación en el canal real.

## 4. Recuperación desde TRABAJO

Desde la raíz de la copia de THEMIS en TRABAJO, en PowerShell, revise primero `git status` y la URL de `origin`. Si hay cambios versionados o en el índice, si el remoto no es el oficial o si falla el avance rápido, deténgase y conserve el trabajo existente. Los archivos locales sin seguimiento deben preservarse.

```powershell
git status --short --branch
git remote get-url origin
git switch main
git pull --ff-only origin main
git rev-parse HEAD
git rev-parse origin/main
git log -1 --format=%H -- docs/handover/2026-12-16-CASA-TRABAJO.md
git merge-base --is-ancestor 2f793aed9681ea6057c54cd8fa9db9b67c082190 HEAD
Get-FileHash -Algorithm SHA256 -Path docs/THEMIS-ERS-v0.8.md,docs/ATHENA-ERS-v0.8-APPROVAL.md
git status --short --branch
```

`origin` debe resolver al repositorio oficial `https://github.com/jorgeandresur18/THEMIS.git`. Compruebe que HEAD coincide con `origin/main` y contiene el commit de activación y el relevo publicado; `git merge-base --is-ancestor` debe devolver código 0. Si las huellas difieren de la tabla, verifique primero si hubo cambios posteriores autorizados. Todo el material necesario para continuar está versionado; los borradores locales no forman parte del relevo.

## 5. Lectura y siguiente incremento

Leer [`AGENTS.md`](../../AGENTS.md), este relevo, la [ERS v0.8](../THEMIS-ERS-v0.8.md), el [acta vigente](../ATHENA-ERS-v0.8-APPROVAL.md), el [BACKLOG](../BACKLOG.md), la [propuesta de investigación](../MNEMOSYNE-RESEARCH-PROPOSAL-v0.8.md) y las [observaciones OV-05-01 a OV-05-11](../MNEMOSYNE-R0-BINDING-OBSERVATIONS.md#1-mne-05--protocolo-científico-y-preregistro). Consultar también [DATA-GOVERNANCE §7.1](../DATA-GOVERNANCE.md#71-control-de-divulgación) y [TEST-PLAN §4.1](../TEST-PLAN.md#41-aceptación-planificada-del-dominio-b) para el alcance de divulgación y aceptación.

**PROMPT 024-B.1 — MNEMOSYNE MNE-05: protocolo científico y preregistro.** Pendiente de autorización expresa. Alcance exclusivamente documental, con ejemplos sintéticos: objetivos, preguntas, hipótesis descriptivas, población objetivo, empleo y período de referencia, muestreo voluntario, sesgos, análisis estadístico, divulgación, limitaciones, borrador de preregistro y OV-05-01 a OV-05-11. Aplicar el umbral inicial de divulgación y la separación entre el corpus de investigación y los expedientes personales.

## 6. Limitaciones

La revisión de la línea base fue documental. No se ejecutaron pruebas de producto, Docker ni migraciones, ni se comprobaron DEV/DEMO. Las condiciones jurídicas y éticas siguen pendientes de las revisiones correspondientes; no se consultaron fuentes institucionales. No se validó un canal real, la privacidad del selector, la representatividad de la muestra ni la metodología neutrosófica. No se inició MNE-05 ni se autoriza por este relevo.
