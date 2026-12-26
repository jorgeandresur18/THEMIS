// 039: modelo del observatorio laboral experimental (datos oficiales abiertos, solo local).
// Ejecutar desde apps/web: node --test tests/observatory.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import {
  COL, CV_THRESHOLD, EMPTY_QUERY, MAX_COMPARE, compareDecimal, evidenceOf, formatDecimal, formatMoney,
  formatPct, parseQuery, quintileBins, searchCompanies, territoryValue, toggleCompare,
} from "../app/observatory/model.ts";
import { isInternalPath } from "../lib/public-profile.ts";

const row = (id, name, ruc, province, canton, section, segment, year, revenue, employees, sources, status) =>
  [id, name, ruc, province, canton, section, segment, year, revenue, employees, sources, status];
// RUC con dígito verificador inválido (módulo 11) y nombres SYN «SINTÉTICA» (RB-14): no existen.
const ROWS = [
  row("E1", "SYN ALFA SINTÉTICA SA", "0199999999001", "01", "0101", "G", "2", 2025, "1500.50", 12, "SR", "active"),
  row("E2", "SYN BETA SINTÉTICA CIA LTDA", "0990000002001", "09", "0901", "C", "4", 2025, "99000", 300, "SR", "inactive"),
  row("E3", "SYN GAMMA SINTÉTICA SA", null, "17", null, "G", "1", 2024, null, null, "S", null),
  row("R0990000004001", "SYN DELTA SOCIEDAD SINTÉTICA", "0990000004001", "09", "0901", "G", null, null, null, null, "R", "active"),
  row("E5", "SYN ÉPSILON ANÓNIMA SINTÉTICA", "1790000005001", "17", "1701", "F", "3", 2025, "-20.75", 0, "SR", "suspended"),
];
const FOLDED = ROWS.map((r) => r[COL.name].normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase());
const q = (patch) => ({ ...EMPTY_QUERY, ...patch });

test("compareDecimal ordena cadenas decimales sin coma flotante y deja los nulos al final", () => {
  assert.equal(compareDecimal("10", "9.99"), 1);
  assert.equal(compareDecimal("-20.75", "0"), -1);
  assert.equal(compareDecimal("0.10", "0.1"), 0);
  assert.equal(compareDecimal("-0", "0.00"), 0);
  assert.equal(compareDecimal("-5", "-10"), 1);
  assert.equal(compareDecimal("123456789012345678.01", "123456789012345678.001"), 1);
  assert.equal(compareDecimal(null, "1"), 1);
  assert.equal(compareDecimal("1", null), -1);
});

test("un valor ausente se muestra como «Sin dato», nunca como cero", () => {
  assert.equal(formatDecimal(null), "Sin dato");
  assert.equal(formatMoney(null), "Sin dato");
  assert.equal(formatPct(undefined), "Sin dato");
  assert.equal(formatDecimal("0"), "0");
  assert.equal(formatDecimal("3617751"), "3.617.751");
  assert.equal(formatMoney("1500.50"), "US$ 1.500");
  assert.equal(formatPct("41.3"), "41,3 %");
});

test("búsqueda por razón social sin tildes, por prefijo de RUC y con filtros combinados", () => {
  assert.deepEqual(searchCompanies(ROWS, FOLDED, q({ q: "epsilon" })).rows.map((r) => r[0]), ["E5"]);
  assert.deepEqual(searchCompanies(ROWS, FOLDED, q({ q: "0990" })).rows.map((r) => r[0]), ["E2", "R0990000004001"]);
  assert.deepEqual(searchCompanies(ROWS, FOLDED, q({ province: "09", section: "G" })).rows.map((r) => r[0]), ["R0990000004001"]);
  assert.equal(searchCompanies(ROWS, FOLDED, q({ source: "sri_only" })).total, 1);
  assert.equal(searchCompanies(ROWS, FOLDED, q({ source: "scvs" })).total, 4);
  assert.equal(searchCompanies(ROWS, FOLDED, q({ source: "both" })).total, 3);
  assert.equal(searchCompanies(ROWS, FOLDED, q({ status: "active" })).total, 2);
  assert.equal(searchCompanies(ROWS, FOLDED, q({ canton: "0901", segment: "4" })).total, 1);
});

test("orden por ingresos: mayor a menor, negativos antes que los nulos y los nulos al final", () => {
  const ids = searchCompanies(ROWS, FOLDED, q({ sort: "revenue" })).rows.map((r) => r[0]);
  assert.deepEqual(ids, ["E2", "E1", "E5", "E3", "R0990000004001"]);
  const emp = searchCompanies(ROWS, FOLDED, q({ sort: "employees" })).rows.map((r) => r[0]);
  assert.deepEqual(emp.slice(0, 3), ["E2", "E1", "E5"]);
});

test("paginación acotada y parámetros inválidos descartados", () => {
  const r = searchCompanies(ROWS, FOLDED, q({ page: 9 }), 2);
  assert.equal(r.pages, 3);
  assert.equal(r.page, 3);
  assert.equal(r.rows.length, 1);
  const p = parseQuery(new URLSearchParams("province=1;drop&canton=0901&section=Z&segment=9&source=x&sort=evil&page=-4&status=active"));
  assert.equal(p.province, "");
  assert.equal(p.canton, "0901");
  assert.equal(p.section, "");
  assert.equal(p.segment, "");
  assert.equal(p.source, "");
  assert.equal(p.sort, "name");
  assert.equal(p.page, 1);
  assert.equal(p.status, "active");
});

test("el comparador admite como máximo tres elementos", () => {
  let list = [];
  for (const id of ["a", "b", "c", "d"]) list = toggleCompare(list, id);
  assert.equal(list.length, MAX_COMPARE);
  assert.deepEqual(toggleCompare(list, "b"), ["a", "c"]);
});

const IND_RATE = { id: "enemdu_a.adecuado", label: "Empleo adecuado", unit: "%", source: "ENEMDU-A", period: "2025", level: "province", kind: "rate", estimate: true };
const IND_GROWTH = { id: "reess.growth", label: "Variación", unit: "%", source: "REESS", period: "2026-05", level: "province", kind: "change" };

test("estimaciones: baja precisión con CV mayor que el umbral y ausencias sin dato", () => {
  const ok = territoryValue({ enemdu_a: { adecuado: { 2025: { value: "44.9", cv: "3.5", low: "41.8", high: "47.9" } } } }, IND_RATE);
  assert.equal(ok.value, 44.9);
  assert.equal(ok.lowPrecision, false);
  const low = territoryValue({ enemdu_a: { adecuado: { 2025: { value: "20", cv: String(CV_THRESHOLD + 0.1) } } } }, IND_RATE);
  assert.equal(low.lowPrecision, true);
  assert.equal(territoryValue({ enemdu_a: {} }, IND_RATE).value, null);
  assert.equal(territoryValue(undefined, IND_RATE).display, "Sin dato");
  const g = territoryValue({ reess: { latest: "110", year_ago: "100" } }, IND_GROWTH);
  assert.ok(Math.abs(g.value - 10) < 1e-9);
  assert.match(g.note, /Derivado por THEMIS/);
  assert.equal(territoryValue({ reess: { latest: "110", year_ago: null } }, IND_GROWTH).value, null);
});

test("quintiles: sin dato y baja precisión no se colorean como un valor", () => {
  const m = new Map([
    ["01", { value: 1 }], ["02", { value: 2 }], ["03", { value: 3 }], ["04", { value: 4 }], ["05", { value: 5 }],
    ["06", { value: null }], ["07", { value: 9, lowPrecision: true }],
  ]);
  const bin = quintileBins(m);
  assert.deepEqual(["01", "02", "03", "04", "05"].map(bin), [0, 1, 2, 3, 4]);
  assert.equal(bin("06"), "none");
  assert.equal(bin("07"), "insufficient");
  assert.equal(bin("99"), "none");
});

const CTX = { scvsYear: 2025, sriVersion: "2026-12-01", employeesWarning: 100000, validation: { SCVS: "ok", SRI: "ok" } };
const SCVS = {
  exp: "1", ruc: "0199999999001", name: "SYN ALFA SINTÉTICA SA", type: "ANÓNIMA", province: "01", year: 2025, segment: "2",
  ciiu: "G4690.00", section: "G", employees: 12, ingresos_ventas: "1500.50", utilidad_neta: null,
  utilidad_an_imp: "10", activos: "5", patrimonio: "1", dup_ruc: false,
};
const SRI = { ruc: "0199999999001", name: "SYN ALFA SINTÉTICA SA", status: "active", province: "01", canton: "0101", ciiu: "G469000", since: "2001-01-01", open_establishments: 1, establishments: 1 };

test("componentes de evidencia: seis, separados y sin valor combinado", () => {
  const ev = evidenceOf({ scvs: SCVS, sri: SRI }, CTX);
  assert.deepEqual(ev.map((e) => e.id), ["quality", "absence", "discrepancy", "coverage", "uncertainty", "temporal"]);
  for (const e of ev) {
    assert.deepEqual(Object.keys(e).sort(), ["detail", "id", "label", "state"]);
    assert.doesNotMatch(e.detail, /verdad|falsedad|puntuaci/i);
  }
  assert.equal(ev.find((e) => e.id === "discrepancy").state, "ok");
});

test("evidencia: discrepancias, ausencias y fuentes con observaciones", () => {
  const ev = evidenceOf({ scvs: { ...SCVS, province: "09", employees: 2_000_000, ingresos_ventas: null, utilidad_an_imp: null }, sri: SRI },
    { ...CTX, validation: { SCVS: "review", SRI: "ok" } });
  const by = Object.fromEntries(ev.map((e) => [e.id, e]));
  assert.equal(by.quality.state, "warning");
  assert.equal(by.absence.state, "missing");
  assert.match(by.absence.detail, /no es cero/);
  assert.match(by.discrepancy.detail, /provincia/);
  assert.match(by.discrepancy.detail, /posible error de captura/);
  const onlySri = evidenceOf({ sri: SRI }, CTX);
  assert.match(onlySri.find((e) => e.id === "coverage").detail, /Solo en el RUC/);
});

test("el observatorio es una ruta interna y no usa el conjunto sintético", () => {
  assert.equal(isInternalPath("/observatory"), true);
  assert.equal(isInternalPath("/observatory/companies"), true);
  assert.equal(isInternalPath("/observatoryx"), false);
  const src = ["observatory.tsx", "model.ts", "store.ts"].map((f) => readFileSync(new URL(`../app/observatory/${f}`, import.meta.url), "utf8")).join("\n");
  assert.doesNotMatch(src, /SYN-RANK|ranking-prototype\/data|research\/ranking/);
  assert.doesNotMatch(src, /\/api\/v1/);
});
