# THEMIS — Decisión del propietario: repositorio público en GitHub

**Fecha:** 14 de diciembre de 2026 · **Fase:** ATLAS (ATL-02) · **Responsable y autor:** Ing. Jorge Andrés Urgilés.

## Decisión

El responsable de THEMIS autoriza expresamente configurar `origin` con el repositorio oficial <https://github.com/jorgeandresur18/THEMIS> y publicar en él, **con visibilidad pública**, el código fuente, la documentación técnica y el historial completo de desarrollo de la rama `main`.

Esta decisión sustituye, **solo en lo relativo a la visibilidad del repositorio**, la condición «repositorio privado» de D-09 que figura en las ERS v0.5–v0.7 (encabezado y C-21), en el SAD §2.1 y en ATL-02. Las ERS aprobadas no se editan: conservan sus bytes y las huellas registradas en [ATHENA-ERS-v0.7-APPROVAL](ATHENA-ERS-v0.7-APPROVAL.md). La próxima revisión de la ERS deberá incorporar este cambio.

## Lo que no cambia

- **Propiedad intelectual reservada.** Publicar el código no concede licencia de uso, copia, modificación ni distribución. No se añade licencia abierta sin otra autorización expresa.
- Solo datos **sintéticos** hasta la Puerta B. La publicación no habilita recopilación de datos reales, despliegue, servicios externos ni integraciones institucionales.
- Identidad de THEMIS: iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés; no es un sistema oficial del IESS. (Texto actualizado en PROMPT 023-B por decisión del autor sobre la identidad; ver `AGENTS.md` §1.)
- Los secretos permanecen fuera de Git (`.env.dev`, `.env.demo`, `.recovery/`, volúmenes Docker), generados localmente por `scripts/init-local.ps1`.
- CI alojada (ATL-09) y despliegues siguen requiriendo autorización independiente.

## Auditoría previa a la publicación

Revisión del historial completo (34 commits) antes del primer envío: sin claves privadas, tokens, contraseñas literales ni archivos `.env` reales; únicamente `.env.*.example` con valores vacíos. Las contraseñas de prueba se generan en tiempo de ejecución. Las direcciones de correo del contenido son sintéticas (`example.test`). Los metadatos de autoría incluyen la identidad sintética `THEMIS <themis@example.test>` y la cuenta Git del autor, publicada con su consentimiento.
