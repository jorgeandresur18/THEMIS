// 038: modelo del explorador experimental de clasificación. Solo datos FICTICIOS.
// Ejecutar desde apps/web: node --test tests/ranking-prototype.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { NEUTROSOPHIC_LENS, sourcesOf } from "../app/ranking-prototype/lens.ts";
import {
  EMPTY_FILTERS, INDICATOR_CODES, filterOrganisations, heatBin, heatLabel, overlap, parseDataset,
  plainSentence, sortOrganisations, summarise, tierOf, toggleCompare,
} from "../app/ranking-prototype/model.ts";
import { isInternalPath } from "../lib/public-profile.ts";

const est = (p, low, high, tier, reference = 0.3) => ({ p, adjusted: p, low, high, reference, tier });
const cell = (k, n, excluded, e) => ({ k, n, excluded, global: e, activity: e });
function org(num, province, activity, cells) {
  return {
    ref: `SYN-ORG-${String(num).padStart(4, "0")}`, name: `ORGANIZACIÓN SINTÉTICA ${String(num).padStart(4, "0")}`,
    province, canton: `${province}01`, activity, responses: 30, modality: { dependent_contract: 30 },
    indicators: Object.fromEntries(INDICATOR_CODES.map((c) => [c, cells[c] ?? cell(2, 4, 26, null)])),
  };
}
const ORGS = [
  org(1, "01", "act_g01", { "IND-AFI": cell(15, 25, 5, est(0.6, 0.41, 0.77, "more")) }),
  org(2, "09", "act_g04", { "IND-AFI": cell(2, 28, 2, est(0.07, 0.02, 0.23, "less")) }),
  org(3, "09", "act_g04", { "IND-AFI": cell(8, 26, 4, est(0.31, 0.17, 0.5, "indistinct")) }),
  org(4, "17", "act_g01", {}),
];
const DOC = {
  format: "THEMIS-RANK-PROTO v1", version: "SYN-RANK-0.1", synthetic: true,
  parameters: { seed: 1, organisations: 4, n_min: 10, n_min_territory: 30, min_orgs_territory: 3, z: 1.96, strength: 10, dpa_sha256: null, method: "037" },
  indicators: INDICATOR_CODES.map((code) => ({ code, label: code, variable: "V05" })),
  activities: ["act_g01", "act_g04"], references: {}, responses: 120, organisations: ORGS,
  groups: { province: { "09": { responses: 60, organisations: 2, indicators: { "IND-AFI": { k: 10, n: 54, excluded: 6, estimate: null } } } }, canton: {}, sector: {} },
};
const FILTERS = { ...EMPTY_FILTERS, indicator: "IND-AFI", reference: "global" };

test("el conjunto se valida y rechaza lo que no sea sintético", () => {
  assert.ok(parseDataset(JSON.stringify(DOC)));
  assert.equal(parseDataset("{"), null);
  assert.equal(parseDataset(JSON.stringify({ ...DOC, synthetic: false })), null);
  const real = { ...DOC, organisations: [{ ...ORGS[0], name: "EMPRESA REAL S.A." }] };
  assert.equal(parseDataset(JSON.stringify(real)), null);
  const ruc = { ...DOC, organisations: [{ ...ORGS[0], ref: "0190000000001" }] };
  assert.equal(parseDataset(JSON.stringify(ruc)), null);
  const badInterval = { ...DOC, organisations: [org(9, "01", "act_g01", { "IND-AFI": cell(1, 20, 0, est(0.5, 0.8, 0.2, "more")) })] };
  assert.equal(parseDataset(JSON.stringify(badInterval)), null);
});

test("resumen: clasificadas e insuficientes", () => {
  const s = summarise(DOC, "global");
  assert.equal(s.organisations, 4);
  assert.equal(s.classified, 3);
  assert.equal(s.insufficient, 1);
  assert.deepEqual(s.distribution["IND-AFI"], { more: 1, indistinct: 1, less: 1, insufficient: 1 });
  assert.equal(s.distribution["IND-PAG"].insufficient, 4);
});

test("filtros por nombre, territorio, sector, disponibilidad y grupo", () => {
  const refs = (f) => filterOrganisations(ORGS, { ...FILTERS, ...f }).map((o) => o.ref.slice(-1));
  assert.deepEqual(refs({ query: "sintetica 0002" }), ["2"]);
  assert.deepEqual(refs({ province: "09" }), ["2", "3"]);
  assert.deepEqual(refs({ canton: "0101" }), ["1"]);
  assert.deepEqual(refs({ activity: "act_g01" }), ["1", "4"]);
  assert.deepEqual(refs({ availability: "insufficient" }), ["4"]);
  assert.deepEqual(refs({ availability: "classified" }), ["1", "2", "3"]);
  assert.deepEqual(refs({ tier: "less" }), ["2"]);
  assert.deepEqual(refs({ tier: "more", indicator: "IND-PAG" }), []);
});

test("orden: por grupo y nombre por omisión, sin estimación al final", () => {
  const order = (key, desc = true) => sortOrganisations(ORGS, key, "IND-AFI", "global", desc).map((o) => o.ref.slice(-1));
  assert.deepEqual(order("tier"), ["1", "3", "2", "4"]);
  assert.deepEqual(order("adjusted"), ["1", "3", "2", "4"]);
  assert.deepEqual(order("adjusted", false), ["2", "3", "1", "4"]);
  assert.deepEqual(order("name"), ["1", "2", "3", "4"]);
});

test("mapa de calor: tramos y estados sin valor", () => {
  assert.equal(heatBin(undefined), "none");
  assert.equal(heatBin({ k: 1, n: 5, excluded: 0, estimate: null }), "insufficient");
  assert.equal(heatBin({ k: 0, n: 40, excluded: 0, estimate: est(0.05, 0, 0.1, "less") }), 0);
  assert.equal(heatBin({ k: 0, n: 40, excluded: 0, estimate: est(0.3, 0.2, 0.4, "indistinct") }), 3);
  assert.equal(heatBin({ k: 0, n: 40, excluded: 0, estimate: est(0.55, 0.4, 0.7, "more") }), 4);
  assert.match(heatLabel(4), /o más/);
  assert.equal(heatLabel("insufficient"), "Datos insuficientes");
});

test("comparador: máximo tres y lectura prudente de los intervalos", () => {
  assert.deepEqual(toggleCompare(["a", "b", "c"], "d"), ["a", "b", "c"]);
  assert.deepEqual(toggleCompare(["a", "b"], "a"), ["b"]);
  const a = ORGS[0].indicators["IND-AFI"].global;
  const b = ORGS[1].indicators["IND-AFI"].global;
  const c = ORGS[2].indicators["IND-AFI"].global;
  assert.equal(overlap(a, b), "separate");
  assert.equal(overlap(a, c), "overlap");
  assert.equal(overlap(a, null), "unknown");
});

test("ficha: frases sin lenguaje de incumplimiento", () => {
  for (const o of ORGS) {
    for (const code of INDICATOR_CODES) {
      const text = plainSentence(o.indicators[code], "global", 10);
      assert.doesNotMatch(text.toLowerCase(), /infract|incumpl|viola|ilegal/);
    }
  }
  assert.match(plainSentence(ORGS[3].indicators["IND-AFI"], "global", 10), /al menos 10/);
});

test("neutrosófico: fuentes separadas y sin fórmula", () => {
  const s = sourcesOf(ORGS[0].indicators["IND-AFI"], "global", 10);
  assert.deepEqual([s.declaresCondition, s.declaresContrary, s.withoutSubstantiveAnswer, s.belowMinimum], [15, 10, 5, false]);
  const low = sourcesOf(ORGS[3].indicators["IND-AFI"], "global", 10);
  assert.equal(low.belowMinimum, true);
  assert.equal(low.intervalWidth, null);
  assert.equal(NEUTROSOPHIC_LENS.status, "reserved");
  assert.equal(NEUTROSOPHIC_LENS.evaluate(ORGS[0].indicators["IND-AFI"], "global", 10), null);
  assert.equal(tierOf(undefined, "global"), "insufficient");
});

test("aislamiento: perfil público, sin API científica ni puntuación compuesta", () => {
  assert.equal(isInternalPath("/ranking-prototype"), true);
  assert.equal(isInternalPath("/ranking-prototype/data"), true);
  for (const file of ["explorer.tsx", "model.ts", "lens.ts", "heat-map.tsx", "charts.tsx", "data/route.ts", "territory/[file]/route.ts"]) {
    const text = readFileSync(new URL(`../app/ranking-prototype/${file}`, import.meta.url), "utf8");
    assert.doesNotMatch(text, /\/api\/v1|research-service|research_service|fetch\(["'`]https?:/, file);
    assert.doesNotMatch(text, /\bscore\b|composite/i, file);
  }
});
