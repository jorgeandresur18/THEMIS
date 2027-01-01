import type { Metadata } from "next";
import Link from "next/link";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import rk from "../ranking-prototype/ranking.module.css";
import { Observatory } from "../observatory/observatory";
import ob from "../observatory/observatory.module.css";
import { R1FollowUp } from "../observatory/r1-follow-up";

// 051: observatorio público. Mismo componente que el prototipo local de 039, alimentado solo por la
// construcción pública (fuentes con licencia abierta: INEC, IESS y SRI; store.ts lo exige).
export const metadata: Metadata = {
  title: "THEMIS — Observatorio laboral",
  description: "Indicadores del mercado laboral ecuatoriano a partir de datos oficiales abiertos del INEC, el IESS y el SRI.",
  referrer: "no-referrer",
};

export const dynamic = "force-dynamic";

export default function ObservatorioPage() {
  return (
    <div className={`${theme.surface} ${rk.page}`}>
      <a href="#contenido" className={rk.skip}>Saltar al contenido</a>
      <ThemisHeader context="Observatorio laboral" section="observatorio" />
      <div className={ob.notice} role="note">
        <strong>Datos oficiales abiertos</strong>
        <span>INEC, IESS y SRI, con su atribución. Describe lo publicado por esas instituciones: no comprueba incumplimientos ni clasifica organizaciones.</span>
      </div>
      <main id="contenido" tabIndex={-1} className={rk.main}>
        <h1 className={ob.pageTitle}>Observatorio laboral</h1>
        {/* 056: seguimiento de R1, del cuestionario de THEMIS; el resto son datos oficiales. */}
        <R1FollowUp />
        <Observatory publicSite views={["panorama", "territory", "compare", "sources"]} initial="panorama" />
      </main>
      <footer className={rk.footer}>
        <span>THEMIS · Ing. Jorge Andrés Urgilés · Las instituciones citadas no participan en THEMIS ni respaldan sus análisis.</span>
        <Link href="/directorio" prefetch={false}>Directorio de organizaciones</Link>
      </footer>
    </div>
  );
}
