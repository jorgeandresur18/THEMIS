# ADR-0037: Panel privado por secciones, con un script propio de mejora progresiva

- **Estado:** **Propuesto** (058). Implementado y verificado en perfiles desechables, en la rama `work/her-11-sri`. Requiere la aprobación del responsable.
- **Fecha:** 2027-01-01.
- **Complementa:** [ADR-0035](0035-apertura-r1-por-el-responsable-y-panel-privado.md) (panel privado) y [ADR-0036](0036-microdatos-del-responsable-y-exportacion-cifrada.md) (microdatos), sin sustituirlos. Modifica solo la regla de ADR-0035 «formularios sin JavaScript» en lo que se indica abajo.

## Contexto

El panel de 053 a 057 es una sola página larga, sin JavaScript, con la política de contenido `default-src 'none'; style-src 'self'`. Con R1 abierto, el responsable pidió un panel profesional: menú lateral, una sección por tema, gráficos, vista de microdatos con navegación, informe imprimible, y comodidades en el acceso (mostrar la contraseña, indicador de carga) y en el trabajo (tema claro u oscuro, copiar comandos).

Sin ningún script, el botón para mostrar la contraseña, el indicador de carga, la preferencia de tema y la copia al portapapeles no son posibles. Un script en línea o de terceros debilitaría la política de contenido.

## Decisión

1. **Una página por sección**, servida por el propio proceso del panel (`themis.admin`): vista general, participación, resultados, microdatos, laboratorio neutrosófico, calidad de datos, territorio y organizaciones, exportaciones (con el informe imprimible), solicitudes de retiro, respaldos, infraestructura y auditoría.
   - Cada ruta pasa por la misma compuerta: sesión vigente, rol `research_admin` y un evento `research.panel_read` en la auditoría del dominio A. Sin sesión, redirige al acceso.
   - Las reglas estadísticas y las derivaciones siguen siendo las de 056 (`monitor.results`). No se calcula ninguna regla, puntuación ni clasificación nueva.
   - La vista de microdatos sigue limitada a las cuentas de ADR-0036 y responde 404 a cualquier otra.
2. **Un único script propio**, `/admin/static/panel.js`, y las fuentes Outfit (OFL) servidas por el panel:
   - La política pasa a `default-src 'none'; style-src 'self'; script-src 'self'; font-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`. Sin `unsafe-inline`, sin orígenes externos y sin CDN.
   - Los archivos estáticos son una lista cerrada; el panel no abre ninguna ruta tomada de la petición.
   - El script solo guarda el tema y el menú plegado en `localStorage`, muestra u oculta la contraseña (y la vuelve a ocultar antes de enviar), marca el botón de acceso como ocupado, copia el texto de un bloque de comandos y abre el diálogo de impresión.
   - No hace peticiones de red, no lee ni escribe cookies y no crea identificadores.
3. **Mejora progresiva.** Todo funciona sin el script: los formularios, la navegación, el menú plegable (una casilla y CSS), los gráficos (SVG generado en el servidor) y el informe. Los controles que dependen del script aparecen ocultos y el script los muestra.
4. **Controles que no cambian:** el acceso solo por túnel SSH (`127.0.0.1:13270`), el `Origin` estricto, el token CSRF por sesión, las cookies `SameSite=Strict` limitadas a `/admin`, el bloqueo por intentos, `Referrer-Policy: same-origin` (053-C), `Cache-Control: no-store` y la ausencia de registro de accesos.
5. **Informe imprimible** (`/admin/informe`): HTML con diseño A4, solo con agregados suprimidos (§13.2), que el navegador guarda como PDF. No se añade ninguna biblioteca de PDF ni se envía nada a servicios externos.

## Consecuencias

- El panel gana navegación, gráficos y comodidad sin dependencias nuevas, sin migraciones y sin cambiar los permisos de la base.
- Se amplía la superficie del navegador con un script propio de unas 100 líneas, revisable y sin red. Las pruebas comprueban que ninguna página contiene otro script, estilos en línea ni manejadores de eventos en línea.
- La revisión de seguridad del panel debe incluir `panel.js` y la lista de estáticos.
- `up.sh admin-update` reconstruye la imagen y recrea solo el panel cuando el código nuevo no necesita migraciones; en caso contrario, se usa `up.sh update`.
