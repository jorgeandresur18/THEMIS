"use client";

// 039: observatorio laboral experimental con datos oficiales abiertos (HERMES). Solo local.
// Tres conjuntos separados: (1) datos oficiales de este observatorio; (2) respuestas futuras del
// estudio, que aquí no existen («Pendiente de datos del estudio»); (3) el conjunto sintético de la
// demostración 038, que vive aparte en /ranking-prototype y nunca se enlaza con organizaciones
// reales. Sin puntuación global, sin inferir incumplimientos y sin completar valores ausentes.

import { useCallback, useEffect, useMemo, useState, type CSSProperties, type ReactNode } from "react";
import { PixelText } from "../pixel";
import { MAP_VERSION, DPA_CATALOG_VERSION } from "../research-prototype/instrument";
import { parsePixelMap, type PixelMap } from "../research-prototype/pixel-map";
import { Glyph, type GlyphName } from "../ranking-prototype/glyphs";
import { HeatMap } from "../ranking-prototype/heat-map";
import rk from "../ranking-prototype/ranking.module.css";
import { LineChart } from "./line-chart";
import {
  COL, EMPTY_QUERY, INFO_CATEGORY_LABEL, LINK_LABEL, MAX_COMPARE, ORG_TYPE_LABEL, ORG_TYPES, REG_STATUS_LABEL,
  SOURCE_STATE_LABEL, SRI_STATUS_LABEL, EVIDENCE_STATE_SHORT, TIMELINE_KIND_LABEL, orgKindOf, otherInstitutionsState,
  sheetFamily, textBlock, timelineOf, STUDY_INDICATORS, detailName, detailRuc, evidenceOf, fold, formatCompact,
  formatDecimal, formatMoney, formatPct, labourBlock, LABOUR_INSUFFICIENT, informationStates, quintileBins, quintileRanges, sourceStates, sourcesLabel,
  territoryValue, titleCase, toggleCompare, type Cell, type CompanyDetail, type CompanyQuery, type HeatBin, type IndicatorMeta,
  type TerritoryDoc, type TerritoryValue,
} from "./model";
import ob from "./observatory.module.css";

type NameOf = (code: string | null | undefined) => string;
export type View = "panorama" | "territory" | "companies" | "sheet" | "compare" | "sources";
const VIEWS: readonly { id: View; label: string; glyph: GlyphName }[] = [
  { id: "panorama", label: "Panorama laboral", glyph: "chart" },
  { id: "territory", label: "Explorador territorial", glyph: "map" },
  { id: "companies", label: "Organizaciones", glyph: "list" },
  { id: "sheet", label: "Fichas", glyph: "pin" },
  { id: "compare", label: "Comparador", glyph: "compare" },
  { id: "sources", label: "Fuentes y actualizaciones", glyph: "plus" },
];

/* eslint-disable @typescript-eslint/no-explicit-any -- documentos JSON validados por forma mínima */
type Json = any;

interface Loaded {
  readonly panorama: Json;
  readonly territory: TerritoryDoc | null;
  readonly sectors: Json;
  readonly sources: Json;
  readonly map: PixelMap | null;
}

async function getJson(url: string): Promise<Json | null> {
  try {
    const r = await fetch(url, { credentials: "omit", cache: "no-store" });
    return r.ok ? await r.json() : null;
  } catch {
    return null;
  }
}

async function getText(url: string): Promise<string | null> {
  try {
    const r = await fetch(url, { credentials: "omit", cache: "no-store" });
    return r.ok ? await r.text() : null;
  } catch {
    return null;
  }
}

const ENEMDU_LABEL: Readonly<Record<string, string>> = {
  participacion_global: "Participación global", empleo_bruto: "Empleo bruto", adecuado: "Empleo adecuado",
  subempleo: "Subempleo", no_remunerado: "Empleo no remunerado", otro_no_pleno: "Otro empleo no pleno",
  desempleo: "Desempleo", informal: "Sector informal", formal: "Sector formal",
};
const ENEMDU_UNIT: Readonly<Record<string, string>> = {
  participacion_global: "% de la PET", empleo_bruto: "% de la PET", informal: "% de las personas con empleo",
  formal: "% de las personas con empleo",
};
const STATUS_LABEL: Readonly<Record<string, string>> = {
  definitiva: "cifras definitivas", semidefinitiva: "cifras semidefinitivas", provisional: "cifras provisionales",
};
const EXPOSURE_LABEL: Readonly<Record<string, string>> = {
  local: "Visible en este prototipo local", custody: "Solo en custodia: no se muestra",
};
const RECORD_LABEL: Readonly<Record<string, string>> = {
  companies: "compañías", statements: "estados financieros", organizations: "organizaciones", acts: "actos administrativos",
};
const LICENSE_LABEL: Readonly<Record<string, string>> = {
  verified: "Licencia abierta verificada", open: "Licencia abierta declarada", reuse_declared: "Reutilización declarada, sin licencia formal",
  pending: "Licencia pendiente de verificación",
  public_export: "Exportación pública oficial, sin licencia declarada",
};

/**
 * 051: el sitio público usa el mismo componente en dos páginas. /observatorio muestra el panorama,
 * el territorio, el comparador y las fuentes; /directorio, el directorio de organizaciones, sus
 * fichas y el comparador. `publicSite` cambia solo textos (sin referencias al prototipo local).
 */
export function Observatory({ views, initial = "panorama", initialQuery = EMPTY_QUERY, publicSite = false }: {
  views?: readonly View[];
  initial?: View;
  initialQuery?: CompanyQuery;
  publicSite?: boolean;
} = {}) {
  const shown = views ? VIEWS.filter((v) => views.includes(v.id)) : VIEWS;
  const [data, setData] = useState<Loaded | null | undefined>(undefined);
  const [view, setView] = useState<View>(initial);
  const [sheet, setSheet] = useState<string | null>(null);
  const [compareOrgs, setCompareOrgs] = useState<string[]>([]);
  const [compareTerr, setCompareTerr] = useState<string[]>([]);
  const [query, setQuery] = useState<CompanyQuery>(initialQuery);

  useEffect(() => {
    let alive = true;
    void (async () => {
      const [panorama, territory, sectors, sources, map] = await Promise.all([
        getJson("/observatory/data/panorama.json"), getJson("/observatory/data/territory.json"),
        getJson("/observatory/data/sectors.json"), getJson("/observatory/data/sources.json"),
        getText(`/observatory/territory/${MAP_VERSION}.json`),
      ]);
      if (!alive) return;
      if (!panorama && !territory && !sources) { setData(null); return; }
      setData({ panorama, territory, sectors, sources, map: map ? parsePixelMap(map, DPA_CATALOG_VERSION) : null });
    })();
    return () => { alive = false; };
  }, []);

  const nameOf = useCallback((code: string | null | undefined) => {
    if (!code) return "Sin dato";
    const t = data?.territory;
    const unit = code.length === 2 ? t?.provinces[code] : t?.cantons[code];
    return unit?.name ? titleCase(unit.name) : code.length === 2 ? `Provincia ${code}` : `Cantón ${code}`;
  }, [data]);

  if (data === undefined) return <p className={rk.loading}>Cargando el observatorio…</p>;
  if (data === null && publicSite) {
    return (
      <div className={rk.problem} role="alert">
        <p><strong>Los datos no están disponibles en este momento.</strong> Inténtelo más tarde.</p>
      </div>
    );
  }
  if (data === null) {
    return (
      <div className={rk.problem} role="alert">
        <p><strong>No hay una construcción de datos disponible.</strong></p>
        <p>Descargue y procese las fuentes con <code>scripts/observatory/update-data.ps1</code> y arranque con
          {" "}<code>scripts/observatory/start-observatory.ps1</code>.</p>
      </div>
    );
  }

  const openSheet = (id: string) => { setSheet(id); setView("sheet"); };
  // 051: fuentes presentes en la construcción. La pública solo trae INEC, IESS y SRI: lo que depende
  // de otra fuente se oculta en lugar de mostrarse como «no encontrado».
  const avail: ReadonlySet<string> = new Set((data.sources?.sources ?? []).map((s: Json) => String(s.code)));
  const validation: Record<string, string | null> = Object.fromEntries(
    (data.sources?.sources ?? []).map((s: Json) => [s.code, s.processing?.validation_status ?? null]));
  const periods: Record<string, string | null> = Object.fromEntries(
    (data.sources?.sources ?? []).map((s: Json) => [s.code, s.processing?.period ?? null]));
  const downloads: Record<string, string | null> = Object.fromEntries(
    (data.sources?.sources ?? []).map((s: Json) => [s.code, typeof s.acquisition?.last_download === "string" ? s.acquisition.last_download.slice(0, 10) : null]));

  return (
    <div className={rk.app} data-motion="on">
      <nav className={`${rk.tabs} ${ob.tabs}`} aria-label="Secciones del observatorio">
        {shown.map((v) => (
          <button key={v.id} type="button" className={rk.tab} aria-current={view === v.id ? "page" : undefined}
            onClick={() => setView(v.id)}>
            <Glyph name={v.glyph} className={rk.tabGlyph} />{v.label}
            {v.id === "compare" && compareOrgs.length + compareTerr.length > 0 && (
              <span className={rk.count}>{compareOrgs.length + compareTerr.length}</span>
            )}
          </button>
        ))}
      </nav>
      {view === "panorama" && <PanoramaView data={data} />}
      {view === "territory" && (
        <TerritoryView data={data} nameOf={nameOf} compare={compareTerr}
          onCompare={(c) => setCompareTerr(toggleCompare(compareTerr, c))}
          onCompanies={(province, canton) => {
            const next = { ...EMPTY_QUERY, province, canton: canton ?? "" };
            // 051: en /observatorio el directorio es otra página.
            if (!shown.some((v) => v.id === "companies")) { window.location.assign(`/directorio?${queryString(next)}`); return; }
            setQuery(next);
            setView("companies");
          }} />
      )}
      {view === "companies" && (
        <CompaniesView avail={avail} query={query} onQuery={setQuery} nameOf={nameOf} territory={data.territory}
          sectors={data.sectors} compare={compareOrgs} onOpen={openSheet}
          onCompare={(id) => setCompareOrgs(toggleCompare(compareOrgs, id))} />
      )}
      {view === "sheet" && (
        <SheetView avail={avail} publicSite={publicSite} id={sheet} nameOf={nameOf} validation={validation} sectors={data.sectors} periods={periods} downloads={downloads}
          inCompare={sheet !== null && compareOrgs.includes(sheet)} compareFull={compareOrgs.length >= MAX_COMPARE}
          onCompare={() => sheet && setCompareOrgs(toggleCompare(compareOrgs, sheet))}
          onSearch={() => setView("companies")} onOpen={openSheet} />
      )}
      {view === "compare" && (
        <CompareView avail={avail} publicSite={publicSite} shown={shown.map((v) => v.id)} orgs={compareOrgs} terr={compareTerr} data={data} nameOf={nameOf}
          onOrgs={setCompareOrgs} onTerr={setCompareTerr} onOpen={openSheet} />
      )}
      {view === "sources" && <SourcesView sources={data.sources} publicSite={publicSite} />}
    </div>
  );
}

function Section({ title, children, aside }: { title: string; children: ReactNode; aside?: ReactNode }) {
  return (
    <section className={rk.section} aria-label={title}>
      <header className={rk.sectionHead}>
        <h2 className={rk.sectionTitle}><PixelText text={title} /></h2>
        {aside}
      </header>
      {children}
    </section>
  );
}

function Source({ children }: { children: ReactNode }) {
  return <p className={ob.source}>{children}</p>;
}

function StatCard({ value, label, glyph, hint }: { value: string; label: string; glyph?: GlyphName; hint?: string }) {
  return (
    <div className={rk.stat}>
      {glyph && <Glyph name={glyph} className={rk.statGlyph} />}
      <span className={rk.statValue}>{value}</span>
      <span className={rk.statLabel}>{label}</span>
      {hint && <span className={ob.hint}>{hint}</span>}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------
// Panorama laboral

function num(v: Cell | undefined): number | null {
  return v === null || v === undefined || v === "" ? null : Number(v);
}

function PanoramaView({ data }: { data: Loaded }) {
  const p = data.panorama ?? {};
  const m = p.enemdu_monthly;
  const r = p.reess;
  const i = p.iess;
  const nat = data.territory?.national;
  const lastOf = (key: string, col = 1) => {
    const s = m?.series?.[key];
    return s ? s[s.length - 1]?.[col] ?? null : null;
  };
  const last = (s: Json) => (s && s.length ? s[s.length - 1][1] : null);
  const iessLast = i?.series?.[i.series.length - 1];
  const reessStatus = r ? STATUS_LABEL[r.month_status?.[r.latest]] : undefined;
  const since = (rows: Json, from: string) => (rows ?? []).filter((x: Json) => x[0] >= from);
  return (
    <div className={rk.view}>
      <Section title="Mercado laboral" aside={m && <span className={rk.note}>ENEMDU mensual · {m.latest} · {m.survey_flag?.[m.latest]}</span>}>
        {m ? (
          <>
            <div className={rk.stats}>
              <StatCard value={formatPct(lastOf("adecuado"))} label="Empleo adecuado (% de la PEA)" glyph="up" />
              <StatCard value={formatPct(lastOf("desempleo"))} label="Desempleo (% de la PEA)" glyph="down" />
              <StatCard value={formatPct(lastOf("informal"))} label="Empleo en el sector informal (% de las personas con empleo)" glyph="list" />
              <StatCard value={formatPct(lastOf("participacion_global"))} label="Participación global (% de la PET)" glyph="chart" />
            </div>
            <div className={ob.chartGrid}>
              {["adecuado", "desempleo", "informal"].map((k) => (
                <div key={k} className={ob.chartBox}>
                  <h3 className={ob.chartTitle}>{ENEMDU_LABEL[k]} <small>{ENEMDU_UNIT[k] ?? "% de la PEA"}</small></h3>
                  <LineChart title={`${ENEMDU_LABEL[k]}, serie mensual nacional, urbana y rural`} format={(v) => formatPct(v)}
                    series={[1, 2, 3].map((col, n) => ({
                      label: ["Nacional", "Urbana", "Rural"][n], tone: n as 0 | 1 | 2,
                      points: since(m.series[k], "2021-01").map((row: Json) => [row[0], num(row[col])] as const),
                    }))} />
                </div>
              ))}
            </div>
            <details className={rk.details}>
              <summary>Indicadores del último mes, por área y sexo</summary>
              <div className={rk.tableWrap}>
                <table className={rk.table}>
                  <thead><tr><th scope="col">Indicador</th>{["Nacional", "Urbana", "Rural", "Hombres", "Mujeres"].map((c) => <th key={c} scope="col">{c}</th>)}</tr></thead>
                  <tbody>
                    {Object.keys(m.series).map((k) => (
                      <tr key={k}><th scope="row">{ENEMDU_LABEL[k] ?? k} <small className={rk.muted}>({ENEMDU_UNIT[k] ?? "% de la PEA"})</small></th>
                        {[1, 2, 3, 4, 5].map((c) => <td key={c}>{formatPct(lastOf(k, c))}</td>)}</tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className={rk.footnote}>Personas: PET {formatDecimal(m.populations?.pet)}, PEA {formatDecimal(m.populations?.pea)},
                con empleo {formatDecimal(m.populations?.empleo)}, en desempleo {formatDecimal(m.populations?.desempleo)}.</p>
            </details>
            <Source>Fuente: INEC, ENEMDU mensual (tabulados oficiales). Unidad: personas. La encuesta mensual es representativa
              a nivel nacional, urbano y rural; <strong>no tiene representatividad provincial</strong> y nunca se muestra por provincia.
              Marca de la encuesta según el INEC: {m.survey_flag?.[m.latest]} (significado del asterisco pendiente de verificación).</Source>
            {m.pending?.length > 0 && (
              <ul className={ob.pending}>{m.pending.map((t: string) => <li key={t}><Glyph name="dash" /> Pendiente: {t}</li>)}</ul>
            )}
          </>
        ) : <p className={rk.muted}>ENEMDU mensual no disponible en esta construcción.</p>}
      </Section>

      <div className={rk.twoCols}>
        <Section title="Empleo registrado" aside={r && <span className={rk.note}>REESS · {r.latest}{reessStatus ? ` · ${reessStatus}` : ""}</span>}>
          {r ? (
            <>
              <div className={rk.stats}>
                <StatCard value={formatCompact(last(r.employment))} label="Personas con empleo registrado" hint={formatDecimal(last(r.employment))} />
                <StatCard value={formatCompact(last(r.jobs))} label="Plazas de empleo registrado" hint="Una persona puede ocupar varias plazas" />
              </div>
              <LineChart title="Empleo registrado y plazas, serie mensual" format={(v) => formatCompact(v)}
                series={[
                  { label: "Personas", tone: 0, points: since(r.employment, "2019-01").map((x: Json) => [x[0], num(x[1])] as const) },
                  { label: "Plazas", tone: 1, points: since(r.jobs, "2019-01").map((x: Json) => [x[0], num(x[1])] as const) },
                ]} />
              <Source>Fuente: INEC, Registro Estadístico de Empleo en la Seguridad Social (REESS), tabulados de mayo de 2026.
                Personas y plazas son unidades distintas y no se suman.</Source>
            </>
          ) : <p className={rk.muted}>REESS no disponible.</p>}
        </Section>

        <Section title="Salario registrado" aside={r && <span className={rk.note}>REESS · {r.latest}</span>}>
          {r ? (
            <>
              <div className={rk.stats}>
                <StatCard value={`US$ ${formatDecimal(last(r.wage_total))}`} label="Salario promedio del empleo registrado" />
                <StatCard value={formatPct(last(r.gap_pct))} label="Brecha salarial por sexo (derivado por THEMIS)"
                  hint={`Hombres US$ ${formatDecimal(last(r.wage_men))} · Mujeres US$ ${formatDecimal(last(r.wage_women))}`} />
              </div>
              <LineChart title="Salario promedio de hombres y mujeres" format={(v) => `US$ ${formatDecimal(Math.round(v))}`}
                series={[
                  { label: "Hombres", tone: 0, points: since(r.wage_men, "2019-01").map((x: Json) => [x[0], num(x[1])] as const) },
                  { label: "Mujeres", tone: 1, points: since(r.wage_women, "2019-01").map((x: Json) => [x[0], num(x[1])] as const) },
                ]} />
              <Source>Brecha = (salario de hombres − salario de mujeres) ÷ salario de hombres, con los promedios publicados.
                No controla por ocupación, jornada ni sector. Ingreso laboral de la ENEMDU: pendiente (sin tabulado oficial).</Source>
            </>
          ) : <p className={rk.muted}>REESS no disponible.</p>}
        </Section>
      </div>

      <div className={rk.twoCols}>
        <Section title="Afiliación al IESS" aside={i && <span className={rk.note}>IESS · corte {i.latest}</span>}>
          {i && iessLast ? (
            <>
              <div className={rk.stats}>
                <StatCard value={formatCompact(iessLast[1])} label="Afiliados activos" hint={formatDecimal(iessLast[1])} />
                <StatCard value={formatPct((Number(iessLast[2]) / Number(iessLast[1])) * 100)} label="Mujeres entre los afiliados activos" />
              </div>
              <LineChart title="Afiliados activos, serie mensual" format={(v) => formatCompact(v)}
                series={[{ label: "Afiliados", tone: 0, points: i.series.map((x: Json) => [x[0], num(x[1])] as const) }]} />
              <ul className={ob.bars}>
                {Object.entries(iessLast[4] as Record<string, string>).map(([k, v]) => (
                  <li key={k}><span>{REGIME[k] ?? k}</span><span className={ob.bar} style={{ "--w": Number(v) / Number(iessLast[1]) } as CSSProperties} /><strong>{formatDecimal(v)}</strong></li>
                ))}
              </ul>
              <Source>Fuente: IESS, afiliados activos del Seguro General Obligatorio y del Régimen Especial Voluntario.
                Es nacional, sin provincia ni empleador. No equivale al empleo registrado del REESS (que incluye el Seguro
                Social Campesino){nat?.scvs ? " ni a los empleados declarados a la SCVS" : ""}; no se calcula ninguna tasa de no afiliación.</Source>
            </>
          ) : <p className={rk.muted}>IESS no disponible.</p>}
        </Section>

        <Section title="Tejido empresarial" aside={nat?.scvs ? <span className={rk.note}>SCVS {(nat.scvs as Json).latest_year} · SRI {(nat.sri as Json)?.version}</span>
          : nat?.sri ? <span className={rk.note}>SRI · catastro {(nat.sri as Json).version}</span> : undefined}>
          {nat ? (
            <>
              <div className={rk.stats}>
                <StatCard value={formatCompact((nat.sri as Json)?.status?.active)} label="Sociedades activas en el RUC" hint={formatDecimal((nat.sri as Json)?.status?.active)} />
                {nat.scvs ? <StatCard value={formatCompact((nat.scvs as Json)?.companies)} label="Compañías registradas en la SCVS" hint={formatDecimal((nat.scvs as Json)?.companies)} />
                  : <StatCard value={formatCompact((nat.sri as Json)?.organizations)} label="Sociedades en el catastro del RUC" hint={formatDecimal((nat.sri as Json)?.organizations)} />}
              </div>
              {(nat.scvs as Json)?.by_segment && (
                <ul className={ob.bars}>
                  {["1", "2", "3", "4"].map((k) => {
                    const seg = (nat.scvs as Json).by_segment;
                    const total = Object.values(seg as Record<string, number>).reduce((a, b) => a + b, 0);
                    return <li key={k}><span>{SEGMENT[k]}</span><span className={ob.bar} style={{ "--w": (seg[k] ?? 0) / total } as CSSProperties} /><strong>{formatDecimal(seg[k] ?? null)}</strong></li>;
                  })}
                </ul>
              )}
              <Source>{nat.scvs ? `Segmento de las compañías con estado financiero ${(nat.scvs as Json).latest_year} (SCVS). ` : "Catastro del RUC del SRI. "}Personas naturales
                del RUC excluidas: el observatorio solo trata sociedades.</Source>
            </>
          ) : <p className={rk.muted}>Sin datos empresariales.</p>}
        </Section>
      </div>

      {p.social_orgs && <SocialPanorama o={p.social_orgs} />}

      {data.sectors?.sections && (
        <Section title="Sectores económicos" aside={<span className={rk.note}>CIIU 4.1 · REESS {data.sectors.reess_period}{data.sectors.scvs_year ? ` · SCVS ${data.sectors.scvs_year}` : ""}</span>}>
          <div className={rk.tableWrap}>
            <table className={`${rk.table} ${ob.wrapTable}`}>
              <thead><tr><th scope="col">Sección</th><th scope="col">Empleo registrado (personas)</th><th scope="col">Salario promedio</th>{data.sectors.scvs_year ? <th scope="col">Compañías SCVS con estado financiero</th> : null}</tr></thead>
              <tbody>
                {Object.entries(data.sectors.sections as Record<string, Json>).map(([k, s]) => (
                  <tr key={k}><th scope="row">{k} · {cleanLabel(s.label)}</th>
                    <td>{formatDecimal(s.reess?.employment)}</td>
                    <td>{s.reess?.wage ? `US$ ${formatDecimal(s.reess.wage)}` : "Sin dato"}</td>
                    {data.sectors.scvs_year ? <td>{formatDecimal(s.scvs?.companies ?? null)}</td> : null}</tr>
                ))}
              </tbody>
            </table>
          </div>
          <Source>{data.sectors.scvs_year ? "Fuentes distintas, periodos distintos: se muestran juntas, no se combinan." : "Empleo y salario del REESS (INEC) por sección de actividad."}</Source>
        </Section>
      )}
    </div>
  );
}

// 039-A: organizaciones sociales sin fines de lucro (SUIOS y complementos).
function Bars({ entries, total, label }: { entries: [string, number][]; total: number; label: (k: string) => string }) {
  return (
    <ul className={ob.bars}>
      {entries.map(([k, v]) => (
        <li key={k}><span>{label(k)}</span><span className={ob.bar} style={{ "--w": total ? v / total : 0 } as CSSProperties} /><strong>{formatDecimal(v)}</strong></li>
      ))}
    </ul>
  );
}

function SocialPanorama({ o }: { o: Json }) {
  const byType = Object.entries((o.by_type ?? {}) as Record<string, number>).sort((a, b) => b[1] - a[1]);
  const byStatus = Object.entries((o.by_status ?? {}) as Record<string, number>).sort((a, b) => b[1] - a[1]);
  const byInst = Object.entries((o.by_institution ?? {}) as Record<string, number>).slice(0, 8);
  const total = Number(o.organizations ?? 0);
  const link = o.linking ?? {};
  const linked = Number(link.linked_ruc_suios ?? 0) + Number(link.linked_ruc_sdh2022 ?? 0);
  return (
    <Section title="Organizaciones sociales" aside={<span className={rk.note}>SUIOS · exportación del {o.version}</span>}>
      <div className={rk.stats}>
        <StatCard value={formatCompact(total)} label="Organizaciones sociales en el SUIOS (todos los estados)" glyph="list" hint={formatDecimal(total)} />
        <StatCard value={formatCompact(o.by_status?.registered ?? null)} label="En estado «Registrada»" hint={formatDecimal(o.by_status?.registered ?? null)} />
        <StatCard value={formatCompact(o.with_ruc ?? null)} label="Con RUC institucional en el SUIOS" hint={total ? `${formatPct((Number(o.with_ruc) / total) * 100)} (derivado por THEMIS)` : undefined} />
        <StatCard value={formatCompact(linked)} label="Enlazadas con el SRI por RUC exacto" hint={formatDecimal(linked)} />
      </div>
      <div className={rk.twoCols}>
        <div className={ob.chartBox}>
          <h3 className={ob.chartTitle}>Tipo de organización <small>clasificación oficial del SUIOS</small></h3>
          <Bars entries={byType} total={total} label={(k) => ORG_TYPE_LABEL[k] ?? k} />
        </div>
        <div className={ob.chartBox}>
          <h3 className={ob.chartTitle}>Estado registral <small>no equivale al estado tributario</small></h3>
          <Bars entries={byStatus} total={total} label={(k) => REG_STATUS_LABEL[k] ?? k} />
        </div>
      </div>
      <div className={ob.chartBox}>
        <h3 className={ob.chartTitle}>Institución que otorgó la personalidad jurídica <small>las ocho con más registros</small></h3>
        <Bars entries={byInst} total={total} label={(k) => titleCase(k)} />
      </div>
      <Source>Fuente: Ministerio de Gobierno, SUIOS, exportación oficial del directorio público, una por institución
        ({formatDecimal(Object.keys(o.by_institution ?? {}).length)} con organizaciones y {formatDecimal(o.institutions_without_records?.length ?? null)} sin registros).
        Recuento oficial sin filtros: {formatDecimal(o.directory_total ?? null)}; filas exportadas: {formatDecimal(o.exported_rows ?? null)}
        {o.gap ? ` (diferencia de ${formatDecimal(o.gap)} sin explicar por la fuente; no se completa)` : ""}. {formatDecimal(o.unlocated ?? null)} organizaciones
        sin provincia asignada («NO DEFINIDO»). Complementos: registro histórico SDH (agosto de 2022, {formatDecimal(o.sdh?.organizations ?? null)} organizaciones) y
        {" "}{formatDecimal(o.sgdpn?.acts ?? null)} actos de la SGDPN ({o.sgdpn?.first} a {o.sgdpn?.last}). Un registro ausente no se cuenta como cero
        ni indica irregularidad.</Source>
    </Section>
  );
}

const REGIME: Readonly<Record<string, string>> = {
  publica: "Pública", privada: "Privada", independientes: "Independientes", semi_contributivo: "Semicontributivo",
  voluntarios_ecuador: "Voluntarios en Ecuador", voluntarios_exterior: "Voluntarios en el exterior",
};
const SEGMENT: Readonly<Record<string, string>> = { "1": "Microempresa", "2": "Pequeña", "3": "Mediana", "4": "Grande", "0": "No definido" };

function cleanLabel(s: string | undefined): string {
  return (s ?? "").replace(/\s+/g, " ").replace(/\.$/, "");
}

// ---------------------------------------------------------------------------------------------
// Explorador territorial

const HEAT_BINS: readonly HeatBin[] = [0, 1, 2, 3, 4, "insufficient", "none"];

function TerritoryView({ data, nameOf, compare, onCompare, onCompanies }: {
  data: Loaded; nameOf: NameOf; compare: readonly string[];
  onCompare: (c: string) => void; onCompanies: (province: string, canton?: string) => void;
}) {
  const t = data.territory;
  const indicators = useMemo(() => t?.indicators ?? [], [t]);
  const [indId, setIndId] = useState(indicators[0]?.id ?? "");
  const ind = indicators.find((x) => x.id === indId) ?? indicators[0];
  const [year, setYear] = useState<string | undefined>(undefined);
  const [province, setProvince] = useState<string | undefined>(undefined);
  const [canton, setCanton] = useState<string | undefined>(undefined);
  const [level, setLevel] = useState<"national" | "province">("national");
  const [search, setSearch] = useState("");
  const map = data.map;

  const provValues = useMemo(() => {
    const m = new Map<string, TerritoryValue>();
    if (t && ind) for (const code of Object.keys(t.provinces)) m.set(code, territoryValue(t.provinces[code], ind, year));
    return m;
  }, [t, ind, year]);
  const cantonValues = useMemo(() => {
    const m = new Map<string, TerritoryValue>();
    if (t && ind && province && ind.level === "canton") {
      for (const [code, u] of Object.entries(t.cantons)) if (code.startsWith(province)) m.set(code, territoryValue(u, ind));
    }
    return m;
  }, [t, ind, province]);
  if (!t || !ind) return <p className={rk.problem}>Sin datos territoriales en esta construcción.</p>;

  const binProvince = quintileBins(provValues);
  const binCanton = quintileBins(cantonValues);
  const cantonGrid = province && map ? map.provinces[province] : undefined;
  const showCantons = level === "province" && cantonGrid !== undefined;
  const focus = showCantons && canton ? canton : province;
  const focusValue = focus ? (focus.length === 2 ? provValues.get(focus) : cantonValues.get(focus)) : undefined;
  const ranges = quintileRanges(showCantons ? cantonValues : provValues);
  const fmt = (v: number) => ind.kind === "count" ? formatDecimal(Math.round(v)) : formatPct(v);

  const units = [
    ...Object.entries(t.provinces).map(([code, u]) => ({ code, name: u.name ?? code, parent: null as string | null })),
    ...Object.entries(t.cantons).map(([code, u]) => ({ code, name: u.name ?? code, parent: u.province ?? code.slice(0, 2) })),
  ];
  const q = fold(search);
  const matches = q ? units.filter((u) => fold(u.name).includes(q) || u.code.startsWith(q)).slice(0, 8) : [];
  const pick = (code: string) => {
    if (code.length === 2) { setProvince(code); setLevel("national"); setCanton(undefined); }
    else { setProvince(code.slice(0, 2)); setLevel("province"); setCanton(code); }
    setSearch("");
  };
  const valueLabel = (v: TerritoryValue | undefined) => !v || v.value === null ? "Sin dato"
    : v.lowPrecision ? `${v.display} · precisión baja` : v.display;

  return (
    <div className={rk.view}>
      <div className={rk.toolbar}>
        <div className={rk.controls}>
          <label className={rk.control}>
            <span>Indicador</span>
            <select value={ind.id} onChange={(e) => { setIndId(e.target.value); setYear(undefined); setCanton(undefined); }}>
              {(["ENEMDU-A", "REESS", "SCVS", "SRI", "SUIOS"] as const).filter((src) => indicators.some((x) => x.source === src)).map((src) => (
                <optgroup key={src} label={SOURCE_GROUP[src]}>
                  {indicators.filter((x) => x.source === src).map((x) => <option key={x.id} value={x.id}>{x.label}</option>)}
                </optgroup>
              ))}
            </select>
          </label>
          {ind.years && (
            <label className={rk.control}>
              <span>Año</span>
              <select value={year ?? ind.period} onChange={(e) => setYear(e.target.value)}>
                {[...ind.years].reverse().map((y) => <option key={y} value={y}>{y}</option>)}
              </select>
            </label>
          )}
        </div>
        <p className={rk.note}>{ind.unit} · {ind.source} · {year ?? ind.period}{ind.period_status ? ` · ${STATUS_LABEL[ind.period_status] ?? ind.period_status}` : ""}
          {ind.kind === "count" ? " · recuento absoluto, no tasa" : ""}</p>
      </div>

      <div className={rk.mapLayout}>
        <div>
          <div className={rk.search}>
            <label htmlFor="obs-territory-search">Buscar provincia o cantón</label>
            <input id="obs-territory-search" type="search" value={search} autoComplete="off" placeholder="Por ejemplo, Loja o Cuenca"
              onChange={(e) => setSearch(e.target.value)} />
            {q && (
              <ul className={rk.searchList} aria-label="Territorios encontrados">
                {matches.length === 0 && <li className={rk.muted}>Sin coincidencias.</li>}
                {matches.map((u) => (
                  <li key={u.code}><button type="button" onClick={() => pick(u.code)}>
                    <Glyph name="pin" /> {titleCase(u.name)}{u.parent && <small> · {nameOf(u.parent)}</small>}
                  </button></li>
                ))}
              </ul>
            )}
          </div>
          {map ? (
            <>
              <div className={rk.mapHead}>
                {showCantons
                  ? <button type="button" className={rk.ghost} onClick={() => { setLevel("national"); setCanton(undefined); }}><Glyph name="back" /> Ecuador</button>
                  : <span className={rk.note}>Ecuador · 24 provincias y Galápagos</span>}
                <span className={rk.note}>{ind.label}</span>
              </div>
              {showCantons && cantonGrid ? (
                <HeatMap key={`p-${province}`} layers={[{ grid: cantonGrid, x: 0, y: 0 }]} binOf={binCanton}
                  selected={canton} nameOf={nameOf} label={(c) => valueLabel(cantonValues.get(c))} onSelect={setCanton} />
              ) : (
                <HeatMap key="national" layers={[
                  { grid: map.inset, x: 0, y: 0, caption: "Galápagos" },
                  { grid: map.national, x: map.inset.width + 3, y: 0 },
                ]} binOf={binProvince} selected={province} nameOf={nameOf}
                label={(c) => valueLabel(provValues.get(c))} onSelect={(c) => { setProvince(c); setCanton(undefined); }} />
              )}
              <ul className={rk.heatLegend} aria-label="Leyenda del mapa">
                {HEAT_BINS.map((b) => {
                  const r = typeof b === "number" ? ranges[b] : undefined;
                  if (typeof b === "number" && !r) return null;
                  return (
                    <li key={String(b)}><span className={rk.heatSwatch} data-bin={b} />
                      {typeof b === "number" ? `${fmt(r![0])} – ${fmt(r![1])}` : b === "insufficient"
                        ? `Precisión baja (CV > 15 %, convención THEMIS)` : showCantons && ind.level !== "canton" ? "Sin dato cantonal" : "Sin dato"}</li>
                  );
                })}
              </ul>
              <p className={rk.attribution}>{map.attribution} · Tramos: quintiles de los territorios con dato (no son umbrales normativos).</p>
            </>
          ) : <p className={rk.problem}>El mapa no está disponible (falta la carpeta de custodia o la huella no coincide). Use el buscador o la tabla.</p>}
        </div>

        <aside className={rk.infoPanel} aria-live="polite">
          {focus ? (
            <div className={rk.territory}>
              <p className={rk.kicker}>{focus.length === 2 ? "Provincia" : `Cantón · ${nameOf(focus.slice(0, 2))}`}</p>
              <h3 className={rk.territoryName}>{nameOf(focus)}</h3>
              <div className={rk.focusIndicator}>
                <span>{ind.label}</span>
                <strong className={ob.big}>{focusValue && focusValue.value !== null ? focusValue.display : "Sin dato"}</strong>
                {focusValue?.estimate?.low && (
                  <span className={rk.note}>Intervalo de confianza al 95 %: {formatPct(focusValue.estimate.low)} – {formatPct(focusValue.estimate.high)} ·
                    CV {formatDecimal(focusValue.estimate.cv)} %</span>
                )}
                {focusValue?.note && <span className={rk.note}>{focusValue.note}</span>}
                {focus.length === 4 && ind.level !== "canton" && <span className={rk.note}>Este indicador no se publica por cantón.</span>}
              </div>
              <TerritoryFacts unit={focus.length === 2 ? t.provinces[focus] : t.cantons[focus]} suios={Boolean(t.national?.suios)} />
              <div className={rk.actions}>
                {!showCantons && map?.provinces[focus] && (
                  <button type="button" className={rk.primary} onClick={() => setLevel("province")}><Glyph name="map" /> Ver cantones</button>
                )}
                {focus.length === 2 && (
                  <button type="button" className={rk.ghost} aria-pressed={compare.includes(focus)}
                    disabled={!compare.includes(focus) && compare.length >= MAX_COMPARE} onClick={() => onCompare(focus)}>
                    <Glyph name="compare" /> {compare.includes(focus) ? "Quitar del comparador" : "Comparar"}
                  </button>
                )}
                <button type="button" className={rk.ghost} onClick={() => onCompanies(focus.slice(0, 2), focus.length === 4 ? focus : undefined)}>
                  <Glyph name="list" /> Ver organizaciones
                </button>
              </div>
            </div>
          ) : (
            <div className={rk.empty}><Glyph name="pin" className={rk.emptyGlyph} /><p>Elija una provincia en el mapa, el buscador o la tabla.</p></div>
          )}
        </aside>
      </div>

      {showCantons && province && (
        <details className={rk.details} open>
          <summary>Tabla de cantones de {nameOf(province)} · {ind.label}</summary>
          <div className={rk.tableWrap}>
            <table className={rk.table}>
              <thead><tr><th scope="col">Cantón</th><th scope="col">Valor</th></tr></thead>
              <tbody>
                {Object.keys(t.cantons).filter((c) => c.startsWith(province)).sort().map((code) => (
                  <tr key={code}>
                    <th scope="row"><button type="button" className={rk.link} onClick={() => setCanton(code)}>{nameOf(code)}</button></th>
                    <td>{ind.level === "canton" ? valueLabel(cantonValues.get(code)) : "Sin dato cantonal"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      )}
      <details className={rk.details}>
        <summary>Tabla de provincias · {ind.label}</summary>
        <div className={rk.tableWrap}>
          <table className={rk.table}>
            <thead><tr><th scope="col">Provincia</th><th scope="col">Valor</th>{ind.estimate && <><th scope="col">IC 95 %</th><th scope="col">CV</th></>}</tr></thead>
            <tbody>
              {Object.keys(t.provinces).sort().map((code) => {
                const v = provValues.get(code);
                return (
                  <tr key={code}>
                    <th scope="row"><button type="button" className={rk.link} onClick={() => pick(code)}>{nameOf(code)}</button></th>
                    <td>{valueLabel(v)}</td>
                    {ind.estimate && <><td>{v?.estimate?.low ? `${formatDecimal(v.estimate.low)} – ${formatDecimal(v.estimate.high)}` : "—"}</td><td>{v?.estimate?.cv ? `${formatDecimal(v.estimate.cv)} %` : "—"}</td></>}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </details>
      <Source>ENEMDU anual: estimaciones de encuesta con intervalo y coeficiente de variación publicados por el INEC, con
        representatividad provincial. REESS: registros administrativos por provincia del empleador.{t.national?.scvs ? " SCVS: provincia del domicilio." : ""}
        SRI: provincia y cantón del establecimiento matriz.{t.national?.suios ? " SUIOS: provincia y cantón registrados de la organización social; las organizaciones sin provincia («NO DEFINIDO») no se reparten." : ""} Un
        territorio sin registros se muestra «Sin dato» (no cero).
        2020 no tiene ENEMDU anual comparable.</Source>
    </div>
  );
}

const SOURCE_GROUP: Readonly<Record<string, string>> = {
  "ENEMDU-A": "INEC · ENEMDU anual (estimaciones)", REESS: "INEC · REESS (registros)", SCVS: "SCVS · compañías", SRI: "SRI · RUC",
  SUIOS: "SUIOS · organizaciones sociales",
};

function TerritoryFacts({ unit, suios }: { unit: TerritoryDoc["provinces"][string] | undefined; suios: boolean }) {
  if (!unit) return null;
  const rows: [string, string][] = [];
  if (unit.reess) {
    rows.push(["Empleo registrado (REESS)", formatDecimal(unit.reess.latest ?? null)]);
    rows.push(["Plazas registradas (REESS)", formatDecimal(unit.reess.jobs_latest ?? null)]);
  }
  if (unit.scvs) rows.push(["Compañías SCVS (domicilio)", formatDecimal(unit.scvs.companies ?? null)]);
  if (unit.sri) {
    rows.push(["Sociedades activas (SRI)", formatDecimal(unit.sri.active ?? null)]);
    if (unit.sri.open_establishments !== undefined) rows.push(["Establecimientos abiertos de sociedades (SRI)", formatDecimal(unit.sri.open_establishments ?? null)]);
  }
  const o = unit.suios;
  if (o) {
    rows.push(["Organizaciones sociales (SUIOS, todos los estados)", formatDecimal(o.all ?? null)]);
    rows.push(["En estado «Registrada» (SUIOS)", formatDecimal(o.registered ?? null)]);
    if (o.linked !== undefined) rows.push(["Enlazadas por RUC exacto con el SRI o la SCVS", formatDecimal(o.linked)]);
  } else if (suios) {
    rows.push(["Organizaciones sociales (SUIOS)", "Sin dato (sin registros en la fuente)"]);
  }
  if (rows.length === 0) return null;
  const types = Object.entries(o?.by_type ?? {}).sort((a, b) => b[1] - a[1]);
  const insts = Object.entries(o?.by_institution ?? {}).slice(0, 5);
  return (
    <>
      <ul className={rk.allIndicators}>
        {rows.map(([k, v]) => <li key={k}><span>{k}</span><strong>{v}</strong></li>)}
      </ul>
      {types.length > 0 && (
        <details className={rk.details}>
          <summary>Organizaciones sociales por tipo e institución de registro</summary>
          <Bars entries={types} total={o?.all ?? 0} label={(k) => ORG_TYPE_LABEL[k] ?? k} />
          <Bars entries={insts} total={o?.all ?? 0} label={(k) => titleCase(k)} />
        </details>
      )}
    </>
  );
}

// ---------------------------------------------------------------------------------------------
// Explorador empresarial

interface SearchResult {
  readonly total: number;
  readonly page: number;
  readonly pages: number;
  readonly rows: readonly Cell[][];
  readonly meta: {
    scvs_year: number | null; sri_version: string | null; employees_warning: number | null; segments: Record<string, string>;
    suios_version: string | null; institutions: string[];
  };
}

function queryString(q: CompanyQuery): string {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(q)) if (v !== "" && !(k === "page" && v === 1) && !(k === "sort" && v === "name")) p.set(k, String(v));
  return p.toString();
}

function CompaniesView({ avail, query, onQuery, nameOf, territory, sectors, compare, onOpen, onCompare }: {
  avail: ReadonlySet<string>; query: CompanyQuery; onQuery: (q: CompanyQuery) => void; nameOf: NameOf;
  territory: TerritoryDoc | null; sectors: Json; compare: readonly string[];
  onOpen: (id: string) => void; onCompare: (id: string) => void;
}) {
  const [text, setText] = useState(query.q);
  const [result, setResult] = useState<SearchResult | null | undefined>(undefined);
  const [institutions, setInstitutions] = useState<string[]>([]);
  const qs = queryString(query);
  useEffect(() => {
    let alive = true;
    setResult(undefined);
    void getJson(`/observatory/companies?${qs}`).then((r) => {
      if (!alive) return;
      setResult(r);
      if (r?.meta?.institutions?.length) setInstitutions(r.meta.institutions);
    });
    return () => { alive = false; };
  }, [qs]);
  const set = (patch: Partial<CompanyQuery>) => onQuery({ ...query, page: 1, ...patch });
  const provinces = Object.keys(territory?.provinces ?? {}).sort();
  const cantons = query.province ? Object.keys(territory?.cantons ?? {}).filter((c) => c.startsWith(query.province)).sort() : [];
  const sections = Object.entries((sectors?.sections ?? {}) as Record<string, Json>);
  const scvs = avail.has("SCVS");
  const suios = avail.has("SUIOS");

  return (
    <div className={rk.view}>
      <form className={rk.filters} role="search" onSubmit={(e) => { e.preventDefault(); set({ q: text }); }}>
        <label className={`${rk.control} ${rk.wide}`}>
          <span>Razón social o RUC</span>
          <input type="search" value={text} maxLength={80} placeholder="Nombre o los primeros dígitos del RUC" onChange={(e) => setText(e.target.value)} />
        </label>
        <label className={rk.control}><span>Provincia</span>
          <select value={query.province} onChange={(e) => set({ province: e.target.value, canton: "" })}>
            <option value="">Todas</option>
            {provinces.map((c) => <option key={c} value={c}>{nameOf(c)}</option>)}
          </select>
        </label>
        <label className={rk.control}><span>Cantón</span>
          <select value={query.canton} disabled={!query.province} onChange={(e) => set({ canton: e.target.value })}>
            <option value="">Todos</option>
            {cantons.map((c) => <option key={c} value={c}>{nameOf(c)}</option>)}
          </select>
        </label>
        <label className={rk.control}><span>Sección CIIU</span>
          <select value={query.section} onChange={(e) => set({ section: e.target.value })}>
            <option value="">Todas</option>
            {sections.map(([k, s]) => <option key={k} value={k}>{k} · {cleanLabel(s.label).slice(0, 40)}</option>)}
          </select>
        </label>
        {scvs && <label className={rk.control}><span>Segmento (SCVS)</span>
          <select value={query.segment} onChange={(e) => set({ segment: e.target.value })}>
            <option value="">Todos</option>
            {["1", "2", "3", "4"].map((k) => <option key={k} value={k}>{SEGMENT[k]}</option>)}
          </select>
        </label>}
        {(scvs || suios) && <label className={rk.control}><span>Tipo de organización</span>
          <select value={query.kind} onChange={(e) => set({ kind: e.target.value })}>
            <option value="">Todos</option>
            {ORG_TYPES.map((k) => <option key={k} value={k}>{ORG_TYPE_LABEL[k]}</option>)}
          </select>
        </label>}
        {(scvs || suios) && <label className={rk.control}><span>Fuente</span>
          <select value={query.source} onChange={(e) => set({ source: e.target.value as CompanyQuery["source"] })}>
            <option value="">Todas</option>
            <option value="both">SCVS y SRI</option>
            <option value="scvs">En la SCVS</option>
            <option value="sri">En el SRI</option>
            <option value="sri_only">Solo en el SRI</option>
            <option value="suios">En el SUIOS</option>
            <option value="suios_only">Solo en el SUIOS</option>
          </select>
        </label>}
        {(scvs || suios) && <label className={rk.control}><span>Cobertura de datos</span>
          <select value={query.coverage} onChange={(e) => set({ coverage: e.target.value as CompanyQuery["coverage"] })}>
            <option value="">Toda</option>
            <option value="single">Una sola fuente</option>
            <option value="multi">Varias fuentes (RUC exacto)</option>
            <option value="candidate">Coincidencia pendiente de confirmación</option>
          </select>
        </label>}
        {suios && <label className={rk.control}><span>Estado registral (SUIOS)</span>
          <select value={query.reg} onChange={(e) => set({ reg: e.target.value })}>
            <option value="">Todos</option>
            {Object.entries(REG_STATUS_LABEL).filter(([k]) => k !== "other").map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </label>}
        {suios && <label className={rk.control}><span>Institución de registro (SUIOS)</span>
          <select value={query.inst} onChange={(e) => set({ inst: e.target.value })}>
            <option value="">Todas</option>
            {institutions.map((name, i) => <option key={name} value={String(i)}>{titleCase(name).slice(0, 48)}</option>)}
          </select>
        </label>}
        <label className={rk.control}><span>Estado en el RUC</span>
          <select value={query.status} onChange={(e) => set({ status: e.target.value })}>
            <option value="">Todos</option>
            <option value="active">Activo</option>
            <option value="inactive">Pasivo</option>
            <option value="suspended">Suspendido</option>
          </select>
        </label>
        <label className={rk.control}><span>Orden</span>
          <select value={query.sort} onChange={(e) => set({ sort: e.target.value as CompanyQuery["sort"] })}>
            <option value="name">Razón social</option>
            {scvs && <option value="revenue">Ingresos por ventas declarados</option>}
            {scvs && <option value="employees">Empleados declarados</option>}
          </select>
        </label>
        <button type="submit" className={rk.primary}>Buscar</button>
      </form>

      {result === undefined && <p className={rk.loading}>Buscando…</p>}
      {result === null && <p className={rk.problem}>El índice de organizaciones no está disponible.</p>}
      {result && (
        <>
          <p className={rk.resultCount} aria-live="polite"><strong>{formatDecimal(result.total)}</strong> organizaciones · página {result.page} de {formatDecimal(result.pages)}</p>
          <ul className={rk.results}>
            {result.rows.map((r, n) => {
              const id = String(r[COL.id]);
              return (
                <li key={id} className={rk.result} style={{ "--i": n } as CSSProperties}>
                  <button type="button" className={rk.resultMain} onClick={() => onOpen(id)}>
                    <span className={rk.resultName}>{String(r[COL.name])}</span>
                    <span className={rk.resultMeta}>
                      {r[COL.ruc] ? `RUC ${r[COL.ruc]}` : "RUC no disponible"} · {nameOf(r[COL.province] as string)}
                      {r[COL.canton] ? ` · ${nameOf(r[COL.canton] as string)}` : ""}{r[COL.section] ? ` · CIIU ${r[COL.section]}` : ""}
                    </span>
                  </button>
                  <span className={ob.resultFacts}>
                    <span>{sourcesLabel(r[COL.sources])}</span>
                    {r[COL.kind] && r[COL.kind] !== "no_determinado" && <span>{ORG_TYPE_LABEL[String(r[COL.kind])]}</span>}
                    {r[COL.regStatus] && <span>SUIOS: {(REG_STATUS_LABEL[String(r[COL.regStatus])] ?? "").toLowerCase()}</span>}
                    {r[COL.link] === "candidate" && <span className={ob.candidateTag}>Coincidencia pendiente de confirmación</span>}
                    {r[COL.sriStatus] && <span>RUC {SRI_STATUS_LABEL[String(r[COL.sriStatus])].toLowerCase()}</span>}
                    {r[COL.segment] && <span>{SEGMENT[String(r[COL.segment])]}</span>}
                    {r[COL.year] && <span>Ventas {r[COL.year]}: {formatMoney(r[COL.revenue] as string | null)}</span>}
                    {r[COL.employees] !== null && (
                      <span>Empleados declarados: {formatDecimal(r[COL.employees])}
                        {result.meta.employees_warning !== null && Number(r[COL.employees]) > result.meta.employees_warning
                          ? " · posible error de captura en la fuente" : ""}</span>
                    )}
                  </span>
                  <label className={rk.compareToggle}>
                    <input type="checkbox" checked={compare.includes(id)} disabled={!compare.includes(id) && compare.length >= MAX_COMPARE}
                      onChange={() => onCompare(id)} /> Comparar
                  </label>
                </li>
              );
            })}
          </ul>
          {result.total === 0 && <p className={rk.muted}>Sin organizaciones con estos filtros.</p>}
          <div className={ob.pager}>
            <button type="button" className={rk.ghost} disabled={result.page <= 1} onClick={() => onQuery({ ...query, page: result.page - 1 })}><Glyph name="back" /> Anterior</button>
            <span className={rk.note}>Página {result.page} de {formatDecimal(result.pages)}</span>
            <button type="button" className={rk.ghost} disabled={result.page >= result.pages} onClick={() => onQuery({ ...query, page: result.page + 1 })}>Siguiente <Glyph name="plus" /></button>
          </div>
          {!scvs && !suios ? (
            <Source>Sociedades del Catastro RUC del SRI, versión {result.meta.sri_version}; no incluye personas naturales. El cantón
              es el del establecimiento matriz. Es información registral: no evalúa a las organizaciones ni permite inferir incumplimientos.</Source>
          ) : <Source>SCVS: compañías y último estado financiero publicado ({result.meta.scvs_year}). SRI: sociedades del RUC,
            versión {result.meta.sri_version}. SUIOS: organizaciones sociales, exportación del {result.meta.suios_version ?? "—"}.
            Enlace solo por RUC exacto y único; una organización del SUIOS sin RUC queda como registro separado y las coincidencias por
            denominación idéntica solo se señalan como pendientes, nunca se fusionan. El cantón procede del establecimiento matriz del
            SRI o, si solo está en el SUIOS, del registro del SUIOS. Las cifras son declaradas; no se infiere ningún incumplimiento.</Source>}
        </>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------
// Fichas

function useDetail(id: string | null): CompanyDetail | null | undefined {
  const [detail, setDetail] = useState<{ id: string; d: CompanyDetail | null } | null>(null);
  useEffect(() => {
    if (!id) return;
    let alive = true;
    void getJson(`/observatory/companies/${encodeURIComponent(id)}`).then((d) => { if (alive) setDetail({ id, d }); });
    return () => { alive = false; };
  }, [id]);
  if (!id) return null;
  return detail?.id === id ? detail.d : undefined;
}

function SheetView({ avail, publicSite, id, nameOf, validation, sectors, periods, downloads, inCompare, compareFull, onCompare, onSearch, onOpen }: {
  avail: ReadonlySet<string>; publicSite: boolean; id: string | null; nameOf: NameOf; validation: Record<string, string | null>; sectors: Json;
  periods: Record<string, string | null>; downloads: Record<string, string | null>;
  inCompare: boolean; compareFull: boolean; onCompare: () => void; onSearch: () => void; onOpen: (id: string) => void;
}) {
  const d = useDetail(id);
  if (!id) {
    return (
      <div className={rk.empty}>
        <Glyph name="pin" className={rk.emptyGlyph} />
        <p>Elija una organización {publicSite ? "en el directorio" : "en el explorador empresarial"} para ver su ficha.</p>
        <button type="button" className={rk.primary} onClick={onSearch}><Glyph name="list" /> Ir al explorador</button>
      </div>
    );
  }
  if (d === undefined) return <p className={rk.loading}>Cargando ficha…</p>;
  if (d === null) return <p className={rk.problem}>No se encontró la ficha.</p>;
  const s = d.scvs;
  const r = d.sri;
  const o = d.suios;
  // 056: ninguna construcción trae todavía el bloque laboral; sin él, «Sin información suficiente».
  const labour = labourBlock((d as { labour?: unknown }).labour);
  const evidence = evidenceOf(d, {
    scvsYear: periods.SCVS ? Number(periods.SCVS) : null, sriVersion: periods.SRI ?? null,
    suiosVersion: periods.SUIOS ?? null, employeesWarning: 100_000, validation, available: avail,
  });
  const timeline = timelineOf(d, {
    sriVersion: periods.SRI ?? null, scvsYear: periods.SCVS ? Number(periods.SCVS) : null,
    suiosVersion: periods.SUIOS ?? null, sdhCut: periods["SDH-OS"] ?? null, downloads,
  });
  const family = sheetFamily(d);
  const kind = orgKindOf(d);
  const section = s?.section ?? (r?.ciiu && /^[A-U]/.test(r.ciiu) ? r.ciiu[0] : null);
  const ruc = detailRuc(d);
  const sources = [s ? "SCVS" : null, r ? "SRI" : null, o ? "SUIOS" : null].filter(Boolean).join(" · ");
  const ciiu = s?.ciiu ?? r?.ciiu ?? null;

  // Ubicación: una sola línea si las fuentes coinciden; si difieren, cada una con su concepto.
  const places: [string, string][] = [];
  if (r?.province) places.push(["matriz (SRI)", `${nameOf(r.province)}${r.canton ? ` · ${nameOf(r.canton)}` : ""}`]);
  if (o?.province) places.push(["sede registrada (SUIOS)", `${nameOf(o.province)}${o.canton ? ` · ${nameOf(o.canton)}` : ""}`]);
  if (s?.province) places.push(["domicilio (SCVS)", nameOf(s.province)]);
  const samePlace = places.length > 0 && places.every(([, v]) => v.split(" · ")[0] === places[0][1].split(" · ")[0]);

  const head: [string, ReactNode][] = [];
  head.push(["Tipo de organización", kind === "mercantil"
    ? <>Sociedad mercantil{s ? <small> · {titleCase(s.type)}</small> : null}</>
    : o?.classification ?? ORG_TYPE_LABEL[kind]]);
  if (places.length) {
    head.push(["Ubicación", samePlace
      ? <>{places.reduce((a, b) => (b[1].length > a[1].length ? b : a))[1]} <small>({places.map(([k]) => k).join(", ")})</small></>
      : <>{places.map(([k, v]) => <span key={k} className={ob.line}>{v} <small>({k})</small></span>)}</>]);
  }
  if (ciiu) {
    head.push(["Actividad económica", <>{ciiu}{section && sectors?.sections?.[section] ? <small> · {cleanLabel(sectors.sections[section].label)}</small> : null}</>]);
  }
  if (r) head.push(["Estado tributario (SRI)", SRI_STATUS_LABEL[r.status]]);
  if (o) head.push(["Estado registral (SUIOS)", o.status_label ?? "Sin dato en la fuente"]);
  if (s?.segment) head.push(["Segmento (SCVS)", SEGMENT[s.segment]]);
  if (r) head.push(["Establecimientos abiertos / registrados", `${formatDecimal(r.open_establishments)} / ${formatDecimal(r.establishments)}`]);

  return (
    <div className={rk.view}>
      <section className={`${rk.section} ${ob.sheetHeader}`} aria-label="Ficha" data-family={family}>
        <div className={rk.sheetHead}>
          <div>
            <p className={rk.kicker}>{FAMILY_LABEL[family]} · {sources}</p>
            <h2 className={rk.sheetTitle}>{detailName(d)}</h2>
            <p className={ob.ids}>
              <span>{ruc ? <>RUC <strong>{ruc}</strong></> : "RUC no disponible en las fuentes"}</span>
              {o && <span>Código SUIOS <strong>{o.code}</strong></span>}
              {s && <span>Expediente SCVS <strong>{s.exp}</strong></span>}
            </p>
          </div>
          <button type="button" className={rk.ghost} aria-pressed={inCompare} disabled={!inCompare && compareFull} onClick={onCompare}>
            <Glyph name="compare" /> {inCompare ? "Quitar del comparador" : "Comparar"}
          </button>
        </div>
        <dl className={ob.headFacts}>
          {head.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}
        </dl>
      </section>

      {avail.has("SUIOS") && <LegalSection d={d} nameOf={nameOf} suiosVersion={periods.SUIOS ?? null} onOpen={onOpen} />}

      {timeline.length > 0 && (
        <Section title="Cronología institucional" aside={<span className={rk.note}>Solo fechas publicadas por fuentes oficiales</span>}>
          <ol className={ob.timeline}>
            {timeline.map((t) => (
              <li key={`${t.date}-${t.kind}-${t.label}`} data-kind={t.kind}>
                <time dateTime={t.date}>{t.date}</time>
                <span className={ob.timelineTag} data-kind={t.kind}>{TIMELINE_KIND_LABEL[t.kind]}</span>
                <span>{t.label}{t.historical ? <small> · histórico</small> : null}</span>
                <small className={ob.timelineSource}>{t.source}</small>
              </li>
            ))}
          </ol>
          <Source>Se distinguen la fecha del acontecimiento, la actualización registrada en la fuente, el corte o versión de la
            fuente y la fecha de descarga por THEMIS. No se añaden eventos ni fechas que las fuentes no publiquen; una fecha
            publicada no válida no aparece en la cronología.</Source>
        </Section>
      )}

      {s && (
        <Section title="Estados financieros" aside={<span className={rk.note}>Declarados a la SCVS · no auditados por THEMIS</span>}>
          {d.history && d.history.length > 0 ? (
            <div className={rk.tableWrap}>
              <table className={rk.table}>
                <thead><tr><th scope="col">Año fiscal</th><th scope="col">Ingresos por ventas</th><th scope="col">Utilidad</th><th scope="col">Activos</th><th scope="col">Patrimonio</th><th scope="col">Empleados declarados</th></tr></thead>
                <tbody>
                  {[...d.history].reverse().map((y) => (
                    <tr key={y.year}><th scope="row">{y.year}</th>
                      <td>{formatMoney(y.ingresos_ventas)}</td>
                      <td>{y.utilidad_neta !== null ? formatMoney(y.utilidad_neta) : y.utilidad_an_imp !== null ? `${formatMoney(y.utilidad_an_imp)} (antes de impuestos)` : "Sin dato"}</td>
                      <td>{formatMoney(y.activos)}</td><td>{formatMoney(y.patrimonio)}</td>
                      <td>{formatDecimal(y.employees)}{y.employees !== null && y.employees > 100_000 ? " ⚠" : ""}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : <p className={rk.muted}>Información ausente: la SCVS no publica estados financieros de esta compañía desde 2015 (no es cero).</p>}
          <Source>Un valor 0 es una cifra declarada; «Sin dato» es información ausente en la fuente. Los años sin estado
            financiero no aparecen. «Empleados declarados» no equivale a afiliados al IESS. Las cifras no permiten inferir
            incumplimientos.</Source>
        </Section>
      )}

      <div className={publicSite ? undefined : rk.twoCols}>
        <Section title="Indicadores laborales THEMIS">
          {labour.status === "published" ? (
            <ul className={ob.compactList}>
              {labour.indicators.map((i) => (
                <li key={i.key}><span>{i.label}</span>
                  <span>{i.share === null ? "Celda suprimida" : `${formatDecimal(i.share * 100)} % (base ${i.base})`}</span></li>
              ))}
            </ul>
          ) : (
            <>
              <p><strong>{LABOUR_INSUFFICIENT}</strong></p>
              <ul className={ob.compactList}>
                {STUDY_INDICATORS.map((k) => <li key={k}><span>{k}</span><span className={ob.pendingTag}>Sin información suficiente</span></li>)}
              </ul>
            </>
          )}
          <dl className={ob.compactList}>
            <div><dt>Evidencia aportada mediante R1</dt><dd>{labour.status === "published"
              ? "Agregada y publicada con control de divulgación"
              : "No se informa por debajo de 10 respuestas, para no revelar la participación de nadie"}</dd></div>
            <div><dt>Cobertura e incertidumbre</dt><dd>{labour.coverage && labour.uncertainty ? `${labour.coverage}; ${labour.uncertainty}` : "No calculadas"}</dd></div>
            <div><dt>Actualización</dt><dd>{labour.updatedOn ?? "Sin publicación"}</dd></div>
          </dl>
          <Source>{`Fuente: ${labour.source}. Metodología: ${labour.methodology}. Son declaraciones de participantes, no infracciones legalmente comprobadas, y no se publican testimonios individuales ni calificaciones de organizaciones. Los datos registrales de la ficha proceden de fuentes públicas oficiales.`}</Source>
        </Section>
        {!publicSite && <Section title="Componentes de evidencia">
          <div className={ob.disclosures}>
            {evidence.map((e) => (
              <details key={e.id} className={ob.disclosure} data-state={e.state}>
                <summary><span>{e.label}</span><span className={ob.shortTag} data-state={e.state}>{EVIDENCE_STATE_SHORT[e.state]}</span></summary>
                <p>{e.detail}</p>
              </details>
            ))}
          </div>
          <Source>Preparación para el análisis neutrosófico: cada componente se registra por separado, sin grados de verdad,
            indeterminación o falsedad ni puntuación global.</Source>
        </Section>}
      </div>

      <Section title="Estado de la información">
        <div className={ob.disclosures}>
          {informationStates(d).map((x) => (
            <details key={x.field} className={ob.disclosure} data-state={INFO_STATE[x.category]}>
              <summary><span>{x.field}</span><span className={ob.shortTag} data-state={INFO_STATE[x.category]}>{INFO_CATEGORY_LABEL[x.category]}</span></summary>
              <p>{x.detail}</p>
            </details>
          ))}
        </div>
        <Source>{publicSite
          ? "Qué tan completa es la información de cada campo en las fuentes publicadas. No es una puntuación, y la ausencia de un dato no indica ninguna irregularidad."
          : "Clasificación descriptiva por campo, preparada para investigaciones futuras sobre integración de fuentes e incertidumbre. No es una fórmula neutrosófica ni una puntuación, y la ausencia de un registro no prueba ninguna irregularidad."}</Source>
      </Section>
    </div>
  );
}

const FAMILY_LABEL: Readonly<Record<string, string>> = {
  mercantil: "Sociedad mercantil", social: "Organización social sin fines de lucro", tributaria: "Sociedad del registro tributario",
};

const INFO_STATE: Readonly<Record<string, string>> = {
  confirmed: "ok", absent: "missing", contradictory: "warning", not_comparable: "info", pending: "pending",
};

const SOURCE_NAME: Readonly<Record<string, string>> = {
  SRI: "SRI", SCVS: "SCVS", SUIOS: "SUIOS", OTRAS: "Otras instituciones",
};

/** 039-B: texto largo de la fuente en una sección de ancho completo; completo en un desplegable. */
function LongText({ title, text, origin }: { title: string; text: string | null | undefined; origin: ReactNode }) {
  const b = textBlock(text);
  if (!b) return null;
  return (
    <div className={ob.textBlock}>
      <h3>{title} <small>{origin}</small></h3>
      {b.long ? (
        <details className={ob.readMore}>
          <summary><span className={ob.preview}>{b.preview}</span><span className={ob.more}>Leer el texto completo</span></summary>
          <p>{b.text}</p>
        </details>
      ) : <p>{b.text}</p>}
      {b.truncated && <p className={rk.footnote}>Texto anómalamente extenso: se muestra hasta el límite de procesamiento; el original completo se conserva en la custodia.</p>}
    </div>
  );
}

// 039-A/039-B: información jurídica y registral (SUIOS y complementos), con el estado de cada fuente.
function LegalSection({ d, nameOf, suiosVersion, onOpen }: {
  d: CompanyDetail; nameOf: NameOf; suiosVersion: string | null; onOpen: (id: string) => void;
}) {
  const o = d.suios;
  const h = d.suios_2022;
  const other = otherInstitutionsState(d);
  const states = [...sourceStates(d), ...(other ? [other] : [])];
  const candidates = d.entity_candidates ?? d.suios_candidates ?? [];
  const total = d.entity_candidates_total ?? candidates.length;
  const facts: [string, ReactNode][] = [];
  if (o) {
    if (o.name !== detailName(d)) facts.push(["Denominación registrada (SUIOS)", o.name]);
    facts.push(["Institución que otorgó la personalidad jurídica", titleCase(o.institution)]);
    if (o.agreement) facts.push(["Número de acuerdo o registro", o.agreement]);
    facts.push(["Fecha del acuerdo o de constitución", o.date ?? (o.date_raw ? <>Fecha publicada no válida <small>(«{o.date_raw}», no se corrige)</small></> : "Sin dato en la fuente")]);
    if (!o.ruc) facts.push(["RUC en el SUIOS", RUC_NOTE[o.ruc_note] ?? "Sin dato"]);
    if (!o.province) facts.push(["Ubicación en el SUIOS", `Sin provincia asignada${o.location_note ? ` («${o.location_note}»)` : ""}`]);
    else if (!o.canton) facts.push(["Cantón en el SUIOS", `Sin código DPA (${nameOf(o.province)})`]);
    facts.push(["Vinculación con el SRI y la SCVS", d.suios_link ? LINK_LABEL[d.suios_link.basis] : "Sin vinculación por RUC: registro separado"]);
    facts.push(["Fuente", <>Ministerio de Gobierno, SUIOS <small>· exportación del {suiosVersion ?? "—"}</small></>]);
  }
  return (
    <Section title="Información jurídica y registral" aside={<span className={rk.note}>SRI · SCVS · SUIOS · otras instituciones oficiales</span>}>
      <ul className={ob.sourceStates} aria-label="Estado de cada fuente">
        {states.map((x) => (
          <li key={x.source} data-state={x.state}>
            <span className={ob.stateHead}><strong>{SOURCE_NAME[x.source]}</strong>
              <span className={ob.stateTag} data-state={x.state}>{SOURCE_STATE_LABEL[x.state]}</span></span>
            <span className={ob.stateDetail}>{x.detail}</span>
          </li>
        ))}
      </ul>
      {facts.length > 0 && (
        <dl className={ob.kv}>
          {facts.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}
        </dl>
      )}
      {o && <LongText title="Ámbito de acción" text={o.scope} origin={<>SUIOS · exportación del {suiosVersion ?? "—"}</>} />}
      {o && (h?.purpose
        ? <LongText title="Objeto social o fines" text={h.purpose} origin={<span className={ob.historic}>Registro histórico SDH · agosto de 2022</span>} />
        : <p className={rk.footnote}>Objeto social o fines: no disponible en la exportación vigente del SUIOS{h ? " ni en el registro histórico SDH de 2022" : ""}.</p>)}
      {o && h && (
        <details className={rk.details}>
          <summary>Registro histórico SDH (agosto de 2022), mismo código SUIOS</summary>
          <dl className={ob.kv}>
            <div><dt>Estado en 2022</dt><dd>{h.status_label ?? "Sin dato"}</dd></div>
            <div><dt>Institución en 2022</dt><dd>{h.institution ? titleCase(h.institution) : "Sin dato"}</dd></div>
            <div><dt>Clasificación en 2022</dt><dd>{h.classification ?? "Sin dato"}</dd></div>
            <div><dt>RUC en 2022</dt><dd>{h.ruc ?? RUC_NOTE[h.ruc_note] ?? "Sin dato"}</dd></div>
            {h.updated && <div><dt>Última actualización registrada</dt><dd>{h.updated}</dd></div>}
          </dl>
          <p className={rk.footnote}>Fuente: Secretaría de Derechos Humanos, datos abiertos (CC BY). Corte de 2022: no describe la situación vigente;
            el representante legal y la dirección publicados no se leen ni se guardan.</p>
        </details>
      )}
      {d.sgdpn_acts && d.sgdpn_acts.length > 0 && (
        <details className={rk.details}>
          <summary>Actos de la SGDPN con denominación idéntica ({formatDecimal(d.sgdpn_acts_total ?? d.sgdpn_acts.length)}) · pendientes de confirmación</summary>
          <ul className={ob.pending}>
            {d.sgdpn_acts.map((a) => (
              <li key={`${a.number}-${a.date}`}>{a.kind === "personeria" ? "Personería jurídica" : "Certificación de existencia legal"} · {a.number ?? "sin número"} · {a.date ?? "fecha no válida"}</li>
            ))}
          </ul>
          <p className={rk.footnote}>Secretaría de Gestión y Desarrollo de Pueblos y Nacionalidades (CC BY). Los actos no tienen RUC ni código: la
            coincidencia es solo por denominación normalizada y no se confirma. El asunto de cada acto no se guarda.</p>
        </details>
      )}
      {candidates.length > 0 && (
        <div className={ob.candidates}>
          <p><strong>Coincidencias pendientes de confirmación</strong> · misma denominación normalizada, sin identificador común
            {total > candidates.length ? ` (se muestran ${candidates.length} de ${formatDecimal(total)})` : ""}. No se fusionan: pueden ser entidades jurídicas distintas.</p>
          <ul className={ob.pending}>
            {candidates.map((c) => (
              <li key={c.id}>
                <button type="button" className={rk.link} onClick={() => onOpen(c.id)}>{c.name}</button>
                <small> · {c.ruc ? `RUC ${c.ruc}` : c.code ? `SUIOS ${c.code}` : "sin RUC"} · {nameOf(c.province)}{c.sources ? ` · ${sourcesLabel(c.sources)}` : ""}
                  {c.same_province === false ? " · otra provincia" : ""}</small>
              </li>
            ))}
          </ul>
        </div>
      )}
      {(d.homonyms_in_suios ?? 0) > 0 && (
        <p className={rk.footnote}>Hay {formatDecimal(d.homonyms_in_suios ?? 0)} organizaciones más en el SUIOS con la misma denominación normalizada y otro código:
          se mantienen como organizaciones distintas.</p>
      )}
      <Source>Información tal como la registran las instituciones. Estado tributario (SRI), situación societaria (SCVS) y estado
        registral (SUIOS) son registros distintos y no se combinan. Ninguna ausencia se interpreta como incumplimiento.</Source>
    </Section>
  );
}

const RUC_NOTE: Readonly<Record<string, string>> = {
  absent: "No registrado en la fuente",
  natural_form: "No utilizable (número con forma de RUC de persona natural; no se guarda)",
  malformed: "No utilizable (número publicado sin forma de RUC)",
  scientific: "No utilizable (publicado en notación científica)",
};

// ---------------------------------------------------------------------------------------------
// Comparador

function CompareView({ avail, publicSite, shown, orgs, terr, data, nameOf, onOrgs, onTerr, onOpen }: {
  avail: ReadonlySet<string>; publicSite: boolean; shown: readonly View[]; orgs: readonly string[]; terr: readonly string[]; data: Loaded; nameOf: NameOf;
  onOrgs: (l: string[]) => void; onTerr: (l: string[]) => void; onOpen: (id: string) => void;
}) {
  const [details, setDetails] = useState<Record<string, CompanyDetail | null>>({});
  useEffect(() => {
    let alive = true;
    for (const id of orgs) {
      if (id in details) continue;
      void getJson(`/observatory/companies/${encodeURIComponent(id)}`).then((d) => {
        if (alive) setDetails((prev) => ({ ...prev, [id]: d }));
      });
    }
    return () => { alive = false; };
  }, [orgs, details]);
  const t = data.territory;
  // 051: cada fila declara la fuente de la que depende; la construcción pública solo muestra las del SRI.
  const multi = avail.has("SCVS") || avail.has("SUIOS");
  const has = (src: string) => avail.has(src);
  const allRows: [string, (d: CompanyDetail) => string, boolean][] = [
    ["RUC", (d) => detailRuc(d) ?? "Sin dato", true],
    ["Fuentes", (d) => [d.scvs ? "SCVS" : null, d.sri ? "SRI" : null, d.suios ? "SUIOS" : null].filter(Boolean).join(", "), multi],
    ["Tipo de organización", (d) => d.suios?.classification ?? (d.scvs ? `Sociedad mercantil (${titleCase(d.scvs.type)})` : "Tipo no determinado"), multi],
    ["Estado registral (SUIOS)", (d) => d.suios?.status_label ?? "Sin registro en el SUIOS", has("SUIOS")],
    ["Institución de registro (SUIOS)", (d) => d.suios ? titleCase(d.suios.institution) : "—", has("SUIOS")],
    ["Provincia (SCVS / SRI / SUIOS)", (d) => `${d.scvs ? nameOf(d.scvs.province) : "—"} / ${d.sri ? nameOf(d.sri.province) : "—"} / ${d.suios ? nameOf(d.suios.province) : "—"}`, multi],
    ["Provincia (SRI)", (d) => d.sri ? nameOf(d.sri.province) : "—", !multi],
    ["Cantón (SRI)", (d) => d.sri ? nameOf(d.sri.canton) : "—", true],
    ["CIIU", (d) => d.scvs?.ciiu ?? d.sri?.ciiu ?? "Sin dato", true],
    ["Estado en el RUC", (d) => d.sri ? SRI_STATUS_LABEL[d.sri.status] : "Sin registro", true],
    ["Segmento", (d) => d.scvs?.segment ? SEGMENT[d.scvs.segment] : "Sin dato", has("SCVS")],
    ["Año del estado financiero", (d) => d.scvs?.year ? String(d.scvs.year) : "Sin dato", has("SCVS")],
    ["Ingresos por ventas", (d) => formatMoney(d.scvs?.ingresos_ventas), has("SCVS")],
    ["Activos", (d) => formatMoney(d.scvs?.activos), has("SCVS")],
    ["Empleados declarados", (d) => formatDecimal(d.scvs?.employees), has("SCVS")],
    ["Establecimientos abiertos", (d) => d.sri ? formatDecimal(d.sri.open_establishments) : "—", true],
    ["Indicadores laborales THEMIS", (d) => labourBlock((d as { labour?: unknown }).labour).status === "published" ? "Publicados (ver ficha)" : LABOUR_INSUFFICIENT, true],
  ];
  const rowsOrg = allRows.filter(([, , visible]) => visible);
  const withOrgs = shown.includes("companies") || shown.includes("sheet");
  const withTerr = shown.includes("territory");
  return (
    <div className={rk.view}>
      {withOrgs && <Section title="Organizaciones" aside={<span className={rk.note}>Hasta {MAX_COMPARE} · sin puntuación global</span>}>
        {orgs.length === 0 ? <p className={rk.muted}>Marque «Comparar» {publicSite ? "en el directorio" : "en el explorador empresarial"} o en una ficha.</p> : (
          <div className={rk.tableWrap}>
            <table className={rk.table}>
              <thead><tr><th scope="col">Dato</th>{orgs.map((id) => {
                const d = details[id];
                return (
                  <th key={id} scope="col">
                    <button type="button" className={rk.link} onClick={() => onOpen(id)}>{d ? detailName(d) : id}</button>
                    {" "}<button type="button" className={rk.iconButton} aria-label="Quitar" onClick={() => onOrgs(orgs.filter((x) => x !== id))}><Glyph name="close" /></button>
                  </th>
                );
              })}</tr></thead>
              <tbody>
                {rowsOrg.map(([label, f]) => (
                  <tr key={label}><th scope="row">{label}</th>{orgs.map((id) => <td key={id}>{details[id] ? f(details[id] as CompanyDetail) : "…"}</td>)}</tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Source>Se comparan datos oficiales dato a dato. No hay un índice general de cumplimiento ni una posición.</Source>
      </Section>}
      {withTerr && <Section title="Territorios" aside={<span className={rk.note}>Hasta {MAX_COMPARE} provincias</span>}>
        {terr.length === 0 || !t ? <p className={rk.muted}>Elija «Comparar» en el panel de una provincia del explorador territorial.</p> : (
          <div className={rk.tableWrap}>
            <table className={rk.table}>
              <thead><tr><th scope="col">Indicador</th>{terr.map((c) => (
                <th key={c} scope="col">{nameOf(c)} <button type="button" className={rk.iconButton} aria-label="Quitar" onClick={() => onTerr(terr.filter((x) => x !== c))}><Glyph name="close" /></button></th>
              ))}</tr></thead>
              <tbody>
                {t.indicators.filter((i) => i.level === "province" || i.level === "canton").map((ind: IndicatorMeta) => (
                  <tr key={ind.id}><th scope="row">{ind.label} <small className={rk.muted}>({ind.source} {ind.period})</small></th>
                    {terr.map((c) => {
                      const v = territoryValue(t.provinces[c], ind);
                      return <td key={c}>{v.value === null ? "Sin dato" : v.lowPrecision ? `${v.display} · precisión baja` : v.display}</td>;
                    })}</tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------
// Fuentes y actualizaciones

function SourcesView({ sources, publicSite = false }: { sources: Json; publicSite?: boolean }) {
  const list: Json[] = sources?.sources ?? [];
  return (
    <div className={rk.view}>
      <Section title="Fuentes oficiales" aside={<span className={rk.note}>{publicSite
        ? "Solo se publican fuentes con licencia abierta, con su atribución"
        : "Descarga autorizada en los PROMPT 039 y 039-A · solo portales oficiales"}</span>}>
        <ul className={ob.sourceList}>
          {list.map((s) => (
            <li key={s.code} className={ob.sourceCard} data-exposure={s.exposure}>
              <header>
                <strong>{s.institution}</strong>
                <span className={ob.tag} data-exposure={s.exposure}>{publicSite ? "Publicada con atribución" : EXPOSURE_LABEL[s.exposure] ?? s.exposure}</span>
              </header>
              <p>{s.title}</p>
              <dl className={ob.facts}>
                <div><dt>Periodo estadístico</dt><dd>{s.processing?.period ?? "—"} <small>({s.processing?.period_kind ?? "—"})</small></dd></div>
                <div><dt>Descargado</dt><dd>{(s.acquisition?.last_download ?? "—").slice(0, 10)}</dd></div>
                <div><dt>Publicado en el portal</dt><dd>{(s.acquisition?.server_last_modified ?? "no declarado").slice(0, 10)}</dd></div>
                <div><dt>Registros procesados</dt><dd>{typeof s.processing?.records === "object" && s.processing?.records !== null
                  ? Object.entries(s.processing.records).map(([k, v]) => `${RECORD_LABEL[k] ?? k}: ${formatDecimal(v as number)}`).join(" · ")
                  : formatDecimal(s.processing?.records ?? null)}</dd></div>
                <div><dt>Validación</dt><dd>{s.processing?.validation_status ?? "—"} · {s.acquisition?.valid_files}/{s.acquisition?.files} archivos íntegros</dd></div>
                <div><dt>Licencia</dt><dd>{LICENSE_LABEL[s.license_status] ?? s.license_status}</dd></div>
              </dl>
              <p className={rk.footnote}>{s.license}</p>
              {s.restrictions && <p className={rk.footnote}>{s.restrictions}</p>}
              <details className={rk.details}>
                <summary>Limitaciones y archivos ({s.acquisition?.listing?.length ?? 0})</summary>
                <ul className={ob.pending}>{(s.limitations ?? []).map((l: string) => <li key={l}>{l}</li>)}</ul>
                <div className={rk.tableWrap}>
                  <table className={rk.table}>
                    <thead><tr><th scope="col">Archivo</th><th scope="col">Papel</th><th scope="col">Tamaño</th><th scope="col">SHA-256</th></tr></thead>
                    <tbody>{(s.acquisition?.listing ?? []).map((f: Json) => (
                      <tr key={f.name + f.sha256}><td>{f.name}</td><td>{f.role}{f.period ? ` · ${f.period}` : ""}</td><td>{formatDecimal(f.size)}</td><td><code>{String(f.sha256).slice(0, 16)}…</code></td></tr>
                    ))}</tbody>
                  </table>
                </div>
              </details>
              <a className={rk.link} href={s.portal} rel="noreferrer noopener" target="_blank">Portal oficial</a>
            </li>
          ))}
        </ul>
      </Section>
      <Section title="Conjuntos separados">
        <ul className={ob.pending}>
          <li><strong>Datos oficiales</strong>: este observatorio (fuentes de arriba).</li>
          <li><strong>Respuestas del estudio (R1)</strong>: cuestionario voluntario de THEMIS, en recopilación; mientras no haya información suficiente y una publicación autorizada, cada ficha dice «Sin información suficiente para generar indicadores laborales».</li>
          {publicSite
            ? <li><strong>Sin clasificaciones</strong>: THEMIS no puntúa ni ordena organizaciones, y las cifras publicadas no permiten inferir incumplimientos.</li>
            : <li><strong>Datos sintéticos</strong>: solo en la <a className={rk.link} href="/ranking-prototype">demostración aislada 038</a>, con organizaciones ficticias que nunca se enlazan con organizaciones reales.</li>}
        </ul>
      </Section>
    </div>
  );
}
