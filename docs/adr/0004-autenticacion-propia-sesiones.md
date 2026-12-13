# ADR-0004: Autenticación propia, sesiones opacas y registro cerrado

- **Estado:** Aceptado (D-04). La selección concreta de bibliotecas y parámetros está pendiente de verificación técnica en ATLAS.
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-01, RNF-01, RNF-02; ERS §1 (sin datos reales)

## Contexto
El MVP necesita cuentas para aislar expedientes, pero no debe recoger datos personales reales ni depender de proveedores externos. Un registro abierto recogería correos reales.

## Decisión
- Autenticación implementada en la API con **bibliotecas maduras**: argon2id para contraseñas y `secrets` de la biblioteca estándar para tokens.
- **Sesiones opacas** guardadas en PostgreSQL (solo el hash del token), en cookie `HttpOnly` y `SameSite=Lax`; CSRF mediante *double submit* + `Origin`.
- **Registro cerrado:** alta solo mediante invitación de un solo uso, creada con un comando local; no existe endpoint de alta abierta ni de asignación de roles.
- Limitación de intentos en PostgreSQL.
- Detalle en SECURITY §3.

## Alternativas consideradas
- **JWT sin estado:** la revocación es compleja y los tokens acaban accesibles a JavaScript si se almacenan en el cliente. Rechazada.
- **Supabase Auth u otro proveedor OIDC:** dependencia externa (D-03). Diferida.
- **Bibliotecas integrales de usuarios para FastAPI:** se evaluarán en ATLAS; se aceptan si cumplen este diseño sin añadir superficie innecesaria.

## Consecuencias
- (+) Sin terceros; revocación inmediata; sin datos personales reales.
- (−) Responsabilidad de implementar correctamente; se mitiga con pruebas de autorización y CSRF y con revisión de seguridad.
- La apertura del registro es una decisión de la Puerta B.

## Validación pendiente
En ATLAS: elección de biblioteca argon2 y parámetros vigentes recomendados (ADR-0018).
