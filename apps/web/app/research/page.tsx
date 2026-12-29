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
import { researchDataset } from "../research-prototype/campaign-notice";
import { ResearchSurface } from "../research-prototype/research-surface";

export const metadata: Metadata = {
  title: "THEMIS — Cuestionario sobre condiciones de trabajo",
  robots: { index: false, follow: false },
  referrer: "no-referrer",
};

// Canal A (HER-06). Sin cookies, cuentas ni scripts externos. 053: el perfil real (real_r1) sirve la
// versión congelada solo si la base abrió su campaña con el acta R1 del responsable.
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
        // 053: el aviso sigue el estado real de la campaña (campaign-notice.ts): el piloto sintético
        // conserva su aviso de prueba; el perfil real solo dice «abierta» si la base abrió la campaña.
        <ResearchSurface dataset={researchDataset(process.env)} territorial={territorialUnits()}
          h11Published={h11Published(process.env)}
          intro={<div className={styles.intro}><h1 className={styles.title}>Cuestionario sobre condiciones de trabajo</h1></div>}>
          <p className={styles.aboutLine}>
            Listas oficiales: organizaciones del Catastro RUC del SRI; territorio, actividades y ocupaciones
            del INEC. <Link href="/fuentes" prefetch={false}>Ver las fuentes</Link> ·{" "}
            <Link href="/research/retiro" prefetch={false}>Retirar mis respuestas</Link>
          </p>
        </ResearchSurface>
      ) : (<>
        <div className={styles.demoStrip} role="note" aria-label="Entorno de pruebas sintéticas">
          <div className={styles.demoStripInner}>
            <strong>Entorno local de pruebas. Respuestas sintéticas de prueba.</strong>
            <span>El estudio todavía no recoge respuestas reales: <strong>no responda con su experiencia laboral real, use datos inventados.</strong></span>
          </div>
        </div>
        <main id="contenido" tabIndex={-1} className={styles.main}>
          <div className={styles.intro}>
            <h1 className={styles.title}>Cuestionario sobre condiciones de trabajo</h1>
          </div>
          <PrototypeForm live territorial={territorialUnits()} h11Published={h11Published(process.env)} />
          <details className={styles.about}>
            <summary>Acerca de este entorno</summary>
            <p>Cuestionario S1 del estudio, en una campaña de prueba con respuestas sintéticas. Aquí no se
              recogen respuestas reales. La hoja de información es la versión {TEXT_VERSION} preparada para la
              recopilación real (R1).</p>
            <p>
              Instrumento {S1_V04_INSTRUMENT_VERSION} (la campaña fija la versión que se sirve) · Texto
              visible {TEXT_VERSION} · Consentimiento {CONSENT_VERSION} ·{" "}
              <Link href="/research/retiro" prefetch={false}>Retirar mis respuestas</Link>
            </p>
            <p>
              Organizaciones: Catastro RUC del Servicio de Rentas Internas (SRI), datos abiertos, licencia
              CC BY 4.0, un listado real y público. Territorio: {DPA_CATALOG_VERSION}, INSTITUTO NACIONAL DE
              ESTADÍSTICA Y CENSOS (INEC), «División Político-Administrativa 2026». Actividades: CIIU 4.1 del
              INEC. Ocupaciones: CIUO 08 del INEC. Las respuestas guardadas en esta fase son sintéticas.
            </p>
          </details>
        </main>
      </>)}
      <footer className={styles.footer}>
        <p>THEMIS es un proyecto independiente de investigación laboral del Ing. Jorge Andrés
          Urgilés. No es un sistema oficial del IESS ni de ninguna institución.</p>
        <p><Link href="/" prefetch={false}>Volver al inicio de THEMIS</Link> · <Link href="/fuentes" prefetch={false}>Fuentes de datos</Link></p>
      </footer>
    </div>
  );
}
