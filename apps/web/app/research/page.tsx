import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { Metadata } from "next";
import Link from "next/link";
import { dpaCatalogFile, repositoryRoot } from "../../lib/h11-snapshot";
import { parseDpaUnits, type Unit } from "../research-prototype/catalog";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import { PrototypeForm } from "../research-prototype/form";
import {
  CATALOG_VERSION, CONSENT_VERSION, DPA_CATALOG_SHA256, DPA_CATALOG_VERSION, INSTRUMENT_VERSION,
  S1_INSTRUMENT_VERSION, S1_V02_INSTRUMENT_VERSION, S1_V03_INSTRUMENT_VERSION, WITHDRAWAL_VARIANT,
} from "../research-prototype/instrument";
import styles from "../research-prototype/prototype.module.css";

export const metadata: Metadata = {
  title: "THEMIS — Cuestionario científico (perfil sintético)",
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
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al cuestionario</a>
      <ThemisHeader context="Cuestionario" />
      <div className={styles.demoStrip} role="note" aria-label="Entorno de pruebas sintéticas">
        <div className={styles.demoStripInner}>
          <strong>Entorno de pruebas local. Solo respuestas sintéticas.</strong>
          <span>Los envíos se guardan en un almacenamiento científico desechable, separado del resto de THEMIS.</span>
        </div>
      </div>
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <div className={styles.intro}>
          <h1 className={styles.title}>Cuestionario sobre condiciones de trabajo</h1>
        </div>
        <PrototypeForm live territorial={territorialUnits()} />
        <details className={styles.about}>
          <summary>Acerca de este entorno</summary>
          <p>Canal A del formulario científico (HER-06), solo para R0/S0. No recopila respuestas
            reales. El texto de información no tiene aprobación jurídica ni ética y conserva sus
            marcadores pendientes. Puertas B y B-R cerradas.</p>
          <p>
            Instrumento {INSTRUMENT_VERSION} o, si la campaña lo fija, {S1_INSTRUMENT_VERSION}, {S1_V02_INSTRUMENT_VERSION} o {S1_V03_INSTRUMENT_VERSION} (no congelados para R1) · Texto {CONSENT_VERSION},
            variante de retiro {WITHDRAWAL_VARIANT} (D-19 aceptada solo para el entorno sintético) ·{" "}
            <Link href="/research/retiro" prefetch={false}>Retirar una respuesta</Link> · Catálogo {CATALOG_VERSION} sintético
            o, con S1 v0.2, {DPA_CATALOG_VERSION}: INSTITUTO NACIONAL DE ESTADÍSTICA Y CENSOS (INEC), «División
            Político-Administrativa 2026», Quito, Ecuador
          </p>
        </details>
      </main>
      <footer className={styles.footer}>
        <p>THEMIS es una iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés
          Urgilés. No es un sistema oficial del IESS ni de ninguna institución.</p>
        <p><Link href="/" prefetch={false}>Volver al inicio de THEMIS</Link></p>
      </footer>
    </div>
  );
}
