# ADR-0002: Separación web/API con proxy en el mismo origen

- **Estado:** Aceptado (PROMPT 004); verificación de integración en ATLAS.
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-01, RNF-01, RNF-02; ADR-0004

## Contexto
La interfaz (Next.js) y la API (FastAPI) son procesos distintos. Las cookies de sesión deben ser de primera parte, `SameSite=Lax`, sin CORS.

## Decisión
- Next.js reescribe `/api/*` hacia la API, de modo que el navegador ve un único origen.
- Next.js **no** accede a la base de datos ni contiene lógica de dominio. Puede renderizar en el servidor páginas públicas (landing, directorio) llamando a la API.
- No se usan Server Actions con acceso a datos.
- Publicar solo web en loopback; API y BD sin puertos de host. Validar `Host` y `Origin` contra configuración del perfil. El proxy controla las cabeceras que reenvía y respeta `Cache-Control: no-store`; no hay caché SSR de rutas privadas.

## Alternativas consideradas
- **CORS con dominios distintos:** complica cookies y CSRF. Rechazada.
- **BFF con lógica en Next.js:** duplica reglas de autorización. Rechazada.
- **Servir la web estática desde FastAPI:** pierde SSR y el tooling de Next.js indicado por la ERS. Rechazada.

## Consecuencias
- (+) Cookies simples y seguras; un único punto de autorización (la API).
- (−) Un salto de red adicional en SSR; irrelevante a esta escala.

## Validación pendiente
En ATLAS comprobar restricción de puertos y preservación de cabeceras, redirecciones y `no-store` con solicitudes de humo. En DIKE, verificar cookies, CSRF y ausencia de caché cruzada con dos cuentas.
