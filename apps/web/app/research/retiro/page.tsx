import type { Metadata } from "next";
import Link from "next/link";
import { isPublicPilot } from "../../../lib/public-profile";
import { ThemisHeader } from "../../themis-header";
import theme from "../../themis-theme.module.css";
import { WithdrawalForm } from "../../research-prototype/withdrawal-form";
import { researchDataset, withdrawalNotice, withdrawalUntil } from "../../research-prototype/campaign-notice";
import styles from "../../research-prototype/prototype.module.css";

export const metadata: Metadata = {
  title: "THEMIS — Retirar mis respuestas",
  robots: { index: false, follow: false },
  referrer: "no-referrer",
};

// MNE-11: retiro con código. 053: en el perfil real, el aviso indica el plazo de retiro.
export const dynamic = "force-dynamic";

export default function WithdrawalPage() {
  const pilot = isPublicPilot(process.env);
  // 053: en el perfil real, el plazo de retiro que fijó el cierre de la campaña (up.sh close-r1).
  const notice = pilot ? withdrawalNotice(researchDataset(process.env), withdrawalUntil(process.env)) : null;
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al formulario</a>
      <ThemisHeader context="Retirar mis respuestas" section="investigacion" />
      {notice ? (
        <div className={styles.demoStrip} role="note" aria-label={notice.title}>
          <div className={styles.demoStripInner}>
            <strong>{notice.title}.</strong>
            <span>{notice.text}</span>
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
        {/* 053: el perfil real usa los mensajes de la hoja P-v1.0; el piloto, los suyos. */}
        <WithdrawalForm pilot={pilot && researchDataset(process.env) !== "real"} />
      </main>
      <footer className={styles.footer}>
        <p><Link href="/research" prefetch={false}>Volver al cuestionario</Link> · <Link href="/" prefetch={false}>Inicio de THEMIS</Link> · <Link href="/fuentes" prefetch={false}>Fuentes de datos</Link></p>
      </footer>
    </div>
  );
}
