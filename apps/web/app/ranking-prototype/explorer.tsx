"use client";

// 038: THEMIS Ranking Explorer, prototipo experimental con datos SIMULADOS. Panel, mapa de calor
// territorial, explorador de organizaciones ficticias, fichas y comparador. Solo lee el conjunto
// local de research/ranking y, si la custodia está disponible, el mapa y el catálogo DPA 2026.
// No usa la API científica de RC1 ni respuestas reales.

import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from "react";
import { PixelText } from "../pixel";
import { parseDpaUnits, type Unit } from "../research-prototype/catalog";
import { ACTIVITY_LABELS, DPA_CATALOG_VERSION, MAP_VERSION } from "../research-prototype/instrument";
import { parsePixelMap, type PixelMap } from "../research-prototype/pixel-map";
import { IntervalBar, IntervalLegend, Stat, TierBadge, TierBar } from "./charts";
import { Glyph, TIER_GLYPH, type GlyphName } from "./glyphs";
import { HeatMap } from "./heat-map";
import { NEUTROSOPHIC_LENS, sourcesOf, type NeutrosophicTriple } from "./lens";
import {
  EMPTY_FILTERS, INDICATOR_CODES, INDICATOR_SHORT, MAX_COMPARE, MODALITY_DEPENDENT, MODALITY_LABEL,
  SECTOR_SHORT, TIER_LABEL, TIER_ORDER, filterOrganisations, fold, heatBin, heatLabel, overlap,
  parseDataset, pct, plainSentence, sortOrganisations, summarise, tierOf, toggleCompare,
  type Dataset, type Filters, type Group, type HeatBin, type Organisation, type Reference,
  type SortKey,
} from "./model";
import styles from "./ranking.module.css";

type View = "panel" | "map" | "orgs" | "compare";
const VIEWS: readonly { id: View; label: string; glyph: GlyphName }[] = [
  { id: "panel", label: "Panel", glyph: "chart" },
  { id: "map", label: "Mapa", glyph: "map" },
  { id: "orgs", label: "Organizaciones", glyph: "list" },
  { id: "compare", label: "Comparar", glyph: "compare" },
];
const HEAT_BINS: readonly HeatBin[] = [0, 1, 2, 3, 4, "insufficient", "none"];
const PAGE = 24;

interface Territory {
  readonly map: PixelMap | null;
  readonly units: readonly Unit[] | null;
}

async function fetchText(url: string): Promise<string | null> {
  try {
    const r = await fetch(url, { credentials: "omit", cache: "no-store" });
    return r.ok ? await r.text() : null;
  } catch {
    return null;
  }
}

export function RankingExplorer() {
  const [data, setData] = useState<Dataset | null | undefined>(undefined);
  const [territory, setTerritory] = useState<Territory>({ map: null, units: null });
  const [view, setView] = useState<View>("panel");
  const [indicator, setIndicator] = useState(INDICATOR_CODES[0]);
  const [reference, setReference] = useState<Reference>("global");
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [sort, setSort] = useState<SortKey>("tier");
  const [descending, setDescending] = useState(true);
  const [shown, setShown] = useState(PAGE);
  const [open, setOpen] = useState<string | null>(null);
  const [compare, setCompare] = useState<string[]>([]);
  const [motion, setMotion] = useState(true);
  const [mapProvince, setMapProvince] = useState<string | undefined>(undefined);
  const [mapLevel, setMapLevel] = useState<"national" | "province">("national");
  const [mapCanton, setMapCanton] = useState<string | undefined>(undefined);

  useEffect(() => {
    let alive = true;
    void (async () => {
      const [rank, map, dpa] = await Promise.all([
        fetchText("/ranking-prototype/data"),
        fetchText(`/ranking-prototype/territory/${MAP_VERSION}.json`),
        fetchText(`/ranking-prototype/territory/${DPA_CATALOG_VERSION}.json`),
      ]);
      if (!alive) return;
      setData(rank ? parseDataset(rank) : null);
      setTerritory({
        map: map ? parsePixelMap(map, DPA_CATALOG_VERSION) : null,
        units: dpa ? parseDpaUnits(dpa, DPA_CATALOG_VERSION) : null,
      });
    })();
    return () => { alive = false; };
  }, []);

  const names = useMemo(() => new Map((territory.units ?? []).map((u) => [u.code, u.name])), [territory.units]);
  const nameOf = useCallback((code: string | null | undefined) => {
    if (!code) return "Sin cantón simulado";
    return names.get(code) ?? (code.length === 2 ? `Provincia ${code}` : `Cantón ${code}`);
  }, [names]);

  if (data === undefined) return <p className={styles.loading}>Cargando datos simulados…</p>;
  if (data === null) {
    return (
      <div className={styles.problem} role="alert">
        <p><strong>No se encontró el conjunto simulado.</strong></p>
        <p>Genérelo con <code>scripts/ranking/start-ranking-prototype.ps1</code> o, desde <code>research/ranking</code>,
          con <code>python -m ranking_proto.export --out out/SYN-RANK-0.1.json</code>.</p>
      </div>
    );
  }

  const filtersFull: Filters = { ...filters, indicator, reference };
  const orgByRef = new Map(data.organisations.map((o) => [o.ref, o]));
  const openOrg = open ? orgByRef.get(open) : undefined;

  const goOrgs = (patch: Partial<typeof EMPTY_FILTERS>) => {
    setFilters({ ...EMPTY_FILTERS, ...patch });
    setShown(PAGE);
    setView("orgs");
  };

  return (
    <div className={styles.app} data-motion={motion ? "on" : "off"}>
      <div className={styles.toolbar}>
        <nav className={styles.tabs} aria-label="Vistas del explorador">
          {VIEWS.map((v) => (
            <button key={v.id} type="button" className={styles.tab} aria-current={view === v.id ? "page" : undefined}
              onClick={() => setView(v.id)}>
              <Glyph name={v.glyph} className={styles.tabGlyph} />{v.label}
              {v.id === "compare" && compare.length > 0 && <span className={styles.count}>{compare.length}</span>}
            </button>
          ))}
        </nav>
        <div className={styles.controls}>
          <label className={styles.control}>
            <span>Indicador</span>
            <select value={indicator} onChange={(e) => setIndicator(e.target.value)}>
              {INDICATOR_CODES.map((c) => <option key={c} value={c}>{INDICATOR_SHORT[c]}</option>)}
            </select>
          </label>
          <label className={styles.control}>
            <span>Referencia</span>
            <select value={reference} onChange={(e) => setReference(e.target.value as Reference)}>
              <option value="global">Conjunto de respuestas</option>
              <option value="activity">Mismo sector económico</option>
            </select>
          </label>
          <button type="button" className={styles.ghost} aria-pressed={motion} onClick={() => setMotion(!motion)}>
            Animaciones: {motion ? "sí" : "no"}
          </button>
        </div>
      </div>

      {view === "panel" && (
        <PanelView data={data} indicator={indicator} reference={reference} nameOf={nameOf}
          onIndicator={setIndicator}
          onProvince={(code) => { setMapProvince(code); setMapLevel("national"); setView("map"); }}
          onSector={(code) => goOrgs({ activity: code })} />
      )}
      {view === "map" && (
        <MapView data={data} territory={territory} indicator={indicator} nameOf={nameOf}
          province={mapProvince} level={mapLevel} canton={mapCanton}
          onProvince={(code) => { setMapProvince(code); setMapCanton(undefined); }}
          onLevel={(level) => { setMapLevel(level); setMapCanton(undefined); }}
          onCanton={setMapCanton}
          onOrgs={(province, canton) => goOrgs({ province, canton: canton ?? "" })} />
      )}
      {view === "orgs" && (
        <OrgsView data={data} filters={filtersFull} nameOf={nameOf} sort={sort} descending={descending}
          shown={shown} compare={compare}
          onFilters={(f) => { setFilters(f); setShown(PAGE); }}
          onSort={(s) => { setSort(s); setShown(PAGE); }}
          onDescending={setDescending}
          onMore={() => setShown(shown + PAGE)}
          onOpen={setOpen}
          onCompare={(ref) => setCompare(toggleCompare(compare, ref))} />
      )}
      {view === "compare" && (
        <CompareView data={data} refs={compare} reference={reference} nameOf={nameOf}
          onChange={setCompare} onOpen={setOpen} />
      )}

      <OrgDialog org={openOrg} data={data} reference={reference} nameOf={nameOf}
        inCompare={open ? compare.includes(open) : false} compareFull={compare.length >= MAX_COMPARE}
        onCompare={() => open && setCompare(toggleCompare(compare, open))}
        onClose={() => setOpen(null)} />
    </div>
  );
}

function Section({ title, children, aside }: { title: string; children: ReactNode; aside?: ReactNode }) {
  return (
    <section className={styles.section} aria-label={title}>
      <header className={styles.sectionHead}>
        <h2 className={styles.sectionTitle}><PixelText text={title} /></h2>
        {aside}
      </header>
      {children}
    </section>
  );
}

function PanelView({ data, indicator, reference, nameOf, onIndicator, onProvince, onSector }: {
  data: Dataset; indicator: string; reference: Reference; nameOf: (c: string) => string;
  onIndicator: (c: string) => void; onProvince: (c: string) => void; onSector: (c: string) => void;
}) {
  const s = summarise(data, reference);
  const ref = data.references[indicator]?.global ?? 0;
  return (
    <div className={styles.view}>
      <div className={styles.stats}>
        <Stat glyph="list" value={s.organisations.toLocaleString("es-EC")} label="Organizaciones simuladas" />
        <Stat glyph="chart" value={s.responses.toLocaleString("es-EC")} label="Respuestas sintéticas" />
        <Stat glyph="equal" value={s.classified.toLocaleString("es-EC")} label="Clasificadas en algún indicador" />
        <Stat glyph="dash" value={s.insufficient.toLocaleString("es-EC")} label="Con información insuficiente" />
      </div>

      <Section title="Indicadores" aside={<TierKey />}>
        <ul className={styles.distribution}>
          {INDICATOR_CODES.map((code) => (
            <li key={code}>
              <button type="button" className={styles.distRow} aria-pressed={code === indicator} onClick={() => onIndicator(code)}>
                <span className={styles.distName}>{INDICATOR_SHORT[code]}
                  <small>Referencia {pct(data.references[code]?.global ?? 0)}</small></span>
                <TierBar counts={s.distribution[code]} />
              </button>
            </li>
          ))}
        </ul>
      </Section>

      <div className={styles.twoCols}>
        <Section title="Provincias" aside={<span className={styles.note}>{INDICATOR_SHORT[indicator]} · referencia {pct(ref)}</span>}>
          <GroupBars groups={data.groups.province} indicator={indicator} nameOf={nameOf} onPick={onProvince} />
        </Section>
        <Section title="Sectores" aside={<span className={styles.note}>{INDICATOR_SHORT[indicator]} · referencia {pct(ref)}</span>}>
          <GroupBars groups={data.groups.sector} indicator={indicator} nameOf={(c) => SECTOR_SHORT[c] ?? c} onPick={onSector} />
        </Section>
      </div>
      <p className={styles.footnote}>
        Territorios y sectores: proporción de todas las respuestas válidas del grupo frente al conjunto, con al menos {data.parameters.n_min_territory} respuestas
        y {data.parameters.min_orgs_territory} organizaciones. Ordenados por la proporción simulada solo para leer el gráfico: no son posiciones.
      </p>
    </div>
  );
}

function TierKey() {
  return (
    <ul className={styles.tierKey} aria-label="Grupos">
      {TIER_ORDER.map((t) => <li key={t} data-tier={t}><Glyph name={TIER_GLYPH[t]} />{TIER_LABEL[t]}</li>)}
    </ul>
  );
}

function GroupBars({ groups, indicator, nameOf, onPick }: {
  groups: Readonly<Record<string, Group>>; indicator: string; nameOf: (c: string) => string; onPick: (c: string) => void;
}) {
  const rows = Object.entries(groups).map(([code, g]) => ({ code, g, cell: g.indicators[indicator] }));
  rows.sort((a, b) => (b.cell?.estimate?.p ?? -1) - (a.cell?.estimate?.p ?? -1) || nameOf(a.code).localeCompare(nameOf(b.code), "es"));
  return (
    <>
      <ul className={styles.bars}>
        {rows.map(({ code, g, cell }) => (
          <li key={code}>
            <button type="button" className={styles.barRow} onClick={() => onPick(code)}>
              <span className={styles.barName}>{nameOf(code)}<small>{g.organisations} org. · {cell?.n ?? 0} resp.</small></span>
              <IntervalBar estimate={cell?.estimate ?? null} label={nameOf(code)} />
              <TierBadge tier={cell?.estimate?.tier ?? "insufficient"} compact />
            </button>
          </li>
        ))}
      </ul>
      <IntervalLegend />
    </>
  );
}

function MapView({ data, territory, indicator, nameOf, province, level, canton, onProvince, onLevel, onCanton, onOrgs }: {
  data: Dataset; territory: Territory; indicator: string; nameOf: (c: string) => string;
  province: string | undefined; level: "national" | "province"; canton: string | undefined;
  onProvince: (c: string | undefined) => void; onLevel: (l: "national" | "province") => void;
  onCanton: (c: string | undefined) => void; onOrgs: (province: string, canton?: string) => void;
}) {
  const [query, setQuery] = useState("");
  const map = territory.map;
  const provinceGroups = data.groups.province;
  const cantonGroups = data.groups.canton;
  const binProvince = (code: string) => heatBin(provinceGroups[code]?.indicators[indicator]);
  const binCanton = (code: string) => heatBin(cantonGroups[code]?.indicators[indicator]);
  const cantonGrid = province && map ? map.provinces[province] : undefined;
  const showCantons = level === "province" && cantonGrid !== undefined;

  const units = territory.units ?? [];
  const searchable = units.length
    ? units.filter((u) => u.selectable)
    : Object.keys(provinceGroups).map((code) => ({ code, name: `Provincia ${code}`, level: "province" as const, parent: null, selectable: true }));
  const q = fold(query);
  const matches = q ? searchable.filter((u) => fold(u.name).includes(q) || u.code.startsWith(q)).slice(0, 8) : [];

  const pick = (code: string) => {
    if (code.length === 2) {
      onProvince(code);
      onLevel("national");
    } else {
      onProvince(code.slice(0, 2));
      onLevel("province");
      onCanton(code);
    }
    setQuery("");
  };

  const focus = showCantons && canton ? canton : province;
  const focusGroup = focus ? (focus.length === 2 ? provinceGroups[focus] : cantonGroups[focus]) : undefined;

  return (
    <div className={styles.view}>
      <div className={styles.mapLayout}>
        <div>
          <div className={styles.search}>
            <label htmlFor="territory-search">Buscar provincia o cantón</label>
            <input id="territory-search" type="search" value={query} autoComplete="off" placeholder="Por ejemplo, Azuay o Cuenca"
              onChange={(e) => setQuery(e.target.value)} />
            {q && (
              <ul className={styles.searchList} aria-label="Territorios encontrados">
                {matches.length === 0 && <li className={styles.muted}>Sin coincidencias.</li>}
                {matches.map((u) => (
                  <li key={u.code}>
                    <button type="button" onClick={() => pick(u.code)}>
                      <Glyph name="pin" /> {u.name}{u.level === "canton" && <small> · {nameOf(u.parent ?? "")}</small>}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
          {map ? (
            <>
              <div className={styles.mapHead}>
                {showCantons ? (
                  <button type="button" className={styles.ghost} onClick={() => onLevel("national")}>
                    <Glyph name="back" /> Ecuador
                  </button>
                ) : <span className={styles.note}>Ecuador · 24 provincias</span>}
                <span className={styles.note}>{INDICATOR_SHORT[indicator]}</span>
              </div>
              {showCantons && cantonGrid ? (
                <HeatMap key={`p-${province}`} layers={[{ grid: cantonGrid, x: 0, y: 0 }]} binOf={binCanton}
                  selected={canton} nameOf={nameOf} label={(c) => heatLabel(binCanton(c))} onSelect={onCanton} />
              ) : (
                <HeatMap key="national" layers={[
                  { grid: map.inset, x: 0, y: 0, caption: "Galápagos" },
                  { grid: map.national, x: map.inset.width + 3, y: 0 },
                ]} binOf={binProvince} selected={province} nameOf={nameOf}
                label={(c) => heatLabel(binProvince(c))} onSelect={(c) => onProvince(c)} />
              )}
              <HeatLegend />
              <p className={styles.attribution}>{map.attribution}</p>
            </>
          ) : (
            <p className={styles.problem}>El mapa no está disponible: falta la carpeta de custodia o la huella no coincide. Use el buscador o la tabla.</p>
          )}
        </div>

        <aside className={styles.infoPanel} aria-live="polite">
          {focus && focusGroup !== undefined ? (
            <TerritoryInfo code={focus} group={focusGroup} data={data} indicator={indicator} nameOf={nameOf}
              actions={<>
                {!showCantons && map?.provinces[focus] && (
                  <button type="button" className={styles.primary} onClick={() => onLevel("province")}>
                    <Glyph name="map" /> Ver cantones
                  </button>
                )}
                <button type="button" className={styles.ghost}
                  onClick={() => onOrgs(focus.slice(0, 2), focus.length > 2 ? focus : undefined)}>
                  <Glyph name="list" /> Ver organizaciones
                </button>
              </>} />
          ) : focus ? (
            <div className={styles.empty}>
              <h3>{nameOf(focus)}</h3>
              <p className={styles.muted}><Glyph name="dash" /> Sin respuestas simuladas: ninguna organización ficticia en este territorio.</p>
              {!showCantons && map?.provinces[focus] && (
                <button type="button" className={styles.ghost} onClick={() => onLevel("province")}><Glyph name="map" /> Ver cantones</button>
              )}
            </div>
          ) : (
            <div className={styles.empty}>
              <Glyph name="pin" className={styles.emptyGlyph} />
              <p>Elija una provincia en el mapa, en el buscador o en la tabla.</p>
            </div>
          )}
        </aside>
      </div>

      <details className={styles.details}>
        <summary>Tabla de provincias ({INDICATOR_SHORT[indicator]})</summary>
        <div className={styles.tableWrap}>
          <table className={styles.table}>
            <thead><tr><th scope="col">Provincia</th><th scope="col">Organizaciones</th><th scope="col">Respuestas válidas</th><th scope="col">Intervalo al 95 %</th><th scope="col">Grupo</th></tr></thead>
            <tbody>
              {(units.length ? units.filter((u) => u.level === "province" && u.selectable).map((u) => u.code) : Object.keys(provinceGroups)).map((code) => {
                const g = provinceGroups[code];
                const c = g?.indicators[indicator];
                return (
                  <tr key={code}>
                    <th scope="row"><button type="button" className={styles.link} onClick={() => pick(code)}>{nameOf(code)}</button></th>
                    <td>{g?.organisations ?? 0}</td>
                    <td>{c?.n ?? 0}</td>
                    <td>{c?.estimate ? `${pct(c.estimate.low)} – ${pct(c.estimate.high)}` : "—"}</td>
                    <td><TierBadge tier={c?.estimate?.tier ?? "insufficient"} /></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </details>
    </div>
  );
}

function HeatLegend() {
  return (
    <ul className={styles.heatLegend} aria-label="Leyenda del mapa: proporción simulada del territorio">
      {HEAT_BINS.map((b) => (
        <li key={String(b)}><span className={styles.heatSwatch} data-bin={b} aria-hidden="true" />{heatLabel(b)}</li>
      ))}
    </ul>
  );
}

function TerritoryInfo({ code, group, data, indicator, nameOf, actions }: {
  code: string; group: Group; data: Dataset; indicator: string; nameOf: (c: string) => string; actions: ReactNode;
}) {
  const cell = group.indicators[indicator];
  return (
    <div className={styles.territory}>
      <p className={styles.kicker}>{code.length === 2 ? "Provincia" : `Cantón · ${nameOf(code.slice(0, 2))}`}</p>
      <h3 className={styles.territoryName}>{nameOf(code)}</h3>
      <div className={styles.miniStats}>
        <span><strong>{group.organisations ?? 0}</strong> organizaciones</span>
        <span><strong>{group.responses}</strong> respuestas</span>
      </div>
      <div className={styles.focusIndicator}>
        <span>{INDICATOR_SHORT[indicator]}</span>
        <TierBadge tier={cell?.estimate?.tier ?? "insufficient"} />
        <IntervalBar estimate={cell?.estimate ?? null} label={INDICATOR_SHORT[indicator]} />
        <small className={styles.muted}>
          {cell?.estimate
            ? `Entre ${pct(cell.estimate.low)} y ${pct(cell.estimate.high)} con ${cell.n} respuestas válidas; referencia ${pct(cell.estimate.reference)}.`
            : `Hacen falta ${data.parameters.n_min_territory} respuestas válidas y ${data.parameters.min_orgs_territory} organizaciones.`}
        </small>
      </div>
      <ul className={styles.allIndicators}>
        {INDICATOR_CODES.map((c) => (
          <li key={c} data-current={c === indicator || undefined}>
            <span>{INDICATOR_SHORT[c]}</span>
            <TierBadge tier={group.indicators[c]?.estimate?.tier ?? "insufficient"} compact />
          </li>
        ))}
      </ul>
      <div className={styles.actions}>{actions}</div>
    </div>
  );
}

function OrgsView({ data, filters, nameOf, sort, descending, shown, compare, onFilters, onSort, onDescending, onMore, onOpen, onCompare }: {
  data: Dataset; filters: Filters; nameOf: (c: string) => string; sort: SortKey; descending: boolean; shown: number;
  compare: readonly string[]; onFilters: (f: typeof EMPTY_FILTERS) => void; onSort: (s: SortKey) => void;
  onDescending: (d: boolean) => void; onMore: () => void; onOpen: (ref: string) => void; onCompare: (ref: string) => void;
}) {
  const { indicator, reference, ...base } = filters;
  const set = (patch: Partial<typeof EMPTY_FILTERS>) => onFilters({ ...base, ...patch });
  const provinces = [...new Set(data.organisations.map((o) => o.province))].sort();
  const cantons = [...new Set(data.organisations.filter((o) => o.province === filters.province && o.canton).map((o) => o.canton as string))]
    .sort((a, b) => nameOf(a).localeCompare(nameOf(b), "es"));
  const list = sortOrganisations(filterOrganisations(data.organisations, filters), sort, indicator, reference, descending);
  const active = Object.entries(base).some(([k, v]) => v !== (EMPTY_FILTERS as Record<string, string>)[k]);

  return (
    <div className={styles.view}>
      <form className={styles.filters} role="search" onSubmit={(e) => e.preventDefault()}>
        <label className={`${styles.control} ${styles.wide}`}>
          <span>Nombre o identificador</span>
          <input type="search" value={filters.query} placeholder="Por ejemplo, 0042" autoComplete="off"
            onChange={(e) => set({ query: e.target.value })} />
        </label>
        <label className={styles.control}>
          <span>Provincia</span>
          <select value={filters.province} onChange={(e) => set({ province: e.target.value, canton: "" })}>
            <option value="">Todas</option>
            {provinces.map((p) => <option key={p} value={p}>{nameOf(p)}</option>)}
          </select>
        </label>
        <label className={styles.control}>
          <span>Cantón</span>
          <select value={filters.canton} disabled={!filters.province || cantons.length === 0} onChange={(e) => set({ canton: e.target.value })}>
            <option value="">Todos</option>
            {cantons.map((c) => <option key={c} value={c}>{nameOf(c)}</option>)}
          </select>
        </label>
        <label className={styles.control}>
          <span>Sector económico</span>
          <select value={filters.activity} onChange={(e) => set({ activity: e.target.value })}>
            <option value="">Todos</option>
            {data.activities.map((a) => <option key={a} value={a}>{SECTOR_SHORT[a] ?? a}</option>)}
          </select>
        </label>
        <label className={styles.control}>
          <span>Información</span>
          <select value={filters.availability} onChange={(e) => set({ availability: e.target.value as Filters["availability"] })}>
            <option value="all">Toda</option>
            <option value="classified">Suficiente</option>
            <option value="insufficient">Insuficiente</option>
          </select>
        </label>
        <label className={styles.control}>
          <span>Clasificación</span>
          <select value={filters.tier} onChange={(e) => set({ tier: e.target.value as Filters["tier"] })}>
            <option value="all">Todas</option>
            {TIER_ORDER.map((t) => <option key={t} value={t}>{TIER_LABEL[t]}</option>)}
          </select>
        </label>
        <label className={styles.control}>
          <span>Ordenar por</span>
          <select value={sort} onChange={(e) => onSort(e.target.value as SortKey)}>
            <option value="tier">Grupo y nombre</option>
            <option value="adjusted">Estimación ajustada</option>
            <option value="n">Respuestas válidas</option>
            <option value="name">Nombre</option>
          </select>
        </label>
        {(sort === "adjusted" || sort === "n") && (
          <button type="button" className={styles.ghost} onClick={() => onDescending(!descending)}>
            {descending ? "De mayor a menor" : "De menor a mayor"}
          </button>
        )}
        {active && <button type="button" className={styles.ghost} onClick={() => onFilters(EMPTY_FILTERS)}>Quitar filtros</button>}
      </form>

      <p className={styles.resultCount} aria-live="polite">
        <strong>{list.length}</strong> de {data.organisations.length} organizaciones ficticias · {INDICATOR_SHORT[indicator]}
        {reference === "activity" ? " · referencia del mismo sector" : " · referencia del conjunto"}
      </p>

      <ul className={styles.results}>
        {list.slice(0, shown).map((o, i) => {
          const cell = o.indicators[indicator];
          const e = cell?.[reference] ?? null;
          const tier = tierOf(cell, reference);
          const inCompare = compare.includes(o.ref);
          return (
            <li key={o.ref} className={styles.result} style={{ "--i": Math.min(i, 12) } as CSSProperties}>
              <button type="button" className={styles.resultMain} onClick={() => onOpen(o.ref)}>
                <span className={styles.resultName}>{o.name}</span>
                <span className={styles.resultMeta}>{o.ref} · {nameOf(o.province)}{o.canton ? `, ${nameOf(o.canton)}` : ""} · {SECTOR_SHORT[o.activity]}</span>
              </button>
              <div className={styles.resultStats}>
                <TierBadge tier={tier} />
                <IntervalBar estimate={e} label={o.name} />
                <span className={styles.resultN}>n = {cell?.n ?? 0}</span>
              </div>
              <label className={styles.compareToggle}>
                <input type="checkbox" checked={inCompare} disabled={!inCompare && compare.length >= MAX_COMPARE}
                  onChange={() => onCompare(o.ref)} />
                Comparar
              </label>
            </li>
          );
        })}
      </ul>
      {list.length === 0 && <p className={styles.empty}>Ninguna organización ficticia cumple estos filtros.</p>}
      {list.length > shown && (
        <button type="button" className={styles.more} onClick={onMore}>Mostrar más ({list.length - shown} restantes)</button>
      )}
      <IntervalLegend />
    </div>
  );
}

function OrgDialog({ org, data, reference, nameOf, inCompare, compareFull, onCompare, onClose }: {
  org: Organisation | undefined; data: Dataset; reference: Reference; nameOf: (c: string) => string;
  inCompare: boolean; compareFull: boolean; onCompare: () => void; onClose: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (org && !d.open) d.showModal();
    if (!org && d.open) d.close();
  }, [org]);
  const p = data.parameters;
  const modalityTotal = org ? Object.values(org.modality).reduce((a, b) => a + b, 0) : 0;

  return (
    <dialog ref={ref} className={styles.dialog} aria-labelledby="org-title" onClose={onClose}
      onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      {org && (
        <div className={styles.sheet}>
          <header className={styles.sheetHead}>
            <div>
              <p className={styles.kicker}>{org.ref} · ficticia</p>
              <h2 id="org-title" className={styles.sheetTitle}>{org.name}</h2>
              <p className={styles.muted}>{nameOf(org.province)}{org.canton ? ` · ${nameOf(org.canton)}` : ""} · <span title={ACTIVITY_LABELS[org.activity]}>{SECTOR_SHORT[org.activity]}</span></p>
            </div>
            <button type="button" className={styles.iconButton} onClick={onClose} aria-label="Cerrar la ficha"><Glyph name="close" /></button>
          </header>

          <div className={styles.miniStats}>
            <span><strong>{org.responses}</strong> respuestas sintéticas</span>
            <span>Referencia: <strong>{reference === "global" ? "conjunto de respuestas" : "mismo sector"}</strong></span>
            <button type="button" className={styles.ghost} disabled={!inCompare && compareFull} onClick={onCompare}>
              <Glyph name={inCompare ? "close" : "plus"} /> {inCompare ? "Quitar del comparador" : "Añadir al comparador"}
            </button>
          </div>

          <ul className={styles.sheetList}>
            {INDICATOR_CODES.map((code) => {
              const cell = org.indicators[code];
              const e = cell[reference];
              return (
                <li key={code} className={styles.sheetRow}>
                  <div className={styles.sheetRowHead}>
                    <h3>{INDICATOR_SHORT[code]}</h3>
                    <TierBadge tier={tierOf(cell, reference)} />
                  </div>
                  <IntervalBar estimate={e} label={INDICATOR_SHORT[code]} />
                  <p className={styles.plain}>{plainSentence(cell, reference, p.n_min)}</p>
                  {MODALITY_DEPENDENT.has(code) && <p className={styles.context}>Depende de la modalidad de contratación: véase la composición abajo.</p>}
                </li>
              );
            })}
          </ul>
          <IntervalLegend />

          <details className={styles.details}>
            <summary>Composición por modalidad declarada (simulada)</summary>
            <div className={styles.stack} role="img" aria-label={Object.entries(org.modality).map(([k, v]) => `${MODALITY_LABEL[k] ?? k}: ${v}`).join("; ")}>
              {Object.entries(org.modality).map(([k, v], i) => (
                <span key={k} data-i={i} style={{ "--w": v / (modalityTotal || 1) } as CSSProperties} title={`${MODALITY_LABEL[k] ?? k}: ${v}`} />
              ))}
            </div>
            <ul className={styles.stackKey}>
              {Object.entries(org.modality).map(([k, v], i) => <li key={k}><span data-i={i} aria-hidden="true" />{MODALITY_LABEL[k] ?? k}: {v}</li>)}
            </ul>
            <p className={styles.muted}>Una organización que contrata servicios puede tener valores altos en afiliación, décimos y vacaciones sin ninguna irregularidad. Cómo mostrar esta composición sigue abierto (D-RK-04).</p>
          </details>

          <details className={styles.details}>
            <summary>Detalles metodológicos</summary>
            <div className={styles.tableWrap}>
              <table className={styles.table}>
                <thead><tr><th scope="col">Indicador</th><th scope="col">Declaran</th><th scope="col">Válidas</th><th scope="col">Fuera</th><th scope="col">Proporción</th><th scope="col">Ajustada</th><th scope="col">IC 95 %</th><th scope="col">Referencia</th></tr></thead>
                <tbody>
                  {INDICATOR_CODES.map((code) => {
                    const c = org.indicators[code];
                    const e = c[reference];
                    return (
                      <tr key={code}>
                        <th scope="row">{code}</th><td>{c.k}</td><td>{c.n}</td><td>{c.excluded}</td>
                        <td>{e ? pct(e.p, 1) : "—"}</td><td>{e ? pct(e.adjusted, 1) : "—"}</td>
                        <td>{e ? `${pct(e.low, 1)} – ${pct(e.high, 1)}` : "—"}</td><td>{e ? pct(e.reference, 1) : "—"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <ul className={styles.method}>
              <li>Intervalo de Wilson al 95 % (z = {p.z}). «Más» o «menos» solo si el intervalo entero queda por encima o por debajo de la referencia.</li>
              <li>Estimación ajustada: contracción beta-binomial hacia la referencia (m = {p.strength}); evita extremos por azar con pocas respuestas.</li>
              <li>Mínimo provisional: {p.n_min} respuestas válidas por indicador (D-RK-01). «Fuera»: NS, PNR, OM, AB, NA o «todavía no me correspondía»; no cuentan.</li>
              <li>Sin corrección por comparaciones múltiples todavía (D-RK-03): con muchas organizaciones, algunas caen en «más» o «menos» por azar.</li>
              <li>Cada indicador va por separado; no hay puntuación global (RB-13, D-RK-06). Describe lo declarado, no comprueba incumplimientos.</li>
            </ul>
          </details>

          <details className={styles.details}>
            <summary>Preparación para el análisis neutrosófico</summary>
            <p className={styles.muted}>Fuentes de evidencia que se conservan por separado (no se calculan T, I ni F: {NEUTROSOPHIC_LENS.label.toLowerCase()}, metodología pendiente).</p>
            <div className={styles.tableWrap}>
              <table className={styles.table}>
                <thead><tr><th scope="col">Indicador</th><th scope="col">Declaran la condición</th><th scope="col">Declaran lo contrario</th><th scope="col">Sin respuesta sustantiva</th><th scope="col">Amplitud del intervalo</th><th scope="col">T · I · F</th></tr></thead>
                <tbody>
                  {INDICATOR_CODES.map((code) => {
                    const s = sourcesOf(org.indicators[code], reference, p.n_min);
                    return (
                      <tr key={code}>
                        <th scope="row">{code}</th><td>{s.declaresCondition}</td><td>{s.declaresContrary}</td><td>{s.withoutSubstantiveAnswer}</td>
                        <td>{s.intervalWidth === null ? (s.belowMinimum ? "Bajo el mínimo" : "—") : pct(s.intervalWidth, 1)}</td>
                        <td>{tif(NEUTROSOPHIC_LENS.evaluate(org.indicators[code], reference, p.n_min))}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </details>
        </div>
      )}
    </dialog>
  );
}

/** T, I y F de la lente reservada: hoy siempre «Pendiente». */
function tif(triple: NeutrosophicTriple | null): string {
  return triple ? `${triple.t.toFixed(2)} · ${triple.i.toFixed(2)} · ${triple.f.toFixed(2)}` : "Pendiente";
}

function CompareView({ data, refs, reference, nameOf, onChange, onOpen }: {
  data: Dataset; refs: readonly string[]; reference: Reference; nameOf: (c: string) => string;
  onChange: (refs: string[]) => void; onOpen: (ref: string) => void;
}) {
  const [query, setQuery] = useState("");
  const byRef = new Map(data.organisations.map((o) => [o.ref, o]));
  const chosen = refs.map((r) => byRef.get(r)).filter((o): o is Organisation => o !== undefined);
  const q = fold(query);
  const options = q ? data.organisations.filter((o) => !refs.includes(o.ref) && (fold(o.name).includes(q) || fold(o.ref).includes(q))).slice(0, 8) : [];
  const full = refs.length >= MAX_COMPARE;

  return (
    <div className={styles.view}>
      <div className={styles.compareHead}>
        <ul className={styles.chips} aria-label="Organizaciones en el comparador">
          {chosen.map((o, i) => (
            <li key={o.ref} data-slot={i}>
              <button type="button" className={styles.chipName} onClick={() => onOpen(o.ref)}>{o.name}</button>
              <button type="button" className={styles.iconButton} aria-label={`Quitar ${o.name}`} onClick={() => onChange(refs.filter((r) => r !== o.ref))}><Glyph name="close" /></button>
            </li>
          ))}
          {chosen.length === 0 && <li className={styles.muted}>Añada hasta {MAX_COMPARE} organizaciones ficticias.</li>}
        </ul>
        <div className={styles.search}>
          <label htmlFor="compare-search">{full ? `Máximo ${MAX_COMPARE} organizaciones` : "Añadir organización"}</label>
          <input id="compare-search" type="search" value={query} disabled={full} autoComplete="off" placeholder="Nombre o identificador"
            onChange={(e) => setQuery(e.target.value)} />
          {q && !full && (
            <ul className={styles.searchList} aria-label="Organizaciones encontradas">
              {options.length === 0 && <li className={styles.muted}>Sin coincidencias.</li>}
              {options.map((o) => (
                <li key={o.ref}><button type="button" onClick={() => { onChange([...refs, o.ref]); setQuery(""); }}>
                  <Glyph name="plus" /> {o.name} <small>· {nameOf(o.province)}</small></button></li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {chosen.length > 0 && (
        <>
          <div className={styles.compareGrid}>
            {INDICATOR_CODES.map((code) => (
              <section key={code} className={styles.compareCard} aria-label={INDICATOR_SHORT[code]}>
                <h3>{INDICATOR_SHORT[code]}</h3>
                <ul className={styles.compareRows}>
                  {chosen.map((o, i) => {
                    const c = o.indicators[code];
                    return (
                      <li key={o.ref} data-slot={i}>
                        <span className={styles.compareName}>{o.name.replace("ORGANIZACIÓN SINTÉTICA ", "N.º ")}<small>n = {c.n}</small></span>
                        <IntervalBar estimate={c[reference]} label={o.name} />
                        <TierBadge tier={tierOf(c, reference)} compact />
                      </li>
                    );
                  })}
                </ul>
                <p className={styles.reading}>{reading(chosen, code, reference)}</p>
              </section>
            ))}
          </div>
          <IntervalLegend />
          <p className={styles.footnote}>Unos intervalos que no se superponen tampoco prueban una diferencia: con muchas comparaciones algunas aparecen por azar (D-RK-03). Ninguna comparación indica un incumplimiento.</p>
        </>
      )}
    </div>
  );
}

function reading(orgs: readonly Organisation[], code: string, reference: Reference): string {
  const short = (o: Organisation) => o.name.replace("ORGANIZACIÓN SINTÉTICA ", "N.º ");
  const missing = orgs.filter((o) => !o.indicators[code][reference]);
  const present = orgs.filter((o) => o.indicators[code][reference]);
  const parts: string[] = [];
  if (missing.length) parts.push(`${missing.map(short).join(", ")}: datos insuficientes para comparar.`);
  if (present.length < 2) {
    if (!parts.length && present.length === 1) parts.push("Añada otra organización para comparar.");
    return parts.join(" ");
  }
  const separate: string[] = [];
  for (let i = 0; i < present.length; i++) {
    for (let j = i + 1; j < present.length; j++) {
      const a = present[i];
      const b = present[j];
      if (overlap(a.indicators[code][reference], b.indicators[code][reference]) === "separate") separate.push(`${short(a)} y ${short(b)}`);
    }
  }
  parts.push(separate.length
    ? `Intervalos separados: ${separate.join("; ")}. Los demás se superponen.`
    : "Los intervalos se superponen: los datos no permiten distinguirlas.");
  return parts.join(" ");
}

