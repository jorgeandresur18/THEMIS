import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { Metadata } from "next";
import Link from "next/link";
import { dpaCatalogFile, h11Published, repositoryRoot } from "../../lib/h11-snapshot";
import { isPublicPilot } from "../../lib/public-profile";
import { parseDpaUnits, type Unit } from "../research-prototype/catalog";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import { PrototypeForm } from "../research-prototype/form";
import {
  CONSENT_VERSION, DPA_CATALOG_SHA256, DPA_CATALOG_VERSION, S1_V04_INSTRUMENT_VERSION, TEXT_VERSION,
} from "../research-prototype/instrument";
import styles from "../research-prototype/prototype.module.css";
import { PILOT_NOTICE } from "../research-prototype/pilot-sheet";

export const metadata: Metadata = {
  title: "THEMIS — Cuestionario sobre condiciones de trabajo",
  robots: { index: false, follow: false },
  referrer: "no-referrer",
};

// Canal A (HER-06, R0/S0). Sin cookies, cuentas ni scripts externos. Solo perfiles desechables
// con datos sintéticos: R1 y la recopilación real no están autorizados.
export const dynamic = "force-dynamic";

/**
 * 029 (ADR-0031): unidades del catálogo DPA 2026 para S1 v0.2, leídas de la carpeta de custodia y
 * comprobadas por su huella anclada. Ante cualquier fallo, ninguna: S1 v0.2 no se presenta.
 */
function territorialUnits(): readonly Unit[] | undefined {
  const repository = repositoryRoot(process.cwd(), (dir) => existsSync(join(dir, "AGENTS.md")));
  const file = dpaCatalogFile(process.env, `${DPA_CATALOG_VERSION}.json`, repository);
  if (file === null) return undefined;
  try {
    const bytes = readFileSync(file);
    if (createHash("sha256").update(bytes).digest("hex") !== DPA_CATALOG_SHA256) return undefined;
    return parseDpaUnits(bytes.toString("utf8"), DPA_CATALOG_VERSION) ?? undefined;
  } catch {
    return undefined;
  }
}

export default function ResearchPage() {
  const pilot = isPublicPilot(process.env);
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al cuestionario</a>
      <ThemisHeader context="Cuestionario" section="investigacion" />
      {pilot ? (
        // 050: un único aviso breve del piloto; el detalle está en la hoja del piloto (pilot-sheet.ts).
        <div className={styles.demoStrip} role="note" aria-label={PILOT_NOTICE.title}>
          <div className={styles.demoStripInner}>
            <strong>{PILOT_NOTICE.title}.</strong>
            <span>{PILOT_NOTICE.text}</span>
          </div>
        </div>
      ) : (
        <div className={styles.demoStrip} role="note" aria-label="Entorno de pruebas sintéticas">
          <div className={styles.demoStripInner}>
            <strong>Entorno local de pruebas. Respuestas sintéticas de prueba.</strong>
            <span>El estudio todavía no recoge respuestas reales: <strong>no responda con su experiencia laboral real, use datos inventados.</strong></span>
          </div>
        </div>
      )}
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <div className={styles.intro}>
          <h1 className={styles.title}>Cuestionario sobre condiciones de trabajo</h1>
        </div>
        <PrototypeForm live territorial={territorialUnits()} pilot={pilot} h11Published={h11Published(process.env)} />
        {pilot ? (
          <p className={styles.aboutLine}>
            Listas oficiales: organizaciones del Catastro RUC del SRI; territorio, actividades y ocupaciones
            del INEC. <Link href="/fuentes" prefetch={false}>Ver las fuentes</Link> ·{" "}
            <Link href="/research/retiro" prefetch={false}>Retirar mis respuestas</Link>
          </p>
        ) : <details className={styles.about}>
          <summary>Acerca de este entorno</summary>
          <p>Cuestionario S1 del estudio, en una campaña de prueba con respuestas sintéticas. Todavía
            no recoge respuestas reales: la fase R1 no está autorizada. La hoja de información no tiene
            aprobación jurídica ni ética y conserva sus marcadores pendientes.</p>
          <p>
            Instrumento {S1_V04_INSTRUMENT_VERSION} (versión de RC1, no congelada; la campaña fija la
            versión que se sirve) · Texto visible {TEXT_VERSION} · Consentimiento {CONSENT_VERSION} ·{" "}
            <Link href="/research/retiro" prefetch={false}>Retirar mis respuestas</Link>
          </p>
          <p>
            Organizaciones: Catastro RUC del Servicio de Rentas Internas (SRI), datos abiertos, licencia
            CC BY 4.0, un listado real y público. Territorio: {DPA_CATALOG_VERSION}, INSTITUTO NACIONAL DE
            ESTADÍSTICA Y CENSOS (INEC), «División Político-Administrativa 2026». Actividades: CIIU 4.1 del
            INEC. Ocupaciones: CIUO 08 del INEC. Las respuestas guardadas en esta fase son sintéticas.
          </p>
        </details>}
      </main>
      <footer className={styles.footer}>
        <p>THEMIS es un proyecto independiente de investigación laboral del Ing. Jorge Andrés
          Urgilés. No es un sistema oficial del IESS ni de ninguna institución.</p>
        <p><Link href="/" prefetch={false}>Volver al inicio de THEMIS</Link> · <Link href="/fuentes" prefetch={false}>Fuentes de datos</Link></p>
      </footer>
    </div>
  );
}
