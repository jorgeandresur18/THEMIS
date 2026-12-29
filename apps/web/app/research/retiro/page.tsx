import type { Metadata } from "next";
import Link from "next/link";
import { isPublicPilot } from "../../../lib/public-profile";
import { ThemisHeader } from "../../themis-header";
import theme from "../../themis-theme.module.css";
import { WithdrawalForm } from "../../research-prototype/withdrawal-form";
import { PILOT_NOTICE } from "../../research-prototype/pilot-sheet";
import styles from "../../research-prototype/prototype.module.css";

export const metadata: Metadata = {
  title: "THEMIS — Retirar mis respuestas",
  robots: { index: false, follow: false },
  referrer: "no-referrer",
};

// MNE-11 (R0/S0): retiro con código en el entorno sintético. R1 y los datos reales no están
// autorizados.
export const dynamic = "force-dynamic";

export default function WithdrawalPage() {
  const pilot = isPublicPilot(process.env);
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al formulario</a>
      <ThemisHeader context="Retirar mis respuestas" section="investigacion" />
      {pilot ? (
        <div className={styles.demoStrip} role="note" aria-label={PILOT_NOTICE.title}>
          <div className={styles.demoStripInner}>
            <strong>{PILOT_NOTICE.title}.</strong>
            <span>Las respuestas del piloto son ficticias y no se usan en la investigación.</span>
          </div>
        </div>
      ) : (
        <div className={styles.demoStrip} role="note" aria-label="Entorno de pruebas sintéticas">
          <div className={styles.demoStripInner}>
            <strong>Entorno local de pruebas. Respuestas sintéticas de prueba.</strong>
            <span>La solicitud se aplica antes del siguiente congelamiento; los resultados ya publicados no se recalculan.</span>
          </div>
        </div>
      )}
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <WithdrawalForm pilot={pilot} />
      </main>
      <footer className={styles.footer}>
        <p><Link href="/research" prefetch={false}>Volver al cuestionario</Link> · <Link href="/" prefetch={false}>Inicio de THEMIS</Link> · <Link href="/fuentes" prefetch={false}>Fuentes de datos</Link></p>
      </footer>
    </div>
  );
}
