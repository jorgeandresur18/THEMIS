# THEMIS: borrador del acta de publicación del catálogo H11 y atribución L-1

> **Sustituido en 042 por el [acta preparada para la firma](H11-PUBLICATION-ACT-042.md).** Este borrador se conserva como registro. Su §1 y su §5.1 describían mal el flujo: el RUC confirmado sí llega al servidor, y el catálogo lo recibe cualquier persona que abra el formulario.

**Estado: BORRADOR PARA REVISIÓN DEL RESPONSABLE. NO APROBADO.** Preparado en 041 (26-12-2026). Mientras el responsable no lo firme y no asigne el código del acta:
- `THEMIS_H11_PUBLICATION_ACT` no se declara;
- `up.sh` se detiene;
- la web sirve la instantánea H11 solo a peticiones de `localhost`.

Las referencias jurídicas están **pendientes de verificación** (D-26).

## 1. Objeto

Autorizar que el servidor del piloto sirva a cada participante, por la ruta `/research-selector-h11/`, la instantánea del directorio de organizaciones fijada en la campaña. Es la que la persona usa en su navegador para buscar a su empleador sin enviar ese dato (ADR-0030; con S1 v0.2 o posterior, solo se envía la referencia interna de ADR-0031).

## 2. Qué se publica

| Elemento | Valor |
|---|---|
| Instantánea | `H11-UED-SEL-1.0.0`, formato `UED-SEL v1` |
| SHA-256 | `a28c224d489c0a2f89fd213f03c44f447f528f245a578cf3232bf735d581e4ee` (anclada en `up.sh`) |
| Contenido | 576 201 organizaciones (sociedades). Por cada una: RUC, razón social, nombre comercial y nombres anteriores cuando existen, provincia, tipo derivado (V18), grupo de actividad (V20) y estado, más las formas normalizadas para la búsqueda. Ninguna persona natural: se descartaron en la minimización ([runbook §5 ter](HERMES-HER-11-H11-RUNBOOK.md)) |
| Origen | Catastro del RUC del SRI, 24 provincias, descargado manualmente el 25-12-2026 de `datosabiertos.gob.ec` |
| Fecha de actualización en la fuente | 07-08-2026 en 22 provincias; 04-08-2025 en Guayas y Pichincha (versión `SRI-2025-08-04_2026-08-07`) |
| Licencia de la fuente | CC BY 4.0 según el metadato PM-08-2022-V01. La ficha web solo dice «Creative Commons Attribution» (L-2) |
| Tamaño | 145,7 MB; unos 29 MB comprimidos por descarga |

## 3. Atribución L-1 (texto propuesto)

**Texto que ya muestra la interfaz** (`H11_ATTRIBUTION`, sin cambios en 041):

> Fuente del listado: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0.

**Texto completo propuesto para L-1**, con la versión que exige CC BY 4.0. Se mostraría en la página de la ayuda o del listado, y el responsable debe aprobarlo:

> Fuente del listado: Servicio de Rentas Internas (SRI), Catastro del Registro Único de Contribuyentes (RUC), datos abiertos publicados en datosabiertos.gob.ec, licencia CC BY 4.0, actualizaciones del 04-08-2025 (Guayas y Pichincha) y del 07-08-2026 (demás provincias). THEMIS seleccionó solo las sociedades y derivó el tipo y el grupo de actividad; el SRI no respalda este uso.

**Por decidir (no se aplica sin aprobación):**
1. ¿Basta el texto corto de la interfaz, o hace falta el texto completo? El texto completo cambia el texto visible y, con él, la huella P-v0.8. Exigiría una versión P-v0.9 y repetir la fase cognitiva sobre ese texto, o bien mostrarlo fuera del texto versionado, en un aviso legal de la portada.
2. ¿Se mantiene la frase «el SRI no respalda este uso»? Recomendación: sí, porque CC BY 4.0 pide no sugerir respaldo del licenciante (pendiente de verificación).
3. Las fechas se actualizan con cada instantánea nueva (runbook §4, actualización mensual).

## 4. Constancias L-2 y L-3 (propuestas)

- **L-2.** Se toma como referencia la licencia del metadato oficial (CC-BY-4.0) frente a la ficha web («Creative Commons Attribution»).
- **L-3.** La licencia regula la reutilización del conjunto. No sustituye a la normativa de protección de datos personales: aunque solo se publican sociedades, la razón social puede contener el nombre de una persona (pendiente de verificación, D-26).

## 5. Condiciones de la publicación

1. Solo se sirve a participantes de una campaña S1 abierta y fijada a esta instantánea.
2. Se sirve sin caché pública ni indexación (`no-store`, `noindex, nofollow`) y sin registros de acceso (verificado en 028 y 040).
3. No hay descarga masiva aparte, ni API de consulta, ni copia en otros servicios.
4. Se retira al cerrar el piloto y se destruye según D-24, con constancia por huellas.
5. Con datos reales (R1), además, la revisión jurídica (D-26 y CP-18) confirma la publicación y su licencia.

## 6. Firma

| Campo | Valor |
|---|---|
| Código del acta (formato `^[A-Z0-9][A-Z0-9.-]{1,31}$`) | ‹por asignar, por ejemplo `H11-PUB-041`› |
| Texto de atribución aprobado | ‹corto o completo› |
| Fecha y firma del responsable | ‹pendiente› |

Una vez firmada: `export THEMIS_H11_PUBLICATION_ACT=<código>` en el servidor antes de `up.sh up`. Se registra en un evento de la memoria con su huella.
