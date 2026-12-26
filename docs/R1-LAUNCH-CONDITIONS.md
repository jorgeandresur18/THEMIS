# THEMIS: condiciones para R1 (lista única, 033)

**Estado:** vigente desde 033 (26-12-2026). Sustituye como lista de trabajo a [028 §5](PILOT-028-S1.md), [029 §5](PILOT-029-S1.md) y [RC1 §6](PILOT-030-RC1.md), que se conservan como registro histórico. No elimina ninguna salvaguarda: reúne las mismas condiciones sin repetirlas. No añade requisitos nuevos, salvo el grupo F, que se deriva de la decisión del responsable de 033 sobre el ranking.

Ninguna condición de los grupos A a F la puede resolver un agente, salvo la parte técnica del grupo E, una vez tomadas las decisiones. Mientras sigan abiertas, el piloto admite solo respuestas sintéticas.

## 0. Para abrir el piloto sintético en Internet (no es R1)

| # | Condición | Origen |
|---|---|---|
| 0.1 | Elegir el alojamiento y el dominio con USD 0 (B-1; comparación en `deploy/pilot-s1/README.md` §7). No se contrata nada sin autorización expresa | B-1, D-29 |
| 0.2 | Acta de publicación del catálogo H11 (`THEMIS_H11_PUBLICATION_ACT`) con la atribución definitiva (L-1). Sin ella, el catálogo no se sirve a peticiones públicas | 028 §5 A1 |
| 0.3 | En el servidor: validar el `Caddyfile`, fijar el digest de Caddy, HTTPS, `up.sh check`, recuperación completa desde un respaldo y prueba con Caddy real | PIL-08, PIL-12, PIL-17 |

## 1. Bloqueantes de R1

**A. Decisiones del responsable**
1. Aceptación formal de ADR-0030, ADR-0031 y ADR-0032.
2. Decisiones de 027: B-3 (aprobador CP-12 y plazo de retiro), B-4 (parámetros, SBU y cantón), B-5 y B-6 (congelar el texto P-v0.6 o su sucesor). Ratificar B-7 (CIIU), ya aplicada.
3. Autorización de R1 (CP-09) y preregistro (CP-04).

**B. Revisiones externas** (camino crítico)
4. Ética (D-25), con la hoja vigente (P-v0.6).
5. Jurídica (D-26, D-24, CP-18): responsable del tratamiento y canal de derechos; base de licitud; plazos de retiro, conservación y respaldos; transferencia internacional según la ubicación del servidor; código interno de organización vinculado a relatos de irregularidades; uso futuro en indicadores y clasificaciones (grupo F); publicación del catálogo y su licencia.
6. Licencias del INEC para la DPA, la CIUO 08 y la cartografía, o mantener los archivos externos con atribución (PIL-18).

**C. Consentimiento e instrumento**
7. Fase cognitiva CP-10: ocupación, preguntas del IESS, beneficios, código interno, la pregunta local «¿Sigue en ese trabajo?» (PIL-19), la categoría de servicios prestados sin factura acordada y el «No aplica» de los beneficios (PIL-20), lector de pantalla (R-H6-4) y teléfono físico de gama baja (PIL-06).
8. Revisión metodológica de los sinónimos CIUO y de los términos CIIU (PIL-16, PIL-07).
9. Consentimiento final y congelamiento: versiones sin `SYN` del instrumento, el consentimiento, el diccionario y la campaña, con la huella del texto final.
10. PA-16-F, PA-23 y PP-14 sobre la versión congelada.

**D. Privacidad**
11. PIL-13: criterios de divulgación por organización (umbral y supresión), que condicionan también cualquier detalle de ocupación mayor que dos dígitos.
12. PIL-14: custodia, rotación y destrucción de `RESEARCH_FORM_ORG_KEY`, y custodia de `RESEARCH_FORM_CODE_SECRET`.

**E. Perfil de participantes reales y servidor**
13. Perfil de datos reales (Puerta B): base y modo distintos de `themis_research_test` y `synthetic_test`, con su ADR. Hoy el código los rechaza a propósito.
14. Alojamiento de R1 con la ubicación que acepte la revisión jurídica (B-1).
15. MNE-12: purga según D-24 con `research-operate`, rotación de las líneas agregadas a 30 días (P10-10, PIL-09), cuentas nominales (B-07), respaldo cifrado fuera del servidor con su plazo y ensayo de incidentes.
16. Selector: F29-M01 (fijación del selector y su instrumento), F29-M04 y M05; V-04, V-10, V-11 (obligatorio con datos reales) y V-12 a V-14; verificación CIIU de las actividades registradas.
17. En el canal real: CP-05, CP-17 y PA-24; R-E2-3, R-E2-5 y LIM-M10-5.

**F. Indicadores y clasificaciones de organizaciones (decisión del responsable, 033)**
18. El consentimiento P-v0.6 informa del uso futuro. Antes de implementar algo, hace falta una autorización expresa de fase, una revisión nueva de la ERS y un ADR que sustituya, en lo pertinente, a ADR-0028. Hoy lo impiden normas vigentes que un agente no puede editar: ERS v0.8 RB-08, RB-13, RB-19 y RF-24 (fuera del MVP) y ADR-0028. También lo restringen ADR-0031 D31-06 (propuesto), `SECURITY.md` y `DATA-GOVERNANCE.md`.
19. Propuesta metodológica y prototipo con datos ficticios (037): [RANKING-METHODOLOGY-PROPOSAL.md](RANKING-METHODOLOGY-PROPOSAL.md), en la rama `work/ranking-prototype`. Antes de publicar: validación metodológica, ética, jurídica y de privacidad, con los criterios de PIL-13. No bloquea el inicio de la recopilación de R1: el desarrollo se hará en paralelo, sin retrasar el piloto.

## 2. Mejoras posteriores al piloto (no bloquean R1)

| ID | Mejora | Prior. |
|---|---|---|
| PIL-01 | Brotli precomprimido del catálogo (19,2 MB frente a 28,5 MB) | P3 |
| PIL-02 | Formato compacto `UED-SEL v2` | P3 |
| PIL-03 | Búsqueda en un Web Worker | P3 |
| PIL-04 | Caché del catálogo por huella | P3 |
| PIL-05 | Aviso de consumo de datos en la hoja de información | P2 |
| PIL-10, PIL-15 | Actualización de un clúster existente (r0006 → r0007; r0008 → r0009) | P2 |
| — | Mapa: geometría de 2020, sin mapa cantonal de la provincia 14 y sin manejo propio por teclado (la vía accesible es la búsqueda) | P3 |

PIL-11 (favicon) quedó resuelto en 033.
