# THEMIS — Cierre técnico de HER-06 para R0/S0

**024-E.3 · 2026-12-19 · CASA.** El Ing. Jorge Andrés Urgilés autorizó el **cierre técnico de HER-06 exclusivamente para R0/S0**, previa corrección y verificación independiente de V-06 y V-08. Base normativa:
- [ERS v0.8](THEMIS-ERS-v0.8.md);
- [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) con las sustituciones de [ADR-0022](adr/0022-armonizacion-contadores-admision.md);
- las condiciones que el [cierre de HER-04](HERMES-HER-04-CLOSURE.md) trasladó a HER-06.

El detalle técnico, las decisiones D6-01 a D6-08 y la evidencia de cada ronda están en el [registro de implementación](HERMES-HER-06-IMPLEMENTATION.md). Esta acta registra las decisiones del responsable y prevalece sobre los rótulos «sin cierre» de ese registro.

## 1. Declaraciones

1. **PA-16 queda sin acreditar.**
2. **El instrumento no está congelado para R1.**
3. **R1 no está autorizado**, tampoco la recopilación de datos reales. Las Puertas B y B-R siguen cerradas.

RF-42 sigue parcial. Todo usa datos SINTÉTICOS (`SYN`) en perfiles desechables locales. No hay migraciones nuevas ni cambios en DEV o DEMO.

## 2. Alcance cerrado

**Canal A del formulario S0 (RF-32, prototipo R0):**
- **Web:** `/research` envía por el proxy same-origin `api/v1/[...segments]`.
- **API:** `themis.research.admission` (configuración, servicio, rutas y ensamblado) llega al almacenamiento científico de HER-04 con la credencial única `research_app`.
- **Activación:** solo con `RESEARCH_FORM_MODE=synthetic_test` y una campaña `SYN-CAMP-*` abierta.

**Condiciones trasladadas de HER-04, acreditadas para R0/S0:** AC-17, AC-18 (aplicación), la prueba negativa 9 y la separación de esquemas OpenAPI.

## 3. Verificación independiente

La hizo una sesión que no participó en la implementación, en proyectos desechables propios. DEV, DEMO y las evidencias anteriores quedaron intactos, con el inventario Docker igual antes y después.

| Ronda | Base | Resultado |
|---|---|---|
| 024-E.2, ronda 1 | `ca5ebe0` | **NO APROBADO** por V-01 (arneses de HER-04 y HER-05) y V-02 (contrato en la imagen de Python 3.13). Se confirmaron, entre otros: PostgreSQL 17.12, arnés 22/22 y 12/12, Edge con un resultado incierto real, ΣCNT-06 = 52 = filas = huellas K02, credenciales, AC-18 y desactivación |
| 024-E.2, ronda 2 | `3ad9a9a` | **APROBADO CON OBSERVACIONES.** V-01 y V-02 resueltos sin solución provisional: `integration` 5/5, `extended` 55/55, `batches` 24/24, `check_gate` T01–T15, `check_history` PRH-0 a PRH-7 y `pytest` 128 en la imagen |
| 024-E.3, ronda 3 (focalizada) | `b49dc3a`, imágenes construidas desde un *worktree* limpio | **APROBADO CON OBSERVACIONES; V-06 y V-08 RESUELTOS.** Diff mínimo, sin cambios en el instrumento, el esquema ni el contrato. **V-06 en Edge:** 2 y 3 clics síncronos dan +1 fila y 1 POST; tras un resultado incierto real, dos clics en «Reintentar» dan un único reintento con la misma K02. **V-08 en PostgreSQL 17.12** con la credencial `research_app`: si falla el desglose, CNT-01 y CNT-01c no cambian; una apertura normal suma 1 a cada uno; al final, CNT-01 = 14 = ΣCNT-01c. `pytest` 132 en la imagen, Ruff, formato y mypy sin errores; web 40/40, lint y tipos; Finish 12/12; inventario igual |

## 4. Correcciones previas al cierre (024-E.3)

| Id | Corrección |
|---|---|
| V-06 | `submission-gate.ts` fija la K02 de forma síncrona y deja pasar un único envío en vuelo; el reintento reutiliza la misma K02. Dos activaciones simultáneas producen un solo envío |
| V-08 | `PostgresSubmissionStorage.record_opening` registra CNT-01 y CNT-01c en una sola transacción; si el desglose falla, se revierten los dos. Sin cambios de esquema |

## 5. Decisiones del responsable (024-E.3)

| Decisión | Alcance |
|---|---|
| Aceptación de D6-01 a D6-08 | Exclusivamente R0/S0 |
| Incorporación de la identidad visual publicada, la fuente Outfit con su licencia OFL y los cambios de portada (V-07). Fin de la etapa de diseño visual | Repositorio |
| V-03, V-04 y V-05 aceptados como riesgos residuales | Exclusivamente R0/S0; **resolución obligatoria antes de R1** (R-H6-1 a R-H6-3 en [RISK-REGISTER](RISK-REGISTER.md)) |
| Comprobaciones pendientes de accesibilidad, privacidad y consentimiento | Registradas como R-H6-4; antes de R1 |
| Cambios locales no identificados en `apps/web/app/module-sigils.*` | Se conservan en el árbol de trabajo, fuera del cierre, hasta determinar su procedencia |
| Integración de `work/her-06-r0` en `main` | Por avance rápido, tras el commit de esta acta |
| Inicio de MNE-09 | Autorizado tras el cierre, en el alcance del BACKLOG y la metodología aprobada |

## 6. Pendientes fuera del cierre

- **Antes de R1:** R-H6-1 a R-H6-4, CP-15, CP-17, PP-10, D-24 y D-19, y la aprobación jurídica y ética del texto de consentimiento.
- **Observaciones de la ronda 3:**
  - O-R3-1: liberar el bloqueo de envío en un `finally`.
  - O-R3-2: la base acepta un canal con formato válido pero inexistente (`CH-99`) cuando se llama directamente con `research_app`. Es previo a HER-06, no afecta al canal A (la API solo envía CH-01) y encaja en el riesgo aceptado de que `research_app` puede inflar contadores.
- **Mejoras C-01 a C-09** del revisor: ver el [registro §5](HERMES-HER-06-IMPLEMENTATION.md#5-verificación-independiente-024-e2-y-correcciones).
- **Sin ejecutar en el cierre:** `check_archive.ps1`, porque HER-06 no toca el almacenamiento ni las migraciones. La restauración la cubren PRH-2, PRH-5 y PRH-6.
- **Sin autorizar:** MNE-11.

## 7. Integridad

El cierre integra en `main` la rama `work/her-06-r0`. La base verificada en la ronda 3 es `b49dc3a`; el commit de cierre solo añade documentación de estado. Esa documentación (esta acta, `AGENTS.md`, BACKLOG, matriz, plan de pruebas, seguridad y riesgos) se redactó mientras corría la ronda 3 y solo se confirmó después de su dictamen favorable. Los cambios locales de `module-sigils.*` no forman parte de ningún commit.
