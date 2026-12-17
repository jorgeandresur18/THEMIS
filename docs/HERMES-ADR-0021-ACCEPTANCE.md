# Acta de aceptación del ADR-0021 (HER-04), exclusivamente para R0/S0

- **PROMPT:** 024-C.5 (equipo CASA), 2026-12-17.
- **Objeto:** [ADR-0021: Almacenamiento científico independiente del dominio B (HER-04)](adr/0021-almacenamiento-cientifico-independiente.md).
- **Acto:** aceptación **arquitectónica** del responsable, Ing. Jorge Andrés Urgilés. **No autoriza la implementación.**

## 1. Actos autorizados

El responsable aceptó el dictamen independiente 024-C.4 y autorizó formalmente:

1. ADR-0021, **exclusivamente para R0/S0**.
2. La sustitución parcial de ADR-0001 conforme al anexo B del ADR-0021, solo en el número de bases de datos. El archivo de ADR-0001 no se modifica; la sustitución consta en el [índice de ADR](adr/README.md).
3. Las decisiones DH4-01 a DH4-07, con sus restricciones.
4. El registro de DH4-08 como pendiente de D-24.

| Acto | Estado |
|---|---|
| Aceptación arquitectónica (R0/S0) | **Concedida** |
| Autorización de implementación de HER-04 | **No concedida** |
| Cumplimiento funcional | **No acreditado** |
| Investigación real | **No autorizada** |

## 2. Integridad

| Control | Valor |
|---|---|
| HEAD de partida | `e8914094a68fb9808fde55db7665c62e20dcf09e` (igual a `origin/main` al iniciar) |
| SHA-256 de la revisión 2 evaluada en 024-C.4 | `d01aa35f0667f889eb14415cf09283f96d69fce13e88f7e05722307d84fec2d5` (63 869 bytes) |
| SHA-256 de la versión aceptada | `a87e9652ffe70273dafd11c4a1a6a20c4557b242e913ccd5facea786363f0ad2` (69 839 bytes) |
| Comprobación de la conservación del diseño | Al revertir sobre una copia temporal solo las seis anotaciones de aceptación y el anexo C, se obtiene de nuevo `d01aa35f…2d5`. El diseño evaluado no cambió |
| Manifiesto MNE-08 (`adaa3e9c…48d5`) | 20/20 |
| Manifiesto MNE-07 (`87b3167b…8aebe`) | 7/7 |
| Documentos protegidos | Sin cambios respecto del HEAD de partida: ERS, candidatas y adenda R2, acta de ATHENA, ADR aceptados (incluido ADR-0001), ADR-0020, `research/` y documentos MNEMOSYNE |

Cambios de la versión aceptada respecto de la revisión 2: estado, fecha y decisores; relación con ADR-0001; fila «ADR-0001» de las decisiones pendientes; «Validación pendiente»; historial A.3; encabezado del anexo B; y el anexo C nuevo. Las secciones de decisión, criterios y pruebas no cambian.

## 3. Dictamen 024-C.4

Verificación independiente en solo lectura y sin delegación. Informe emitido en sesión y no versionado; su resultado consta en el [anexo C.2 del ADR](adr/0021-almacenamiento-cientifico-independiente.md#c2-dictamen-024-c4-resumen). Resultado: **favorable, con observaciones no bloqueantes V-01 a V-07**. B-1 a B-4 resueltos; O-01 a O-16 con tratamiento respaldado; AC-01 a AC-27 y pruebas 1 a 30 completos; A-1 y A-2, ampliaciones explícitas; PROP-CNT-01 a 03, diferibles; DH4-01 a DH4-08, coherentes; anexo B, conforme.

## 4. Condiciones pendientes

| Elemento | Condición |
|---|---|
| A-1 y A-2 | Requieren autorización explícita de implementación |
| PROP-CNT-02 | Resolver antes de implementar HER-04 |
| PROP-CNT-01 | Resolver antes del cierre técnico de HER-04 y, en todo caso, antes de HER-06 |
| PROP-CNT-03 | Resolver antes de HER-05 |
| V-01 a V-07 | Condiciones de implementación; detalle en el [anexo C.3](adr/0021-almacenamiento-cientifico-independiente.md#c3-condiciones-pendientes-de-implementación-v-01-a-v-07). No modifican el diseño |
| PP-03 y DH4-08 | Decisiones pendientes |
| AC-01 a AC-27 | No se declaran satisfechos |
| PA-16 / RF-42 | PA-16 sin acreditar; RF-42 parcial; instrumento sin congelar para R1 |
| HER-05, HER-06 y MNE-11 | No autorizados |
| D-19, D-24, D-25, D-26, D-29, CP-12, CP-17, PP-10 | Abiertas |
| Puertas B y B-R | Cerradas |

## 5. Documentos actualizados

[Índice de ADR](adr/README.md), `AGENTS.md` §2 y §6, [BACKLOG](BACKLOG.md) (fase 03), [ROADMAP](ROADMAP.md), [SAD](THEMIS-SAD-v0.1.md) §4.1, §4.2, §7, §9, §10 y §11, y [TRACEABILITY-MATRIX](TRACEABILITY-MATRIX.md) §4 y §6. `TEST-PLAN.md` no se modifica: los criterios del ADR son planificados y no amplían las PA vigentes.

Sin código, migraciones, servicios, dependencias ni datos reales.
