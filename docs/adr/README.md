# Registros de decisiones de arquitectura (ADR)

**Estados:**

| Estado | Significado |
|---|---|
| **Aceptado** | Aprobado por el responsable (decisión D-xx) o fijado por la ERS. |
| **Aceptado provisionalmente** | Aprobado con una condición de validación científica, jurídica o técnica. |
| **Propuesto** | Recomendación de ATHENA pendiente de aprobación. |
| **Rechazado** / **Sustituido por ADR-NNNN** | — |

Un ADR *Aceptado* no se edita: para cambiarlo se crea uno nuevo que lo sustituya (AGENTS.md §4).

| ADR | Título | Estado | Decisión origen |
|---|---|---|---|
| [0001](0001-monolito-modular.md) | Monolito modular | Aceptado; **sustituido parcialmente por ADR-0021 (número de bases de datos)**, 024-C.5 | ERS §8, D-02 |
| [0002](0002-web-api-proxy-mismo-origen.md) | Separación web/API con proxy en el mismo origen | Aceptado | PROMPT 004 |
| [0003](0003-postgresql-sin-supabase.md) | PostgreSQL local sin dependencia de Supabase | Aceptado | D-03 |
| [0004](0004-autenticacion-propia-sesiones.md) | Autenticación propia, sesiones opacas y registro cerrado | Aceptado | D-04 |
| [0005](0005-reglas-como-codigo-versionado.md) | Reglas como código versionado con metadatos en BD | Aceptado | PROMPT 005 |
| [0006](0006-evaluaciones-inmutables-fecha-corte.md) | Evaluaciones inmutables y fecha de corte explícita | Aceptado | PROMPT 005 |
| [0007](0007-aritmetica-decimal.md) | Aritmética decimal para dinero | Aceptado | ERS §8, RB-02 |
| [0008](0008-apollo-python-puro.md) | APOLLO como paquete Python puro | Aceptado | PROMPT 002 §3 |
| [0009](0009-modo-demo-aislado-local.md) | Modo demo aislado y local | Aceptado | D-06 |
| [0010](0010-datos-sinteticos-identificadores.md) | Datos sintéticos, identificadores SYN y exclusión de personas naturales | Aceptado | D-07, D-11 |
| [0011](0011-busqueda-pg-trgm.md) | Búsqueda con pg_trgm y columna normalizada | Aceptado como candidato | PROMPT 004 |
| [0012](0012-contrato-openapi-tipos-ts.md) | Contrato OpenAPI y tipos TypeScript generados | Aceptado, incremental | PROMPT 004 |
| [0013](0013-sin-ia-generativa-mvp.md) | Sin IA generativa ni LLM en 0.1 | Aceptado | ERS §8, RNF-10 |
| [0014](0014-errores-rfc9457-404.md) | Errores RFC 9457 y 404 ante recursos ajenos | Aceptado | PROMPT 004 |
| [0015](0015-apollo-modelo-evidencia.md) | Modelo de evidencia de APOLLO | Histórico; sustituido experimentalmente por 0019 | D-08 |
| [0016](0016-eliminacion-purga-respaldos.md) | Eliminación, purga y respaldos | Histórico; política sustituida provisionalmente por 0020 | D-12 |
| [0017](0017-rls-antes-de-datos-reales.md) | RLS de PostgreSQL antes de datos reales | Aceptado | D-05 |
| [0018](0018-versiones-atlas.md) | Versiones reproducibles de ATLAS | Adoptado localmente | PROMPT 005 |
| [0019](0019-apollo-max-y-revision-cientifica.md) | APOLLO con máximo y revisión previa | Experimental | PROMPT 004 |
| [0020](0020-restauracion-y-registro-de-eliminacion.md) | Restauración segura y registro de eliminación | Provisional, pendiente de validación jurídica | PROMPT 004, D-12 |
| [0021](0021-almacenamiento-cientifico-independiente.md) | Almacenamiento científico independiente del dominio B (HER-04) | **Aceptado exclusivamente para R0/S0** ([acta](../HERMES-ADR-0021-ACCEPTANCE.md)); sustituido parcialmente por ADR-0022 (contadores y admisión) y por ADR-0023 (§7.6, fila CNT-08 de §7.5, fila `research_app` y bitácora de §9, §3 `intake/`, §10, AC-07 y prueba 26, AC-04, AC-15 y respaldos; PCB-01 a PCB-04 y PCB-08 a PCB-13) | D-18, PROMPT 024-C.1 a 024-C.5 |
| [0022](0022-armonizacion-contadores-admision.md) | Armonización de los contadores y de la admisión del dominio B | **Aceptado exclusivamente para R0/S0** por [acta 024-C.10](../HERMES-ADR-0022-ACCEPTANCE.md); sustituido parcialmente por ADR-0023 (lista de códigos de §6 y AC22-05, casilla de CNT-13 y AC22-09; PCB-05 a PCB-07 y PCB-11) | PROP-CNT-01, PROP-CNT-02, V-02 |
| [0023](0023-importacion-atomica-lotes-canal-c.md) | Importación atómica de lotes del canal C en el dominio B (HER-05) | **Aceptado exclusivamente para R0/S0** (revisión 4) por [acta 024-D.7](../HERMES-HER-05-DESIGN-ACCEPTANCE.md) | PROP-CNT-03, DA-01 a DA-09, complemento S0 v0.4 |
| [0024](0024-analisis-descriptivo-instantaneas-supresion.md) | Análisis descriptivo sobre instantáneas congeladas con supresión (MNE-09) | **Aceptado exclusivamente para R0/S0** (024-E.6, [acta](../MNEMOSYNE-MNE-09-CLOSURE.md)) | 024-E.3 §7, protocolo §13 y §15.2 |
| [0025](0025-reconstruccion-intervalos-publicaciones-sucesivas.md) | Protección frente a la reconstrucción, intervalos y publicaciones sucesivas (MNE-10) | **Aceptado exclusivamente para R0/S0** (024-E.8, [acta](../MNEMOSYNE-MNE-10-CLOSURE.md)); sustituye parcialmente a ADR-0024 (D9-03 puntos 4, 5, 7 y 8; D9-05) | CM-01 a CM-10, F-01, O-E6-1, O-E6-2, DV-M09-01 |
| [0026](0026-retiro-sintetico-con-codigo.md) | Retiro sintético con código, registro de publicaciones y auditoría conjunta con retiros (MNE-11) | **Aceptado exclusivamente para R0/S0** (024-E.10.8, [acta](../MNEMOSYNE-MNE-11-CLOSURE.md)), con dos publicaciones como máximo por campaña (D11-10); sustituye parcialmente a ADR-0023 §5, ADR-0024 D9-02 y ADR-0025 D10-07 | D-19, PA-22, RB-21, LIM-M10-1, LIM-M10-2 |
| [0027](0027-envio-y-retiro-robustos-con-minimizacion.md) | Envío y retiro robustos con minimización de registros (R-H6-1, R-H6-3, RR-M11-2, RR-M11-3) | **Aceptado exclusivamente para R0/S0** (024-F.27, [acta de cierre de E2](../R1-PREPARATION-E2-CLOSURE.md)), con D-R2; implementado en `work/r1-preparation-e0`, sin integrar en `main`; sustituye parcialmente a ADR-0026 (D11-02 y D11-04), a las decisiones D6-04 y D6-08 de HER-06 y al contenido del entorno de `api` de AC-17 de ADR-0021 | 024-F.1 E1, PP-10, D-19, D-29 |
| [0028](0028-directorio-unificado-empleadores.md) | Directorio Unificado de Empleadores (UED) en HERMES y selector local para MNEMOSYNE (HER-07) | **Aceptado parcialmente, exclusivamente para R0/S0**: D28-01 a D28-06 y D28-11 a D28-14 (con fuentes previamente minimizadas); D28-07 a D28-10 siguen *Propuestas*. El número 0027 lo usa ADR-0027 en la rama de E2, sin integrar | D-32 a D-41, CF-11 a CF-15, DU-01 a DU-08 |
| [0029](0029-modo-h11-prueba-local-fuente-real.md) | Modo H11 para una prueba local del buscador con una fuente P1 real (HER-11) | **Propuesto**, revisión 3 (025-G: alcance nacional progresivo y nombre comercial); modo H11 implementado y probado solo con `SYN`; [autorización única](../HERMES-ADR-0029-ACCEPTANCE.md), sin firmar, solo para el directorio local | HER-11, D-H11-1 a D-H11-4 |
| [0030](0030-catalogo-h11-en-campana-s1-piloto.md) | Catálogo H11 en la campaña S1 del piloto (respuestas sintéticas) y despliegue condicionado al acta de publicación | **Aceptado** (042, ratificación R-02); implementación autorizada en 028 («ADR-0030, deploy gated»); sustituye parcialmente D29-01, D29-03 (d) y D29-10 | Piloto S1, `r0008_h11_selector` |
| [0031](0031-referencia-empresarial-y-catalogo-dpa.md) | Referencia empresarial interna estable (HMAC con clave independiente, fuera de las respuestas) y catálogo territorial DPA 2026 externo en S1 v0.2 | **Aceptado** (042, ratificación R-02); diseño aceptado e implementación autorizada en 029; sustituye parcialmente ADR-0028 D28-07 | Piloto S1, `r0009_organisation_ref` |
| [0032](0032-instrumento-s1-v03-rc1.md) | Instrumento S1 v0.3 de THEMIS RC1: ocupación CIUO 08 por subgrupo, V06a derivada de V05 = Sí, décimos y utilidades, y mapa de píxeles | **Aceptado** (042, ratificación R-02); implementación autorizada en 030; no sustituye ninguno | Piloto S1 (RC1), sin migración |
| [0033](0033-perfil-de-datos-reales-puerta-b.md) | Perfil de datos reales del clúster científico (Puerta B técnica): tres perfiles impuestos por la base, gemelo de verificación y apertura real solo con el acta R1 | **Aceptado** (042, R-01); preparación técnica autorizada en 041; R1 sigue cerrado; sustituye en lo pertinente la regla de base única sintética de ADR-0021, ADR-0022 y ADR-0027 | Puerta B, `r0010_dataset_profile` |
| [0035](0035-apertura-r1-por-el-responsable-y-panel-privado.md) | Apertura de R1 por el responsable (sin segunda persona aprobadora) y panel privado de investigación por túnel SSH, con agregados y exportación auditada | **Aceptado** (053-A, decisión interna del responsable) |
| [0036](0036-microdatos-del-responsable-y-exportacion-cifrada.md) | Microdatos del responsable (vista seudonimizada en el panel) y exportación cifrada por SSH | **Propuesto** (057) |
| [0037](0037-panel-privado-por-secciones-y-script-propio.md) | Panel privado por secciones, con un script propio de mejora progresiva (`script-src 'self'`) y fuentes servidas por el panel | **Propuesto** (058) |
| [0038](0038-vinculacion-organizacional-fuera-de-linea.md) | Vinculación organizacional resuelta fuera de línea por el responsable: rol `research_linkage`, agregados por organización sin filas, consulta individual solo con hoja que la informe, clave nunca en el servidor para resolver | **Propuesto** (060), no implementado |
| [0039](0039-criterios-de-divulgacion-por-organizacion.md) | Criterios de privacidad y divulgación por organización (PIL-13): nivel interno (`k_int = 5`) y de publicación (`k_pub = 10`, tramos, sin cruces, supresión complementaria) | **Propuesto** (060) |
| [0034](0034-observatorio-datos-abiertos.md) | Observatorio laboral experimental con datos oficiales abiertos: dominio C en custodia, exposición según licencia, índice consultado en el servidor y sin puntuación global | **Propuesto** (renumerado de 0033 al integrarlo en 051, por coincidir con el ADR del perfil real); implementación local autorizada en 039; publicación limitada a las fuentes con licencia de difusión (051); no sustituye ninguno | HERMES, `/observatory` (solo local) |

## Plantilla

```markdown
# ADR-NNNN: Título
- **Estado:**
- **Fecha:**
- **Decisores:**
- **Requisitos relacionados:**

## Contexto
## Decisión
## Alternativas consideradas
## Consecuencias
## Validación pendiente
```
