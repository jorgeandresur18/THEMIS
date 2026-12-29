import type { Metadata } from "next";
import Link from "next/link";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import rk from "../ranking-prototype/ranking.module.css";
import { Observatory } from "./observatory";
import ob from "./observatory.module.css";

// 039 (HERMES): observatorio laboral experimental con datos oficiales abiertos, solo local
// (rama work/hermes-open-data, sin integrar en RC1). No es una publicación ni un sistema oficial.
export const metadata: Metadata = {
  title: "THEMIS — Observatorio laboral (experimental)",
  robots: { index: false, follow: false },
};

export const dynamic = "force-dynamic";

export default function ObservatoryPage() {
  return (
    <div className={`${theme.surface} ${rk.page}`}>
      <a href="#contenido" className={rk.skip}>Saltar al contenido</a>
      <ThemisHeader context="Observatorio laboral · experimental" />
      <div className={ob.notice} role="note">
        <strong>Prototipo local — Datos oficiales abiertos</strong>
        <span>INEC, IESS, SCVS, SRI y SUIOS. Describe lo publicado; no comprueba incumplimientos ni clasifica organizaciones.</span>
      </div>
      <main id="contenido" tabIndex={-1} className={rk.main}>
        <Observatory />
      </main>
      <footer className={rk.footer}>
        <span>HERMES · PROMPT 039 y 039-A · sin puntuación global · indicadores THEMIS pendientes de datos del estudio</span>
        <Link href="/ranking-prototype" prefetch={false}>Demostración sintética aislada (038)</Link>
      </footer>
    </div>
  );
}
