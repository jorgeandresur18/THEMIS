# Acta de aceptación de ADR-0029 para la prueba local de HER-11 (preparada, sin firmar)

**025-F · 2026-12-25 · Alcance: solo la prueba local del buscador de HER-11. No es R1.**

Esta acta la prepara un agente de programación por encargo del responsable. **No tiene efecto hasta que el responsable la firme en el §6.** Mientras tanto, ADR-0029 sigue *Propuesto* y no se autoriza descargar ni importar el archivo real.

## 1. Lo que acepta el responsable al firmar

- El [ADR-0029](adr/0029-modo-h11-prueba-local-fuente-real.md), revisión 2 (D29-01 a D29-11), solo para el alcance de D29-01: una provincia, P1, el buscador en el equipo del responsable, sin campaña, sin base científica ni del directorio, sin participantes y sin publicación.
- Las correcciones H-1, H-2 y H-3, verificadas en 025-E y aceptadas en 025-F. H-1 queda incorporada como D29-11 (consolidación por RUC).
- La conclusión de la preparación técnica sintética (025-A a 025-E): contrato, minimizador, modo H11, ensayo integral, ajuste final y procedimiento.

## 2. Estado de los pendientes del acta H11-0

| Id. | Estado tras 025-F | Quién lo cierra |
|---|---|---|
| M-5 | Minimizador implementado (025-B) y aceptado técnicamente para pruebas sintéticas (025-C) | Cerrado; se confirma al firmar |
| T-3 | Aceptación de ADR-0029 | Esta acta |
| T-5 | Implementación del modo H11, autorizada y hecha (025-C) | Cerrado |
| M-1 ✱, M-2 | **Abiertos.** No hay respaldo oficial de los valores de tipo y estado | Responsable (§4, paso 2) |
| C-1 ✱, C-2 ✱, C-3 ✱ | **Abiertos.** Hoy ningún volumen de CPU-A consta cifrado | Responsable (§4, pasos 1 y 3) |
| L-1 a L-3 | **Abiertos.** Atribución provisional en la página | Responsable (§4, paso 4) |
| T-1 ✱, T-2 ✱, T-4 ✱, T-6, T-7 | **Abiertos.** Son decisiones expresas | Responsable (§5) |
| M-3, M-4, M-6 | Los resuelve la propia prueba: P-FMT informa del formato y de la CIIU, y la minimización mide el tamaño | Prueba |

## 3. Prueba local del directorio frente a R1

| | Prueba local HER-11 (esta acta) | R1 (no autorizado) |
|---|---|---|
| Finalidad | Medir el buscador con el catastro real de una provincia | Recoger respuestas de personas |
| Datos | Organizaciones de Los Ríos, sin personas naturales y con 5 columnas | Respuestas de participantes y el directorio en una campaña |
| Dónde | Solo CPU-A, en bucle local, sin red de salida y con custodia cifrada | Entorno de campaña |
| Persistencia | Ninguna base: archivos en custodia, borrados según C-3 | Base científica y base del directorio (`0012`, `r0006`) |
| Puerta B | **No se abre.** Excepción acotada (T-1) que caduca al cerrar HER-11 | Requiere abrirla |
| Revisión jurídica (D-26) y 40-6 | Aplazadas a R1 por decisión expresa (T-4) | Obligatorias antes de empezar |
| Modo H11 | Vigente solo hasta cerrar HER-11 (D29-10) | Exige un ADR nuevo |
| Requisitos previos | Los del §2 y el §5 | Además, los del acta H11-0 §4: V-04, V-06, V-07, V-11, UX-05, CP-10, accesibilidad, solicitud al SRI, P2/P3 |

Firmar esta acta **no** autoriza R1, datos de personas, campañas, DEV, DEMO, la integración en `main` ni otra provincia o fuente.

## 4. Condiciones que completa el responsable en CPU-A

Las órdenes exactas están en el [procedimiento](HERMES-HER-11-H11-RUNBOOK.md) (§3, §4) y en el [ensayo](HERMES-HER-11-INTEGRAL-REHEARSAL.md) (§6). Ningún paso de este apartado descarga el archivo.

1. **Cifrado (C-2), primero solo consulta.** En una PowerShell **como administrador**:
   - `manage-bde -status`
   - `Get-BitLockerVolume`

   Anote el volumen, el estado de conversión y el estado de protección. Si C: no está «Cifrado completo / Protección activada», decida una de estas opciones:
   - activar el cifrado del dispositivo de Windows (Configuración → Privacidad y seguridad → Cifrado del dispositivo), guardar la clave de recuperación y repetir la consulta;
   - GnuPG simétrico;
   - VeraCrypt, que requiere instalarlo.

   La activación es un cambio de configuración que solo hace el responsable.
2. **Vocabulario oficial (M-1, M-2).** Obtenga por escrito del SRI (buzón publicado en la ficha) u otra fuente oficial los valores exactos de `TIPO_CONTRIBUYENTE` y `ESTADO_CONTRIBUYENTE`. Guarde el respaldo fuera del repositorio y anote su referencia; no se versiona.

   *Alternativa que exige decisión expresa:* modificar M-1 para permitir la descarga bajo custodia y usar P-FMT, que solo muestra etiquetas frecuentes y recuentos, para observar los valores y cotejarlos con un documento oficial. Sin esa decisión, M-1 sigue impidiendo la descarga.
3. **Custodia (C-1, C-3).**
   - Cree la carpeta en un volumen cifrado según el paso 1, fuera del repositorio, de OneDrive y de G: a J:. Por ejemplo, `C:\H11-CUSTODIA`, si C: queda cifrado.
   - Compruebe el volumen con `Get-Volume -FilePath C:\H11-CUSTODIA`.
   - Fije el plazo de borrado; se propone el cierre de HER-11 o 30 días desde la descarga, lo que ocurra antes.
4. **Atribución (L-1 a L-3).** Fije el texto final, que debe incluir la versión y la fecha del archivo. Acepte el metadato «CC-BY-4.0» como referencia y la nota de que la licencia no sustituye a la protección de datos.
5. **Vocabulario habilitado.** Copie `scripts/h11/sri_ruc_vocabulary.json` a la carpeta de custodia y complételo solo con los valores del paso 2 (`enabled: true`, `status_values` completos y `reference` al respaldo). Guárdelo en UTF-8 sin BOM.
6. **Firma** de esta acta (§6), con las decisiones del §5.

## 5. Autorización del tratamiento limitado del archivo de Los Ríos

El responsable marca y completa cada línea al firmar:

- [ ] **T-7:** la provincia definitiva es Los Ríos.
- [ ] **T-1:** se concede una excepción acotada a la Puerta B para esta prueba, que no la abre y caduca al cerrar HER-11.
- [ ] **T-4:** la finalidad es una prueba técnica del buscador. Se aplazan expresamente a R1 la revisión jurídica (D-26) y la compatibilidad de la finalidad (40-6).
- [ ] **T-6:** la lectura de fichas y metadatos de 025-A cabe en AGENTS.md §4.6.
- [ ] **C-1, C-2 y C-3:** carpeta ‹ruta›; volumen ‹letra› con cifrado verificado ‹método y fecha›; borrado ‹plazo›.
- [ ] **M-1 y M-2:** respaldo oficial ‹referencia›.
- [ ] **L-1:** texto de atribución ‹texto›.
- [ ] **T-2:** el responsable descargará a mano, una sola vez, `SRI_RUC_Los_Rios.zip` desde la ficha oficial, y registrará la fecha, la URL y el SHA-256 en un evento o anexo sin datos.
- [ ] **Identificador del acta** para `--h11-act` y `THEMIS_H11_ACT`: ‹ID› (mayúsculas, dígitos, `.` y `-`).

Con todas las casillas marcadas, queda autorizado ejecutar **una vez** los pasos 4.1 a 4.8 del procedimiento con ese archivo. Solo se conservan como evidencia huellas, recuentos, tamaños y tiempos (C-4, D29-09).

## 6. Firma

Responsable: Ing. Jorge Andrés Urgilés — **pendiente**. Fecha: ‹pendiente›.

Huella de ADR-0029 (revisión 2) al preparar esta acta: véase el commit de 025-F en `work/her-11-sri`.
