"use client";

// 053: aviso público y formulario del perfil público. El aviso cambia con la apertura que devuelve
// la base (campaign-notice.ts): el piloto sintético conserva su aviso de prueba y el perfil real
// solo dice «abierta» cuando la base abrió una campaña con una versión real.
import { useCallback, useState, type ReactNode } from "react";
import type { Unit } from "./catalog";
import { campaignNotice, type Dataset, type OpeningOutcome } from "./campaign-notice";
import { PrototypeForm } from "./form";
import styles from "./prototype.module.css";

export function ResearchSurface({ dataset, territorial, h11Published, intro, children }: {
  dataset: Dataset;
  territorial?: readonly Unit[];
  h11Published: boolean;
  intro: ReactNode;
  children?: ReactNode;
}) {
  const [outcome, setOutcome] = useState<OpeningOutcome | null>(null);
  const onOpening = useCallback((value: OpeningOutcome) => setOutcome(value), []);
  const notice = campaignNotice(dataset, outcome);
  return (
    <>
      <div className={styles.demoStrip} role="note" aria-label={notice.title}>
        <div className={styles.demoStripInner}>
          <strong>{notice.title}.</strong>
          <span>{notice.text}</span>
        </div>
      </div>
      <main id="contenido" tabIndex={-1} className={styles.main}>
        {intro}
        <PrototypeForm live territorial={territorial} pilot h11Published={h11Published} onOpening={onOpening} />
        {children}
      </main>
    </>
  );
}
