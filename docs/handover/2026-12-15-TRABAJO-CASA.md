# THEMIS — Relevo TRABAJO → CASA (15 de diciembre de 2026)

**Estado del relevo:** paquete v0.8 **publicado como candidato, sin activar**, por decisión expresa del responsable al cerrar PROMPT 024-A.10 en TRABAJO. La **ERS v0.7 sigue vigente**. Las Puertas B y B-R siguen **cerradas**.

## 1. Por qué no se activó la v0.8

PROMPT 024-A.10 exigía que la verificación de 024-A.9 (Fase I) la hiciera una sesión que no hubiera redactado 024-A.9. La sesión de TRABAJO que preparó este relevo redactó 024-A.4, 024-A.5, 024-A.7 y 024-A.9, de modo que **no podía verificar ni activar**. El responsable eligió publicar el paquete como candidato para poder continuar desde CASA. La verificación independiente y la activación formal (Fases I y II de 024-A.10) quedan **pendientes**.

## 2. Incrementos de la jornada

| Incremento | Resultado |
|---|---|
| 024-A.3 | Revisión documental del paquete v0.8 (hallazgos IR-\*) |
| 024-A.4 | Remediación de IR-\*, acta preparada, registro de observaciones vinculantes |
| 024-A.5 | Diseño candidato del directorio unificado de organizaciones (UED) y del selector |
| 024-A.6 / 024-A.6-R | Autorrevisión y ratificación en sesión hija, ambas de independencia nula o limitada (HR-\*, SH-\*) |
| 024-A.7 | Consolidación: cláusulas C-01 a C-08, requisitos del selector condicionados |
| 024-A.8 | Verificación en sesión independiente (dictamen **REPORTADO** por el responsable; informe no versionado): ERS v0.8 aprobada con observaciones; adenda aprobada; UED no aprobado como especificación de aceptación por dos inconsistencias; inicio documental de R0 aprobado con observaciones |
| 024-A.9 | Corrección de PA-23 (VA-01) y PA-30 (VA-02); registro literal de la autorización del responsable |
| 024-A.10 | Fase I no ejecutable en la sesión redactora; publicación como candidato autorizada; este relevo |

## 3. Línea base

- **Vigente:** [ERS v0.7](../THEMIS-ERS-v0.7.md), con su paquete probatorio R2.
- **Candidata autorizada con condición:** [ERS v0.8](../THEMIS-ERS-v0.8-CANDIDATE.md) y [adenda temporal al paquete probatorio R2](../R2-TEMPORAL-ADDENDUM-CANDIDATE.md). Entran en vigor solo con las condiciones del [acta §11](../ATHENA-ERS-v0.8-APPROVAL.md#11-condiciones-de-entrada-en-vigor).
- **Totales de v0.8:** 46 RF, 25 RNF, 23 RB y 30 PA (124). Los 73 identificadores de v0.7 se conservan en sus 84 filas literales. Nueve huellas históricas intactas.

## 4. Decisiones

- **Autorizadas por el responsable el 15-12-2026, condicionadas a la verificación de 024-A.9 (10):** D-14, D-15, D-16, D-20, D-21, D-22, D-23, D-31 (ratificación), D-35 (solo diseño) y D-36. Texto literal en el [acta §10](../ATHENA-ERS-v0.8-APPROVAL.md#10-registro-de-autorización-del-responsable).
- **Pendientes (18):** D-17, D-18, D-19, D-24, D-25, D-26, D-27, D-28, D-29, D-30, D-32, D-33, D-34, D-37, D-38, D-39, D-40 y D-41.
- **No autorizado:** implementación del selector o del UED, tratamiento de datos reales, cierre de las Puertas B o B-R, cooperación institucional.

## 5. Dictámenes y verificación pendiente

- **024-A.8:** REPORTADO (comunicado por el responsable; informe no versionado). Señaló VA-01 (PA-23) y VA-02 (PA-30).
- **VA-01 y VA-02:** corregidos en 024-A.9 por la sesión redactora; **sin verificar**.
- **Huellas a verificar** (archivos LF; `.gitattributes` fija `eol=lf`):

| Documento | SHA-256 |
|---|---|
| THEMIS-ERS-v0.8-CANDIDATE.md | `53F05E7FD043DE29D9DF9DCB968D75839EC5F8C753C90B58990F7237A8270E69` |
| ATHENA-ERS-v0.8-APPROVAL.md | `DB4D2EB4E90FE8B8A28F9EA78D2688777C227CC53734B6A9355C4A31E3EE4D65` |
| ATHENA-ERS-v0.8-CHANGELOG.md | `BF4D07BEA40D916057AEB87D4BA1530A67AABFB64EDE3E77C32A8E393B678A4A` |
| ATHENA-v0.8-PLANNING.md | `E1B1E6A377736ACEE407E5DC09682E4CABF1EDDF9C2B29308DFAA9B3986FB1E5` |
| MNEMOSYNE-R0-BINDING-OBSERVATIONS.md | `5D9B95A331DF37A380B4FF29A6FA7B7DB49801811109DB8E790F6DEA6A239B0B` |
| THEMIS-UNIFIED-EMPLOYER-DIRECTORY-CANDIDATE.md | `9DDE13C7ECE90DA0179775C13AEC1CC3C530CA77C8822F04022544C78149F1F1` |

El acta §3 lista las 18 huellas (9 históricas y 9 del paquete).

## 6. Estado de los módulos

| Módulo | Estado |
|---|---|
| ATHENA | Cerrada documentalmente sobre v0.7; ampliación v0.8 candidata, pendiente de verificación y activación |
| ATLAS | Verificada en local; remoto público; CI alojada no autorizada |
| DIKE | Remediación 023-B (`0011_temporal_attribution`) reauditada en 023-C. **DIK-09 bloqueado** por N-01, N-02 y el incremento correctivo D-30; OBS-02 pendiente. Estado de DEV/DEMO no comprobado en TRABAJO (sin Docker) |
| HERMES | HER-01 a HER-03 verificados; HER-04 a HER-10 propuestos, no autorizados |
| APOLLO | No autorizada; APO-07 pendiente; APO-08 propuesta |
| ARTEMIS | Versión 0.2; no iniciada |
| DIONYSUS | Posterior y opcional; no iniciada |
| HEPHAESTUS | Transversal; abiertos N-01 a N-04, B-07 y M-05; RNF-05 pendiente |
| MNEMOSYNE | Solo documental; MNE-05 a MNE-07 preparados (contenido mínimo), **no iniciados** |
| ZEUS | No autorizada |

**UED:** diseño documental y sintético; requisitos RF-43 a RF-46 y asociados **inactivos** (cláusula C-02); implementación no autorizada. **Pruebas:** en esta jornada no se ejecutó ninguna; PA-16 a PA-30 son pruebas planificadas, no ejecutadas.

## 7. Observaciones vinculantes

Las del [registro vinculante](../MNEMOSYNE-R0-BINDING-OBSERVATIONS.md): OV-05-\*, OV-06-\*, OV-07-\* (incluidas IR-A1 y HR-A2 en OV-07-16) y las condiciones HR-A1, HR-M2 y HR-M4 para D-41, su ADR y HER-10. Cláusulas C-01 a C-08 en el [acta §6](../ATHENA-ERS-v0.8-APPROVAL.md#6-cláusulas-vinculantes).

## 8. Lectura obligatoria para el siguiente agente

1. `AGENTS.md`.
2. Este relevo.
3. [Acta de la ERS v0.8](../ATHENA-ERS-v0.8-APPROVAL.md), en especial §§3, 5, 10 y 11.
4. PA-23 y PA-30 de la [ERS v0.8 candidata](../THEMIS-ERS-v0.8-CANDIDATE.md) (§10).
5. [Registro de observaciones vinculantes](../MNEMOSYNE-R0-BINDING-OBSERVATIONS.md) (§3.3 para MNE-05).

## 9. Recuperación desde CASA

Desde la copia local de CASA (PowerShell):

```powershell
git status --porcelain=v1          # conservar cualquier cambio local; no descartarlo
git fetch origin
git switch main
git pull --ff-only origin main     # si falla por divergencia, detenerse e informar
git rev-parse HEAD
git rev-parse origin/main          # deben coincidir con el commit de este relevo o uno posterior
Get-FileHash docs/THEMIS-ERS-v0.8-CANDIDATE.md -Algorithm SHA256
Get-FileHash docs/ATHENA-ERS-v0.8-APPROVAL.md -Algorithm SHA256
```

Si alguna huella no coincide con la §5, no activar y revisar los finales de línea (`git ls-files --eol docs/THEMIS-ERS-v0.8-CANDIDATE.md` debe mostrar `i/lf w/lf`).

## 10. Próximo paso recomendado

1. **Primero:** verificación independiente y activación (Fases I y II de 024-A.10) en una **sesión nueva** abierta por el responsable en CASA, que no continúe ninguna conversación de TRABAJO. Alcance: VA-01, VA-02, el registro de autorización (§10 del acta) y las huellas. Si es satisfactoria, transición formal (acta §7 y §11).
2. **Después, con autorización expresa:** PROMPT 024-B.1 — MNEMOSYNE MNE-05, protocolo y preregistro (objetivos, preguntas, hipótesis descriptivas, población, empleo de referencia, muestreo voluntario, sesgos, metodología estadística, divulgación, limitaciones, borrador de preregistro y OV-05-01 a OV-05-11). La cooperación institucional sigue fuera de alcance.

## 11. Limitaciones

- La sesión que preparó este relevo redactó el paquete; nada de lo aquí afirmado sobre 024-A.9 está verificado de forma independiente.
- El dictamen de 024-A.8 solo consta como lo comunicó el responsable.
- No se ejecutaron pruebas ni Docker, ni se consultaron fuentes institucionales o jurídicas.
- El estado de DEV/DEMO (última comprobación en 023-C) no se revisó en esta jornada.
