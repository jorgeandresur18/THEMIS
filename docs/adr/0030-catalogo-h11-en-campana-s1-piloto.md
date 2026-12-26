# ADR-0030: Catálogo H11 en la campaña S1 del piloto (sintético) y despliegue condicionado

- **Estado:** Aceptado (042, 26-12-2026). El responsable ratificó (R-02) las decisiones que autorizó en la solicitud 028: «ADR-0030, deploy gated». Las cuestiones sustantivas que siguen abiertas están en [R1-RESOLUTION-042 §1.2](../R1-RESOLUTION-042.md); esta ratificación no las aprueba.
- **Fecha:** 2026-12-25.
- **Sustituye parcialmente:**
  - **ADR-0029 D29-01:** exclusión de la campaña, la base científica y el despliegue;
  - **ADR-0029 D29-03 (d):** solo bucle local;
  - **ADR-0029 D29-10:** su uso fuera de HER-11.
- **Se mantienen:** el resto de ADR-0029, ADR-0021, ADR-0027 y ADR-0028.

## Contexto

El responsable ordenó finalizar el piloto S1 con el buscador nacional de organizaciones reales (`H11-UED-SEL-1.0.0`: 576 201 organizaciones, sin personas naturales; huella `a28c224d…e4ee`), sobre la API, PostgreSQL y el formulario existentes, y dejarlo desplegable sin habilitar la recopilación real.

ADR-0029 lo impedía: una instantánea H11 no podía fijarse en una campaña (el CHECK de r0006 solo admitía `SYN-UED-SEL`) ni servirse fuera de `127.0.0.1`.

## Decisión

| Id | Decisión |
|---|---|
| D30-01 | **Campaña S1 con el catálogo real, respuestas sintéticas.** La migración `r0008_h11_selector` amplía el CHECK de `admission.campaign_selectors` a `^(SYN\|H11)-UED-SEL-…`. La tabla sigue siendo inmutable y guarda solo el código, el formato y el SHA-256, nunca el contenido. Las campañas, las versiones y los códigos siguen siendo `SYN` (`dataset_kind = 'synthetic'`). El perfil sigue siendo el sintético (`RESEARCH_FORM_MODE=synthetic_test`, `themis_research_test`). Nada de esto habilita R1 |
| D30-02 | **Apertura solo con el acta.** `open_form_campaign.py` acepta un código H11 solo con `RESEARCH_FORM_H11_ACT`. Lee el archivo de la carpeta de custodia, montada en solo lectura (`/research/selector-h11`) y fuera del repositorio. Calcula la huella por bloques y lee el formato del final del archivo, sin cargar el documento completo |
| D30-03 | **D29-03 (f) se conserva.** El web que contiene la instantánea queda solo en la red interna; un reenviador TCP de solo lectura es el único con puerto (`scripts/research/compose.h11-web.yaml`) |
| D30-04 | **Publicación condicionada.** Detrás del proxy, el `Host` llega reescrito a `127.0.0.1`, así que el bucle local deja de proteger. El proxy marca cada petición pública con `X-Themis-Public: 1`, y el web solo sirve la instantánea si además existe `THEMIS_H11_PUBLICATION_ACT`. Esa variable **no se define** mientras la publicación del catálogo no esté autorizada, y `deploy/pilot-s1/up.sh` se detiene sin ella |
| D30-05 | **Hoja de información S1 específica.** La fuente sustituye su marcador según la instantánea fijada: Catastro RUC del SRI, datos abiertos, o listado sintético. Se añade el aviso de consumo de datos (unos 29 MB), y la atribución se muestra en Q16. Es la versión de texto **P-v0.2**, con huella registrada |
| D30-06 | **Caducidad.** Vale para el piloto sintético R0/S0. Usar el catálogo en R1, con participantes reales, exige las condiciones de `docs/PILOT-028-S1.md` §5 y un acta de publicación |

## Consecuencias

- **El piloto S1 es desplegable con empresas reales**, sin recopilación real: las respuestas siguen siendo sintéticas y el perfil se rechaza para datos reales.
- **Riesgos residuales:**
  - el catálogo publicado puede descargarse completo por cualquiera; es público por origen (datos abiertos del SRI), pero su publicación por THEMIS exige el acta;
  - la atribución definitiva sigue pendiente (L-1);
  - siguen abiertos V-04, V-10 a V-14 y F29-M01, M04 y M05.
- **Alternativa descartada:** copiar el catálogo en `public/`, porque lo versionaría y lo serviría sin control.
