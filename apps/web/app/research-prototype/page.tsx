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
    <main className={styles.main}>
      <div className={styles.banner} role="note" aria-label="Entorno de demostración">
        <p><strong>DEMOSTRACIÓN LOCAL — SOLO RESPUESTAS SINTÉTICAS.</strong></p>
        <p>Prototipo aislado del formulario científico (PROMPT 024-D.8). No recopila respuestas
          reales, no guarda nada y no se conecta con ningún servicio: el envío es simulado en la
          memoria de esta página. No inicia HER-06. El texto de información no tiene aprobación
          jurídica ni ética y conserva sus marcadores pendientes. Puertas B y B-R cerradas.</p>
        <p className={styles.versions}>
          Instrumento {INSTRUMENT_VERSION} (no congelado para R1) · Texto {CONSENT_VERSION},
          variante de retiro {WITHDRAWAL_VARIANT} solo para la demostración (D-19 pendiente) ·
          Catálogo {CATALOG_VERSION} sintético
        </p>
      </div>
      <h1>Cuestionario sobre condiciones de trabajo</h1>
      <PrototypeForm />
      <p><Link href="/">Volver al inicio de THEMIS</Link></p>
    </main>
  );
}
