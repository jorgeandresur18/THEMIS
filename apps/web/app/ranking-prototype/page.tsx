import type { Metadata } from "next";
import Link from "next/link";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import { RankingExplorer } from "./explorer";
import styles from "./ranking.module.css";

// 038: prototipo experimental, solo local y con datos simulados (rama work/ranking-prototype, sin
// integrar en RC1). No es una publicación ni una clasificación oficial.
export const metadata: Metadata = {
  title: "THEMIS — Ranking Explorer (prototipo experimental)",
  robots: { index: false, follow: false },
};

export const dynamic = "force-dynamic";

export default function RankingPrototypePage() {
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al contenido</a>
      <ThemisHeader context="Ranking Explorer · prototipo" />
      <div className={styles.notice} role="note">
        <strong>Prototipo experimental — Datos simulados</strong>
        <span>Organizaciones ficticias. Describe lo declarado; no comprueba incumplimientos.</span>
      </div>
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <RankingExplorer />
      </main>
      <footer className={styles.footer}>
        <span>Propuesta metodológica 037 · decisiones D-RK-01 a D-RK-06 abiertas · sin puntuación global</span>
        {/* 039: demostración sintética aislada; los datos oficiales están en /observatory, sin enlace entre ambos conjuntos. */}
        <Link href="/observatory" prefetch={false}>Observatorio con datos oficiales</Link>
        <Link href="/" prefetch={false}>Inicio de THEMIS</Link>
      </footer>
    </div>
  );
}
