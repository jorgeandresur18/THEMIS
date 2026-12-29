import type { Metadata } from "next";
import Link from "next/link";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import rk from "../ranking-prototype/ranking.module.css";
import { parseQuery } from "../observatory/model";
import { Observatory } from "../observatory/observatory";
import ob from "../observatory/observatory.module.css";

// 051: directorio público de organizaciones (sociedades del Catastro RUC del SRI, CC BY) con sus
// fichas. Recupera el explorador empresarial de 039; la búsqueda se resuelve en el servidor y el
// navegador solo recibe una página de resultados. No se indexa: las razones sociales pueden
// contener nombres de personas.
export const metadata: Metadata = {
  title: "THEMIS — Directorio de organizaciones",
  robots: { index: false, follow: false },
  referrer: "no-referrer",
};

export const dynamic = "force-dynamic";

export default async function DirectorioPage({ searchParams }: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const raw = await searchParams;
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(raw)) if (typeof v === "string") params.set(k, v);
  return (
    <div className={`${theme.surface} ${rk.page}`}>
      <a href="#contenido" className={rk.skip}>Saltar al contenido</a>
      <ThemisHeader context="Directorio de organizaciones" section="directorio" />
      <div className={ob.notice} role="note">
        <strong>Catastro RUC del SRI</strong>
        <span>Sociedades registradas en el Servicio de Rentas Internas, datos abiertos con licencia CC BY 4.0. Es información registral, no una evaluación de las organizaciones.</span>
      </div>
      <main id="contenido" tabIndex={-1} className={rk.main}>
        <h1 className={ob.pageTitle}>Directorio de organizaciones</h1>
        <Observatory publicSite views={["companies", "sheet", "compare"]} initial="companies" initialQuery={parseQuery(params)} />
      </main>
      <footer className={rk.footer}>
        <span>THEMIS · Ing. Jorge Andrés Urgilés · El SRI no participa en THEMIS ni respalda sus análisis.</span>
        <Link href="/fuentes" prefetch={false}>Fuentes de datos</Link>
      </footer>
    </div>
  );
}
