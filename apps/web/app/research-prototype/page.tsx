import type { Metadata } from "next";
import Link from "next/link";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import { DEMO_SELECTOR } from "./employer";
import { PrototypeForm } from "./form";
import {
  CATALOG_VERSION, CONSENT_VERSION, INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION, WITHDRAWAL_VARIANT,
} from "./instrument";
import styles from "./prototype.module.css";
import { h11Pin } from "../../lib/h11-snapshot";

// Atribución provisional (acta H11-0, L-1): pendiente de fijar por el responsable.
const H11_ATTRIBUTION =
  "Fuente: Servicio de Rentas Internas (SRI), Catastro RUC, datos abiertos, licencia CC BY 4.0.";

export const metadata: Metadata = {
  title: "THEMIS — Prototipo del formulario científico (demostración)",
  robots: { index: false, follow: false },
};

// HER-10b: `?variante=S1` muestra el selector de organización con la instantánea sintética
// publicada (SYN-UED-SEL-1.0.0). HER-11 (ADR-0029): `?variante=H11` usa la instantánea local
// H11 solo si el servidor se arrancó con THEMIS_H11_ACT y THEMIS_H11_SELECTOR_PIN; si no,
// muestra S0. Cualquier otro valor muestra S0.
export default async function ResearchPrototypePage({ searchParams }: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const variant = (await searchParams).variante;
  const h11 = variant === "H11" ? h11Pin(process.env) : null;
  const s1 = variant === "S1" || h11 !== null;
  const selector = h11 ?? (s1 ? DEMO_SELECTOR : undefined);
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al cuestionario</a>
      {/* 025-E (H-3): el modo H11 se identifica como tal, no como el prototipo S1 sintético. */}
      <ThemisHeader context={h11 ? "Prueba local H11" : s1 ? "Prototipo S1" : "Prototipo S0"} />
      <div className={styles.demoStrip} role="note" aria-label="Entorno de demostración">
        <div className={styles.demoStripInner}>
          <strong>{h11
            ? "Prueba local H11 con un catálogo de prueba. Las respuestas no se guardan."
            : "Demostración local. Solo respuestas sintéticas."}</strong>
          <span>Sin recopilación real ni persistencia: nada se guarda ni se envía a ningún servicio.
            {s1 && !h11 && " El listado de organizaciones es sintético y se busca en este dispositivo."}
            {h11 && ` Prueba local H11: el listado contiene organizaciones reales (sin personas
              naturales) del catastro del RUC y se busca solo en este equipo. ${H11_ATTRIBUTION}`}</span>
        </div>
      </div>
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <div className={styles.intro}>
          <h1 className={styles.title}>Cuestionario sobre condiciones de trabajo</h1>
        </div>
        <PrototypeForm demoSelector={selector} />
        <details className={styles.about}>
          <summary>Acerca de esta demostración</summary>
          <p>Prototipo aislado del formulario científico (PROMPT 024-D.8). No recopila respuestas
            reales, no guarda nada y no se conecta con ningún servicio: el envío se simula en la
            memoria de esta página. No inicia HER-06. El texto de información no tiene aprobación
            jurídica ni ética y conserva sus marcadores pendientes. Puertas B y B-R cerradas.</p>
          <p>
            Instrumento {s1 ? S1_INSTRUMENT_VERSION : INSTRUMENT_VERSION} (no congelado para R1) · Texto {CONSENT_VERSION},
            variante de retiro {WITHDRAWAL_VARIANT} solo para la demostración (D-19 pendiente) ·
            Catálogo {CATALOG_VERSION} sintético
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
