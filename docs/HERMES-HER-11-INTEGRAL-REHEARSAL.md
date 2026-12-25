# HER-11: ensayo integral mínimo del modo H11 (025-D)

**Fecha:** 25-12-2026. **Base:** `a28f802`, rama `work/her-11-sri`, sin integrar en `main`. **Datos:** exclusivamente sintéticos (ADR-0010). No se descargó ni se procesó el catastro real, ni se contactó al SRI. ADR-0029 sigue *Propuesto* y el acta H11-0, sin firmar.

Se ejecutó una sola vez la cadena del [procedimiento](HERMES-HER-11-H11-RUNBOOK.md), §4.2 a §4.7: P-FMT → minimización → importación → instantánea → verificación → medición → buscador local en Microsoft Edge. No se repitieron otras baterías de pruebas.

## 1. Archivo sintético

ZIP con un único CSV (UTF-8, separador `|`) y la cabecera exacta del diccionario DD-08-2022-V01: 21 columnas y una fila por establecimiento, como el archivo publicado. Lo generó un script desechable fuera del repositorio.

- 36 filas: 24 de 16 organizaciones (tipo «SOCIEDAD SINTETICA») y 12 de personas naturales («PERSONA NATURAL SINTETICA»).
- Identificadores `SYN` + 13 dígitos; nombres con «SINTÉTICA», tildes y «Ñ».
- Estados inventados: activo, suspendido y cerrado.
- Casos estructurales:
  - organizaciones con 2 a 4 establecimientos con la misma CIIU;
  - una organización con dos establecimientos de CIIU distinta;
  - una CIIU no canónica (`4711`).
- Vocabulario sintético habilitado, en la carpeta de trabajo, con `status_values` completos.

Carpeta de trabajo: el directorio temporal del usuario en C:, fuera del repositorio y de las carpetas sincronizadas.

## 2. Resultado de la cadena

| Paso | Resultado (solo agregados) |
|---|---|
| P-FMT (`profile`) | Separador `pipe`, cabecera DD-08-2022-V01, 36 filas, 0 malformadas. `TIPO_CONTRIBUYENTE`: 24 de organizaciones y 12 de personas naturales. `ESTADO_CONTRIBUYENTE`: un valor visible (32) y 2 ocultos (4 filas con frecuencia menor que 10). Máscara CIIU `A9999.99`: 35 filas, 1 oculta. No imprimió nombres, identificadores ni filas |
| Minimización | 12 filas de personas naturales descartadas y 24 de organizaciones escritas, con las 5 columnas del contrato |
| Importación (`build --h11-act`) | `H11-UED-0.1.0`, precedencia `H11-PREC-0.1`. 24 filas leídas, 22 admitidas y 2 rechazadas por `conflicting_duplicate`. Resultado: **15 organizaciones** de 16. Los establecimientos con la misma CIIU se fusionaron (véase H-1) |
| Instantánea | `H11-UED-SEL-0.1.0`: 15 entradas, 4 inactivas, 3950 bytes (1027 comprimidos) |
| Verificación | Correcta con la huella. El modo ordinario la rechaza (`rejected: malformed`). Con `--h11-act` pero sin `THEMIS_H11_ACT`, responde `refused: not_activated` |
| Medición | 10 consultas: 7 con resultados, 3 sin resultados, ninguna con más de 20. Carga y análisis en 1,98 ms; búsqueda p50 0,03 ms, p95 1,6 ms. No imprimió consultas ni nombres |

Huellas SHA-256 (sintéticas):

| Archivo | Huella |
|---|---|
| ZIP | `ded52ffed4b48454a318eb4caa8470e54e8454c496af89ddd4aa822f24836074` |
| Entrega minimizada | `d66daaa2bf1c374f4cc385a0ac91ae3ccd31d464595fb55234c2bbdd8656d798` |
| Versión | `df375fffe24852a841d94c34780fd0ae7f63e7128b59959ce4bce8eb39f7da1b` |
| Instantánea | `346da6776be9a3ac90a0502d10995e9b45499a0006dd6464a2a06f1fae46bdde` |

## 3. Buscador en Microsoft Edge

**Montaje:**
- Edge 159.0.4402.78, sin interfaz (`--headless=new`), con un perfil desechable que se borró al terminar.
- Sin sincronización, extensiones ni red en segundo plano.
- Se controló por CDP con el WebSocket integrado de Node, sin dependencias nuevas.
- Servidor: contenedor `themis-web` existente con la rama compilada dentro, puerto publicado solo en `127.0.0.1:3000` y la carpeta de la instantánea montada en solo lectura (runbook §4.7).

**Resultados:**
- `/research-prototype?variante=H11` muestra el aviso H11 con la atribución provisional y no muestra la pista sintética.
- El flujo llega a Q16 («Pregunta 15 de 15») tras el consentimiento, los dos requisitos, la guía y 14 preguntas.
- **Búsqueda:**
  - «babahoyo» → 1 resultado;
  - «nandu» y «ñandú» → la organización con «ÑANDÚ», es decir, tildes y eñe plegadas;
  - «río» → 1 resultado;
  - la organización con CIIU en conflicto → 0;
  - «persona» → 0, porque las personas naturales se descartaron;
  - «zzz» → 0.
- Al elegir y confirmar, la respuesta muestra solo el tipo («Otro tipo de organización») y la actividad derivada de la CIIU.
- `localStorage`, `sessionStorage` y cookies quedaron vacíos.
- Peticiones de la página: 16, todas a `http://127.0.0.1:3000`. Hubo **0 a otros orígenes** y 1 a `/research-selector-h11/`.
- Único error de consola: `favicon.ico` 404 (preexistente e inocuo).
- Se revisó visualmente una captura de Q16; se guardó fuera del repositorio y no se versiona.

## 4. Aislamiento y ausencia de datos

| Comprobación | Resultado |
|---|---|
| Activación | Sin `THEMIS_H11_ACT`, la CLI rechaza el modo y el verificador ordinario rechaza la instantánea H11 |
| Ruta H11 | 200 por `127.0.0.1` y por `localhost`. **403** con otra cabecera `Host`; **404** con un código ordinario, con un recorrido de rutas (`..%2F…`) y con otro archivo de la carpeta (`vocabulario.json`). La ruta ordinaria `/research-selector/` no sirve la instantánea H11 |
| Red local | El puerto solo escucha en `127.0.0.1`. Desde la dirección IPv4 de la red local no hubo conexión |
| Contenedor web | Solo tenía la carpeta de la instantánea montada en solo lectura y ningún archivo H11 en `public/`. Se detuvo y se eliminó al terminar |
| Contenedores de la CLI | `--network none`, repositorio en solo lectura y eliminados al terminar |
| DEV y DEMO | No se tocaron: ningún otro contenedor estaba en ejecución |
| Registros | La salida de la CLI solo contiene recuentos, códigos y huellas. El registro del contenedor web (44 líneas) no contiene nombres, identificadores, códigos de instantánea ni la ruta de custodia |
| Repositorio | `git status` limpio tras el ensayo, en `a28f802`. `git grep` no encuentra nombres ni identificadores del archivo sintético, y no hay archivos de datos H11 en `apps/`, `scripts/` ni `docs/` |
| Servicios externos | La página no hizo peticiones fuera de `127.0.0.1`, y la CLI se ejecutó sin red. **Límite:** no se inspeccionaron los sockets de salida del contenedor web (la orden falló y el contenedor ya se había eliminado), ni el tráfico propio de Edge fuera de la página, que CDP no muestra a nivel de página |

## 5. Hallazgos

| Id. | Hallazgo | Efecto | Propuesta, sin aplicar |
|---|---|---|---|
| **H-1** | Una organización cuyos establecimientos tienen **CIIU distinta** se rechaza entera (`conflicting_duplicate`): el contrato conserva `CODIGO_CIIU` por fila y la importación exige datos idénticos entre las filas de un mismo RUC | Con el catastro real, en el que es plausible que haya establecimientos con actividades distintas, podrían quedar fuera del buscador muchas organizaciones. El ensayo perdió 1 de 16 | Decidir antes de ejecutar con datos reales. Opciones: tomar la CIIU de un establecimiento definido (por ejemplo, el `001`, lo que exigiría conservar `NUMERO_ESTABLECIMIENTO` en el contrato); dejar V20 sin derivar si hay conflicto; o admitir varias actividades. Cambia el contrato `SRI-RUC-CONTRACT-1` o la regla de fusión y requiere autorización |
| **H-2** | La confirmación del selector dice «Son datos del listado sintético» también en el modo H11 | Texto incorrecto ante un listado real | Texto condicional en el modo H11. Cambio menor en `employer-selector.tsx`, pendiente de autorizar |
| H-3 | La cabecera dice «Prototipo S1», y la primera línea del aviso, «Solo respuestas sintéticas» | Exacto para las respuestas, pero no identifica el modo H11 | Opcional: etiqueta «Prueba local H11» |
| H-4 | Un vocabulario escrito con `Set-Content -Encoding UTF8` de Windows PowerShell 5.1 lleva BOM, y el minimizador responde `vocabulary_unreadable` | Fallo cerrado, sin datos expuestos | Guardar el archivo en UTF-8 sin BOM. Se añadió la nota al procedimiento §4.3 |

## 6. Cómo verificar el cifrado de la carpeta de custodia en CPU-A (sin cambiar la configuración)

Todas las órdenes son de lectura. Ninguna activa, suspende ni modifica el cifrado.

1. **Volumen de la carpeta:**
   - `(Get-Item ‹carpeta›).PSDrive.Name`
   - o bien `Get-Volume -FilePath ‹carpeta›`
2. **Sin privilegios:**
   - orden: `(New-Object -ComObject Shell.Application).NameSpace('‹X›:\').Self.ExtendedProperty('System.Volume.BitLockerProtection')`;
   - hoy devuelve `0` en C: y en D:;
   - la correspondencia exacta de cada código no está documentada oficialmente (pendiente de verificación), así que conviene confirmarla con el paso 3.
3. **Con privilegios de administrador** (PowerShell elevada; solo consulta):
   - `manage-bde -status ‹X›:` debe mostrar «Estado de conversión: Cifrado completo» (*Fully Encrypted*) y «Estado de protección: Protección activada» (*Protection On*);
   - `Get-BitLockerVolume -MountPoint ‹X›:` (el módulo está disponible) debe mostrar `VolumeStatus = FullyEncrypted` y `ProtectionStatus = On`.
4. **Interfaz:** Configuración → Privacidad y seguridad → Cifrado del dispositivo. Solo mirar el estado; no pulsar el interruptor.
5. **Si se elige GnuPG** (opción 2 del procedimiento §3): comprobar que en la carpeta solo hay archivos `.gpg` fuera de la ejecución. `gpg --list-packets ‹archivo›.gpg` muestra la cabecera de cifrado simétrico (puede pedir la frase de paso; cancelar no altera nada).
6. **Sincronización:** confirmar que la carpeta no está bajo `%OneDrive%` ni en las unidades de Google Drive. El minimizador ya rechaza las rutas sincronizadas conocidas (`synchronised_folder`).

Estado comprobado hoy, sin privilegios: los volúmenes C: y D: devuelven `0`. No se ejecutó ninguna orden elevada porque la sesión no tiene privilegios de administrador. **No consta que ningún volumen esté cifrado**; C-1 a C-3 siguen pendientes.

## 7. Pendiente

- Decidir H-1 (contrato o regla de fusión) y H-2.
- Siguen abiertos todos los pendientes del acta H11-0 (M-1, M-2, T-1, T-2, T-4, C-1 a C-3 y L-1), además de la firma del acta y la aceptación del ADR-0029.
- No se autoriza ejecutar con el archivo real.
