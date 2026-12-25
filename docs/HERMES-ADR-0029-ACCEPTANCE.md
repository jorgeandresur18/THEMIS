# Autorización única de HER-11: aceptación de ADR-0029 e incorporación del directorio del SRI

> **025-H · 2026-12-25: aceptada por el responsable.** El responsable acepta el alcance de ADR-0029 revisión 3 para la prueba local de HER-11. Autoriza la excepción limitada a la Puerta B para el directorio empresarial (A-1), la incorporación progresiva de las provincias empezando por Los Ríos (A-2) y la custodia proporcional (A-5). Encarga completar esta acta y ejecutar el procedimiento. Precisa A-4 (véase el §5). El texto de abajo es el preparado en 025-G; prevalecen las decisiones del §5. R1 y la recopilación de respuestas reales siguen deshabilitados.

**025-G · 2026-12-25 · Alcance: el directorio empresarial local de HER-11. No es R1.** Sustituye la versión sin firmar de 025-F, que sigue en el historial de Git, y reúne en una sola solicitud todas las decisiones pendientes del acta H11-0 y de los incrementos 025-A a 025-G.

Esta autorización la prepara un agente de programación por encargo del responsable. **No tiene efecto hasta que el responsable la firme en el §5.** Mientras tanto, ADR-0029 sigue *Propuesto* y no se descarga ni se importa ningún archivo real.

## 1. Lo que se acepta al firmar

- **ADR-0029, revisión 3** (D29-01 a D29-11), con:
  - el alcance ampliado en 025-G: primero Los Ríos para validar y después las 24 provincias;
  - el contrato `SRI-RUC-CONTRACT-2`, que añade el nombre comercial;
  - la consolidación por RUC (D29-11), que incluye la actividad y el nombre comercial.
- **La custodia proporcional** del [procedimiento §2](HERMES-HER-11-H11-RUNBOOK.md):
  - carpeta local no sincronizada, con acceso solo para el usuario;
  - los originales se borran tras la minimización;
  - los derivados contienen solo organizaciones y se borran al sustituirlos o al cerrar HER-11.

  Sustituye la exigencia de cifrar el disco (C-2 del acta H11-0), por decisión del responsable en 025-G.
- **El procedimiento único** de incorporación y actualización del directorio ([procedimiento](HERMES-HER-11-H11-RUNBOOK.md) §3 y §4).

## 2. Decisiones pendientes

### Bloqueantes: se resuelven al firmar

| Id. | Decisión | Opción preparada |
|---|---|---|
| A-1 (T-1) | Excepción acotada a la Puerta B para el directorio de organizaciones | Solo organizaciones, sin personas naturales ni participantes, sin publicación, en CPU-A. Caduca al cerrar HER-11. La Puerta B **no** se abre |
| A-2 (T-2, T-7) | Descarga manual | El responsable descarga Los Ríos. Si se cumplen los criterios del procedimiento §4.1, descarga las demás provincias, todas o por grupos. Mientras HER-11 siga abierto, se actualiza mensualmente con el mismo procedimiento |
| A-3 (T-4) | Finalidad y riesgo | La finalidad es un buscador local de empresas para la prueba técnica del selector. Se aplazan a R1 la revisión jurídica (D-26) y la compatibilidad de la finalidad (40-6) |
| A-4 (M-1, M-2) | Cómo se acreditan los valores de tipo y estado | Siempre se parte de las etiquetas que muestre P-FMT en el archivo real. Su correspondencia se acredita por una de estas vías: **(a)** respuesta escrita del SRI; **(b)** etiquetas que se describen a sí mismas («PERSONAS NATURALES», «SOCIEDADES»…) cotejadas con el antecedente oficial del adendum SRI–IESS de 2007 (p. 3). Una etiqueta dudosa no se asigna, el minimizador aborta y no se continúa. Nunca se clasifica por los dígitos del RUC |
| A-5 (C-1, C-3, C-4) | Custodia | `D:\H11-CUSTODIA` con acceso solo para el usuario. Originales borrados tras la minimización; derivados borrados al sustituirlos o al cerrar HER-11. Evidencia: solo recuentos, huellas, tamaños, tiempos y memoria |
| A-6 (L-1 a L-3) | Atribución | «Fuente: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0, versión del ‹fecha›». Se toma el metadato como referencia de la licencia, y la licencia no sustituye a la protección de datos |
| A-7 | Identificador del acta | `‹ID›`, que se usa en `--h11-act` y `THEMIS_H11_ACT` |

### No bloqueantes: mejoras opcionales

- Cifrado adicional de los derivados con GnuPG si se conservan más tiempo.
- Prueba en un teléfono físico. Exige abrir el puerto a la red local; no se propone. La emulación de Edge cubre la disposición.
- Un formato de instantánea más compacto. Solo hace falta si el catálogo nacional real supera los 160 MiB (procedimiento §5).
- Confirmar formalmente T-6: la lectura de fichas de 025-A cabe en AGENTS.md §4.6.
- Comprobar el cifrado del volumen (`manage-bde -status`, como administrador). Es informativo; ya no es una condición.

### Ya resueltos (025-B a 025-G)

- **M-5:** el minimizador.
- **T-3** (aceptación del ADR): queda resuelto con esta autorización.
- **T-5:** la implementación del modo H11.
- **H-1 a H-3.**
- **Aislamiento de red:** red interna y reenviador en `127.0.0.1`.
- **Archivos grandes y varias provincias.**
- **Nombre comercial.**

M-3, M-4 y M-6 los resuelve el propio P-FMT y la minimización.

## 3. Directorio local frente a R1

| | Directorio local HER-11 (esta autorización) | R1 (no autorizado) |
|---|---|---|
| Finalidad | Buscar empresas reales en el selector, en local | Recoger respuestas de personas |
| Datos | Organizaciones del catastro del RUC, con 6 columnas y sin personas naturales | Respuestas de participantes |
| Dónde | Solo CPU-A, en bucle local, sin salida a la red | Entorno de campaña |
| Persistencia | Archivos en custodia; ninguna base | Base científica y del directorio (`0012`, `r0006`) |
| Puerta B | Cerrada, con la excepción acotada A-1 | Requiere abrirla |
| Revisión jurídica (D-26) y 40-6 | Aplazadas (A-3) | Obligatorias antes de empezar |
| Separación | La instantánea H11 no es válida para ninguna campaña; el selector ordinario solo admite `SYN-UED-SEL` | Exige un ADR nuevo (D29-10) |
| Otros requisitos | Los de esta autorización | Los del acta H11-0 §4: V-04, V-06, V-07, V-11, UX-05, CP-10, accesibilidad, solicitud al SRI, P2/P3 |

Firmar **no** autoriza R1, participantes reales, publicación de resultados científicos, DEV, DEMO, la integración en `main` ni otras fuentes.

## 4. Qué queda autorizado tras firmar

1. Ejecutar el procedimiento §3 con el ZIP de Los Ríos.
2. Si se cumplen los criterios del §4.1, ejecutarlo con las provincias restantes, todas o por grupos, en una sola minimización.
3. Mientras HER-11 siga abierto, actualizar el directorio mensualmente con el mismo procedimiento.
4. El agente solo trabaja con los agregados que el responsable le comunique. Nunca recibe ni registra nombres, RUC ni filas.

## 5. Firma

Responsable: Ing. Jorge Andrés Urgilés. **Aceptada** el 2026-12-25 (025-H), por instrucción expresa en la sesión de trabajo. El agente completa los campos por encargo.

- **A-1, A-2 y A-5:** autorizadas expresamente.
- **A-3:** incluida en la aceptación del alcance y del acta consolidada. Finalidad: buscador local de empresas; la revisión jurídica (D-26) y 40-6 se aplazan a R1.
- **A-4, precisada por el responsable:** el documento de 2007 **no acredita por sí solo** el formato vigente. Regla aplicable:
  - las clasificaciones se verifican en el archivo vigente (P-FMT) antes de importar;
  - una etiqueta solo se asigna si su significado es inequívoco en el propio archivo, cotejado con la documentación oficial disponible (diccionario DD-08-2022-V01 y, como antecedente, el adendum de 2007);
  - ante una clasificación ambigua, sin respaldo suficiente u oculta por baja frecuencia, **se detiene el procesamiento** y se consulta al responsable;
  - nunca se clasifica por los dígitos del RUC.
- **A-6, texto:** «Fuente: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0, versión del ‹fecha de la ficha›». La fecha se completa con la de la versión descargada.
- **A-7, identificador:** `H11-025H`.
