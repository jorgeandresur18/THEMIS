import type { Metadata } from "next";
import Link from "next/link";
import { PrototypeForm } from "./form";
import { CATALOG_VERSION, CONSENT_VERSION, INSTRUMENT_VERSION, WITHDRAWAL_VARIANT } from "./instrument";
import styles from "./prototype.module.css";

export const metadata: Metadata = {
  title: "THEMIS — Prototipo del formulario científico (demostración)",
  robots: { index: false, follow: false },
};

export default function ResearchPrototypePage() {
  return (
    <div className={styles.page}>
      <a href="#contenido" className={styles.skip}>Saltar al cuestionario</a>
      <div className={styles.demoStrip} role="note" aria-label="Entorno de demostración">
        <strong>DEMOSTRACIÓN LOCAL · SOLO RESPUESTAS SINTÉTICAS</strong>
        <span>Sin recopilación real ni persistencia: nada se guarda ni se envía a ningún servicio.</span>
      </div>
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <Link href="/" className={styles.brand}>
            <span className={styles.brandMark} aria-hidden="true">Θ</span>
            <span>
              <span className={styles.brandName}>THEMIS</span>
              <span className={styles.brandSub}>Labor Intelligence System para Ecuador</span>
            </span>
          </Link>
          <span className={styles.headerTag}>MNEMOSYNE · Prototipo S0</span>
        </div>
      </header>
      <main id="contenido" className={styles.main}>
        <div className={styles.intro}>
          <h1 className={styles.title}>Cuestionario sobre condiciones de trabajo</h1>
          <details className={styles.about}>
            <summary>Acerca de esta demostración</summary>
            <p>Prototipo aislado del formulario científico (PROMPT 024-D.8). No recopila respuestas
              reales, no guarda nada y no se conecta con ningún servicio: el envío se simula en la
              memoria de esta página. No inicia HER-06. El texto de información no tiene aprobación
              jurídica ni ética y conserva sus marcadores pendientes. Puertas B y B-R cerradas.</p>
            <p className={styles.versions}>
              Instrumento {INSTRUMENT_VERSION} (no congelado para R1) · Texto {CONSENT_VERSION},
              variante de retiro {WITHDRAWAL_VARIANT} solo para la demostración (D-19 pendiente) ·
              Catálogo {CATALOG_VERSION} sintético
            </p>
          </details>
        </div>
        <PrototypeForm />
      </main>
      <footer className={styles.footer}>
        <p>THEMIS es una iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés
          Urgilés. No es un sistema oficial del IESS ni de ninguna institución.</p>
        <p><Link href="/">Volver al inicio de THEMIS</Link></p>
      </footer>
    </div>
  );
}
