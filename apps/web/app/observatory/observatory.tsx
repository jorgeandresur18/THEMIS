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
  COL, EMPTY_QUERY, MAX_COMPARE, SOURCES_LABEL, SRI_STATUS_LABEL, STUDY_INDICATORS, evidenceOf, fold,
  formatCompact, formatDecimal, formatMoney, formatPct, quintileBins, quintileRanges, territoryValue,
  toggleCompare, type Cell, type CompanyDetail, type CompanyQuery, type HeatBin, type IndicatorMeta,
  type TerritoryDoc, type TerritoryValue,
} from "./model";
import ob from "./observatory.module.css";

type NameOf = (code: string | null | undefined) => string;
type View = "panorama" | "territory" | "companies" | "sheet" | "compare" | "sources";
const VIEWS: readonly { id: View; label: string; glyph: GlyphName }[] = [
  { id: "panorama", label: "Panorama laboral", glyph: "chart" },
  { id: "territory", label: "Explorador territorial", glyph: "map" },
  { id: "companies", label: "Explorador empresarial", glyph: "list" },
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
const RECORD_LABEL: Readonly<Record<string, string>> = { companies: "compañías", statements: "estados financieros" };
const LICENSE_LABEL: Readonly<Record<string, string>> = {
  verified: "Licencia abierta verificada", open: "Licencia abierta declarada", reuse_declared: "Reutilización declarada, sin licencia formal",
  pending: "Licencia pendiente de verificación",
};

export function Observatory() {
  const [data, setData] = useState<Loaded | null | undefined>(undefined);
  const [view, setView] = useState<View>("panorama");
  const [sheet, setSheet] = useState<string | null>(null);
  const [compareOrgs, setCompareOrgs] = useState<string[]>([]);
  const [compareTerr, setCompareTerr] = useState<string[]>([]);
  const [query, setQuery] = useState<CompanyQuery>(EMPTY_QUERY);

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
  const validation: Record<string, string | null> = Object.fromEntries(
    (data.sources?.sources ?? []).map((s: Json) => [s.code, s.processing?.validation_status ?? null]));
  const periods: Record<string, string | null> = Object.fromEntries(
    (data.sources?.sources ?? []).map((s: Json) => [s.code, s.processing?.period ?? null]));

  return (
    <div className={rk.app} data-motion="on">
      <nav className={`${rk.tabs} ${ob.tabs}`} aria-label="Secciones del observatorio">
        {VIEWS.map((v) => (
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
            setQuery({ ...EMPTY_QUERY, province, canton: canton ?? "" });
            setView("companies");
          }} />
      )}
      {view === "companies" && (
        <CompaniesView query={query} onQuery={setQuery} nameOf={nameOf} territory={data.territory}
          sectors={data.sectors} compare={compareOrgs} onOpen={openSheet}
          onCompare={(id) => setCompareOrgs(toggleCompare(compareOrgs, id))} />
      )}
      {view === "sheet" && (
        <SheetView id={sheet} nameOf={nameOf} validation={validation} sectors={data.sectors} periods={periods}
          inCompare={sheet !== null && compareOrgs.includes(sheet)} compareFull={compareOrgs.length >= MAX_COMPARE}
          onCompare={() => sheet && setCompareOrgs(toggleCompare(compareOrgs, sheet))}
          onSearch={() => setView("companies")} />
      )}
      {view === "compare" && (
        <CompareView orgs={compareOrgs} terr={compareTerr} data={data} nameOf={nameOf}
          onOrgs={setCompareOrgs} onTerr={setCompareTerr} onOpen={openSheet} />
      )}
      {view === "sources" && <SourcesView sources={data.sources} />}
    </div>
  );
}

function titleCase(s: string): string {
  return s.toLocaleLowerCase("es").replace(/(^|[\s(-])(\p{L})/gu, (_, a: string, b: string) => a + b.toLocaleUpperCase("es"))
    .replace(/\b(De|Del|La|Las|Los|Y|El)\b/g, (w) => w.toLowerCase());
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
                Social Campesino) ni a los empleados declarados a la SCVS; no se calcula ninguna tasa de no afiliación.</Source>
            </>
          ) : <p className={rk.muted}>IESS no disponible.</p>}
        </Section>

        <Section title="Tejido empresarial" aside={nat?.scvs ? <span className={rk.note}>SCVS {(nat.scvs as Json).latest_year} · SRI {(nat.sri as Json)?.version}</span> : undefined}>
          {nat ? (
            <>
              <div className={rk.stats}>
                <StatCard value={formatCompact((nat.sri as Json)?.status?.active)} label="Sociedades activas en el RUC" hint={formatDecimal((nat.sri as Json)?.status?.active)} />
                <StatCard value={formatCompact((nat.scvs as Json)?.companies)} label="Compañías registradas en la SCVS" hint={formatDecimal((nat.scvs as Json)?.companies)} />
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
              <Source>Segmento de las compañías con estado financiero {(nat.scvs as Json)?.latest_year} (SCVS). Personas naturales
                del RUC excluidas: el observatorio solo trata sociedades.</Source>
            </>
          ) : <p className={rk.muted}>Sin datos empresariales.</p>}
        </Section>
      </div>

      {data.sectors?.sections && (
        <Section title="Sectores económicos" aside={<span className={rk.note}>CIIU 4.1 · REESS {data.sectors.reess_period} · SCVS {data.sectors.scvs_year}</span>}>
          <div className={rk.tableWrap}>
            <table className={`${rk.table} ${ob.wrapTable}`}>
              <thead><tr><th scope="col">Sección</th><th scope="col">Empleo registrado (personas)</th><th scope="col">Salario promedio</th><th scope="col">Compañías SCVS con estado financiero</th></tr></thead>
              <tbody>
                {Object.entries(data.sectors.sections as Record<string, Json>).map(([k, s]) => (
                  <tr key={k}><th scope="row">{k} · {cleanLabel(s.label)}</th>
                    <td>{formatDecimal(s.reess?.employment)}</td>
                    <td>{s.reess?.wage ? `US$ ${formatDecimal(s.reess.wage)}` : "Sin dato"}</td>
                    <td>{formatDecimal(s.scvs?.companies ?? null)}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
          <Source>Fuentes distintas, periodos distintos: se muestran juntas, no se combinan.</Source>
        </Section>
      )}
    </div>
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
              {(["ENEMDU-A", "REESS", "SCVS", "SRI"] as const).map((src) => (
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
              <TerritoryFacts unit={focus.length === 2 ? t.provinces[focus] : t.cantons[focus]} />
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
        representatividad provincial. REESS: registros administrativos por provincia del empleador. SCVS: provincia del domicilio.
        SRI: provincia y cantón del establecimiento matriz. 2020 no tiene ENEMDU anual comparable.</Source>
    </div>
  );
}

const SOURCE_GROUP: Readonly<Record<string, string>> = {
  "ENEMDU-A": "INEC · ENEMDU anual (estimaciones)", REESS: "INEC · REESS (registros)", SCVS: "SCVS · compañías", SRI: "SRI · RUC",
};

function TerritoryFacts({ unit }: { unit: TerritoryDoc["provinces"][string] | undefined }) {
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
  if (rows.length === 0) return null;
  return (
    <ul className={rk.allIndicators}>
      {rows.map(([k, v]) => <li key={k}><span>{k}</span><strong>{v}</strong></li>)}
    </ul>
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
  };
}

function queryString(q: CompanyQuery): string {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(q)) if (v !== "" && !(k === "page" && v === 1) && !(k === "sort" && v === "name")) p.set(k, String(v));
  return p.toString();
}

function CompaniesView({ query, onQuery, nameOf, territory, sectors, compare, onOpen, onCompare }: {
  query: CompanyQuery; onQuery: (q: CompanyQuery) => void; nameOf: NameOf;
  territory: TerritoryDoc | null; sectors: Json; compare: readonly string[];
  onOpen: (id: string) => void; onCompare: (id: string) => void;
}) {
  const [text, setText] = useState(query.q);
  const [result, setResult] = useState<SearchResult | null | undefined>(undefined);
  const qs = queryString(query);
  useEffect(() => {
    let alive = true;
    setResult(undefined);
    void getJson(`/observatory/companies?${qs}`).then((r) => { if (alive) setResult(r); });
    return () => { alive = false; };
  }, [qs]);
  const set = (patch: Partial<CompanyQuery>) => onQuery({ ...query, page: 1, ...patch });
  const provinces = Object.keys(territory?.provinces ?? {}).sort();
  const cantons = query.province ? Object.keys(territory?.cantons ?? {}).filter((c) => c.startsWith(query.province)).sort() : [];
  const sections = Object.entries((sectors?.sections ?? {}) as Record<string, Json>);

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
        <label className={rk.control}><span>Cantón (SRI)</span>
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
        <label className={rk.control}><span>Segmento (SCVS)</span>
          <select value={query.segment} onChange={(e) => set({ segment: e.target.value })}>
            <option value="">Todos</option>
            {["1", "2", "3", "4"].map((k) => <option key={k} value={k}>{SEGMENT[k]}</option>)}
          </select>
        </label>
        <label className={rk.control}><span>Fuente</span>
          <select value={query.source} onChange={(e) => set({ source: e.target.value as CompanyQuery["source"] })}>
            <option value="">Todas</option>
            <option value="both">SCVS y SRI</option>
            <option value="scvs">En la SCVS</option>
            <option value="sri">En el SRI</option>
            <option value="sri_only">Solo en el SRI</option>
          </select>
        </label>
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
            <option value="revenue">Ingresos por ventas declarados</option>
            <option value="employees">Empleados declarados</option>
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
                    <span>{SOURCES_LABEL[String(r[COL.sources])]}</span>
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
          <Source>SCVS: compañías y último estado financiero publicado ({result.meta.scvs_year}). SRI: sociedades del RUC,
            versión {result.meta.sri_version}. Enlace solo por RUC exacto y único. El cantón procede del establecimiento matriz del SRI.
            Las cifras son declaradas por las compañías; no se infiere ningún incumplimiento.</Source>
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

function SheetView({ id, nameOf, validation, sectors, periods, inCompare, compareFull, onCompare, onSearch }: {
  id: string | null; nameOf: NameOf; validation: Record<string, string | null>; sectors: Json;
  periods: Record<string, string | null>;
  inCompare: boolean; compareFull: boolean; onCompare: () => void; onSearch: () => void;
}) {
  const d = useDetail(id);
  if (!id) {
    return (
      <div className={rk.empty}>
        <Glyph name="pin" className={rk.emptyGlyph} />
        <p>Elija una organización en el explorador empresarial para ver su ficha.</p>
        <button type="button" className={rk.primary} onClick={onSearch}><Glyph name="list" /> Ir al explorador</button>
      </div>
    );
  }
  if (d === undefined) return <p className={rk.loading}>Cargando ficha…</p>;
  if (d === null) return <p className={rk.problem}>No se encontró la ficha.</p>;
  const s = d.scvs;
  const r = d.sri;
  const evidence = evidenceOf(d, {
    scvsYear: periods.SCVS ? Number(periods.SCVS) : null, sriVersion: periods.SRI ?? null, employeesWarning: 100_000, validation,
  });
  const section = s?.section ?? (r?.ciiu && /^[A-U]/.test(r.ciiu) ? r.ciiu[0] : null);
  return (
    <div className={rk.view}>
      <section className={rk.section} aria-label="Ficha">
        <div className={rk.sheetHead}>
          <div>
            <p className={rk.kicker}>{s && r ? "SCVS y SRI" : s ? "SCVS" : "SRI"} · datos oficiales</p>
            <h2 className={rk.sheetTitle}>{s?.name ?? r?.name}</h2>
            <p className={rk.muted}>{(s?.ruc ?? r?.ruc) ? `RUC ${s?.ruc ?? r?.ruc}` : "RUC no disponible"}{s ? ` · Expediente ${s.exp} · ${titleCase(s.type)}` : ""}</p>
          </div>
          <button type="button" className={rk.ghost} aria-pressed={inCompare} disabled={!inCompare && compareFull} onClick={onCompare}>
            <Glyph name="compare" /> {inCompare ? "Quitar del comparador" : "Comparar"}
          </button>
        </div>
        <dl className={ob.facts}>
          <div><dt>Provincia (SCVS, domicilio)</dt><dd>{s ? nameOf(s.province) : "—"}</dd></div>
          <div><dt>Provincia y cantón (SRI, matriz)</dt><dd>{r ? `${nameOf(r.province)} · ${nameOf(r.canton)}` : "—"}</dd></div>
          <div><dt>Actividad (CIIU)</dt><dd>{s?.ciiu ?? r?.ciiu ?? "Sin dato"}{section && sectors?.sections?.[section] ? ` · ${cleanLabel(sectors.sections[section].label)}` : ""}</dd></div>
          <div><dt>Estado en el RUC</dt><dd>{r ? SRI_STATUS_LABEL[r.status] : "Sin registro en el SRI"}</dd></div>
          <div><dt>Establecimientos abiertos / registrados</dt><dd>{r ? `${formatDecimal(r.open_establishments)} / ${formatDecimal(r.establishments)}` : "—"}</dd></div>
          <div><dt>Inicio de actividades (SRI)</dt><dd>{r?.since ?? "—"}</dd></div>
          <div><dt>Segmento (SCVS)</dt><dd>{s?.segment ? SEGMENT[s.segment] : "Sin dato"}</dd></div>
        </dl>
      </section>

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
          ) : <p className={rk.muted}>Sin estados financieros publicados desde 2015.</p>}
          <Source>«Empleados declarados» es lo informado en el estado financiero: no equivale a afiliados al IESS. Un año
            sin estado financiero no tiene cifras (no es cero). Las cifras no permiten inferir incumplimientos.</Source>
        </Section>
      )}

      <div className={rk.twoCols}>
        <Section title="Indicadores laborales THEMIS">
          <ul className={rk.allIndicators}>
            {STUDY_INDICATORS.map((k) => <li key={k}><span>{k}</span><span className={ob.pendingTag}>Pendiente de datos del estudio</span></li>)}
          </ul>
          <Source>Los indicadores laborales de THEMIS se calcularán con las respuestas del estudio cuando estén autorizadas.
            Ninguna respuesta piloto ni sintética se vincula a esta organización.</Source>
        </Section>
        <Section title="Componentes de evidencia">
          <ul className={ob.evidence}>
            {evidence.map((e) => (
              <li key={e.id} data-state={e.state}><strong>{e.label}</strong><span>{e.detail}</span></li>
            ))}
          </ul>
          <Source>Preparación para el análisis neutrosófico: cada componente se registra por separado. No se calcula ningún
            grado de verdad, indeterminación o falsedad ni una puntuación global.</Source>
        </Section>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------------------------
// Comparador

function CompareView({ orgs, terr, data, nameOf, onOrgs, onTerr, onOpen }: {
  orgs: readonly string[]; terr: readonly string[]; data: Loaded; nameOf: NameOf;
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
  const rowsOrg: [string, (d: CompanyDetail) => string][] = [
    ["RUC", (d) => d.scvs?.ruc ?? d.sri?.ruc ?? "Sin dato"],
    ["Provincia (SCVS / SRI)", (d) => `${d.scvs ? nameOf(d.scvs.province) : "—"} / ${d.sri ? nameOf(d.sri.province) : "—"}`],
    ["Cantón (SRI)", (d) => d.sri ? nameOf(d.sri.canton) : "—"],
    ["CIIU", (d) => d.scvs?.ciiu ?? d.sri?.ciiu ?? "Sin dato"],
    ["Estado en el RUC", (d) => d.sri ? SRI_STATUS_LABEL[d.sri.status] : "Sin registro"],
    ["Segmento", (d) => d.scvs?.segment ? SEGMENT[d.scvs.segment] : "Sin dato"],
    ["Año del estado financiero", (d) => d.scvs?.year ? String(d.scvs.year) : "Sin dato"],
    ["Ingresos por ventas", (d) => formatMoney(d.scvs?.ingresos_ventas)],
    ["Activos", (d) => formatMoney(d.scvs?.activos)],
    ["Empleados declarados", (d) => formatDecimal(d.scvs?.employees)],
    ["Establecimientos abiertos", (d) => d.sri ? formatDecimal(d.sri.open_establishments) : "—"],
    ["Indicadores laborales THEMIS", () => "Pendiente de datos del estudio"],
  ];
  return (
    <div className={rk.view}>
      <Section title="Organizaciones" aside={<span className={rk.note}>Hasta {MAX_COMPARE} · sin puntuación global</span>}>
        {orgs.length === 0 ? <p className={rk.muted}>Marque «Comparar» en el explorador empresarial o en una ficha.</p> : (
          <div className={rk.tableWrap}>
            <table className={rk.table}>
              <thead><tr><th scope="col">Dato</th>{orgs.map((id) => {
                const d = details[id];
                return (
                  <th key={id} scope="col">
                    <button type="button" className={rk.link} onClick={() => onOpen(id)}>{d ? (d.scvs?.name ?? d.sri?.name) : id}</button>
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
      </Section>
      <Section title="Territorios" aside={<span className={rk.note}>Hasta {MAX_COMPARE} provincias</span>}>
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
      </Section>
    </div>
  );
}

// ---------------------------------------------------------------------------------------------
// Fuentes y actualizaciones

function SourcesView({ sources }: { sources: Json }) {
  const list: Json[] = sources?.sources ?? [];
  return (
    <div className={rk.view}>
      <Section title="Fuentes oficiales" aside={<span className={rk.note}>Descarga autorizada en el PROMPT 039 · solo portales oficiales</span>}>
        <ul className={ob.sourceList}>
          {list.map((s) => (
            <li key={s.code} className={ob.sourceCard} data-exposure={s.exposure}>
              <header>
                <strong>{s.institution}</strong>
                <span className={ob.tag} data-exposure={s.exposure}>{EXPOSURE_LABEL[s.exposure] ?? s.exposure}</span>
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
          <li><strong>Respuestas del estudio</strong>: aún sin datos; los indicadores THEMIS aparecen como «Pendiente de datos del estudio».</li>
          <li><strong>Datos sintéticos</strong>: solo en la <a className={rk.link} href="/ranking-prototype">demostración aislada 038</a>, con organizaciones ficticias que nunca se enlazan con organizaciones reales.</li>
        </ul>
      </Section>
    </div>
  );
}
