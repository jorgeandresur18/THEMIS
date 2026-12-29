// 039: modelo del observatorio laboral experimental (datos oficiales abiertos, solo local).
// Ejecutar desde apps/web: node --test tests/observatory.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import {
  COL, CV_THRESHOLD, EMPTY_QUERY, MAX_COMPARE, SINGLE_SOURCE, compareDecimal, evidenceOf, formatDecimal, formatMoney,
  formatPct, informationStates, otherInstitutionsState, parseQuery, sheetFamily, textBlock, timelineOf, orgKindOf, quintileBins, searchCompanies, sourceStates, territoryValue, toggleCompare,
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
  assert.match(onlySri.find((e) => e.id === "coverage").detail, /SRI: registrado en la fuente/);
});

// ---------------------------------------------------------------------------------------------
// 039-A: organizaciones sociales (SUIOS). Datos SYN «SINTÉTICA» construidos aquí.

const SUIOS = {
  code: "0000000001", name: "SYN FUNDACIÓN SINTÉTICA", ruc: null, ruc_note: "absent", type: "fundacion",
  classification: "Fundaciones", status: "registered", status_label: "Registrada", agreement: "SYN-1", date: "2001-02-03",
  institution: "SYN MINISTERIO SINTÉTICO", province: "09", canton: "0901", location_note: null, scope: null,
};

test("una sola fuente: «Comparación no disponible», nunca «sin discrepancias»", () => {
  for (const d of [{ sri: SRI }, { suios: SUIOS }, { scvs: SCVS }]) {
    const disc = evidenceOf(d, CTX).find((e) => e.id === "discrepancy");
    assert.equal(disc.detail, SINGLE_SOURCE);
    assert.doesNotMatch(disc.detail, /sin discrepancias/i);
  }
  const both = evidenceOf({ scvs: SCVS, sri: SRI }, CTX).find((e) => e.id === "discrepancy");
  assert.match(both.detail, /Sin discrepancias detectadas/);
});

test("estado de cada fuente: registrado, no encontrado, sin cobertura, no disponible y pendiente", () => {
  const st = (d) => Object.fromEntries(sourceStates(d).map((x) => [x.source, x.state]));
  assert.deepEqual(st({ suios: SUIOS }), { SRI: "unavailable", SCVS: "no_coverage", SUIOS: "registered" });
  assert.deepEqual(st({ suios: { ...SUIOS, ruc: "0990000009001" } }), { SRI: "not_found", SCVS: "no_coverage", SUIOS: "registered" });
  assert.deepEqual(st({ scvs: SCVS, sri: SRI }), { SRI: "registered", SCVS: "registered", SUIOS: "no_coverage" });
  assert.deepEqual(st({ sri: SRI }), { SRI: "registered", SCVS: "not_found", SUIOS: "not_found" });
  const cand = st({ suios: SUIOS, entity_candidates: [{ id: "R0990000004001", name: "SYN FUNDACIÓN SINTÉTICA", ruc: "0990000004001", province: "09", sources: "R" }] });
  assert.equal(cand.SRI, "candidate");
  assert.equal(st({ sri: SRI, suios_candidates: [{ id: "O0000000001", name: "x", province: "09" }] }).SUIOS, "candidate");
});

test("estado de la información: confirmada, ausente, contradictoria, no comparable y pendiente", () => {
  const by = (d) => Object.fromEntries(informationStates(d).map((x) => [x.field, x.category]));
  const linked = by({ sri: SRI, suios: { ...SUIOS, ruc: SRI.ruc }, suios_link: { basis: "ruc_suios", ruc: SRI.ruc } });
  assert.equal(linked.RUC, "confirmed");
  assert.equal(linked.Estado, "not_comparable"); // tributario y registral no se combinan
  assert.equal(linked["Vinculación entre fuentes"], "confirmed");
  assert.equal(by({ suios: SUIOS }).RUC, "absent");
  assert.equal(by({ suios: SUIOS, entity_candidates: [{ id: "R1", name: "x", province: "09", sources: "R" }] }).RUC, "pending");
  assert.equal(by({ suios: { ...SUIOS, ruc: "0990000009001" }, suios_2022: { ruc: "0990000008001", ruc_note: "juridical" } }).RUC, "contradictory");
  assert.equal(by({ suios: { ...SUIOS, date: null, date_raw: "04-12-0031" } })["Fecha de constitución o acuerdo"], "pending");
  for (const x of informationStates({ suios: SUIOS })) assert.doesNotMatch(x.detail, /puntuaci|incumpl|infractor/i);
});

test("evidencia SUIOS: estados registral y tributario distintos se muestran sin concluir", () => {
  const ev = evidenceOf({ sri: SRI, suios: { ...SUIOS, ruc: SRI.ruc, status: "dissolved", status_label: "Disuelta" } }, CTX);
  const disc = ev.find((e) => e.id === "discrepancy");
  assert.equal(disc.state, "warning");
  assert.match(disc.detail, /significados distintos/);
  const abs = evidenceOf({ suios: { ...SUIOS, date: null, date_raw: "04-12-0031" } }, CTX).find((e) => e.id === "absence");
  assert.match(abs.detail, /no es cero ni indica irregularidad/);
  assert.match(abs.detail, /04-12-0031/);
});

const SROWS = [
  [...row("O0000000001", "SYN FUNDACIÓN SINTÉTICA", null, "09", "0901", null, null, null, null, null, "O", null), "fundacion", "registered", 0, "candidate"],
  [...row("R0990000004001", "SYN FUNDACIÓN SINTÉTICA", "0990000004001", "09", "0901", "Q", null, null, null, null, "RO", "active"), "corporacion_1", "dissolved", 1, "ruc_suios"],
  [...row("E9", "SYN COMPAÑÍA SINTÉTICA SA", "0990000009001", "09", "0901", "Q", "2", 2025, "10", 1, "SR", "active"), "mercantil", null, null, null],
  [...row("R0990000005001", "SYN SOCIEDAD SINTÉTICA", "0990000005001", "17", "1701", "G", null, null, null, null, "R", "active"), "no_determinado", null, null, null],
];
const SFOLDED = SROWS.map((r) => r[COL.name].normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase());

test("filtros 039-A: tipo, estado registral, institución, fuente SUIOS y cobertura", () => {
  const ids = (p) => searchCompanies(SROWS, SFOLDED, q(p)).rows.map((r) => r[0]);
  assert.deepEqual(ids({ kind: "fundacion" }), ["O0000000001"]);
  assert.deepEqual(ids({ kind: "mercantil" }), ["E9"]);
  assert.deepEqual(ids({ kind: "no_determinado" }), ["R0990000005001"]);
  assert.deepEqual(ids({ reg: "dissolved" }), ["R0990000004001"]);
  assert.deepEqual(ids({ inst: "0" }), ["O0000000001"]);
  assert.deepEqual(ids({ source: "suios" }), ["O0000000001", "R0990000004001"]);
  assert.deepEqual(ids({ source: "suios_only" }), ["O0000000001"]);
  assert.deepEqual(ids({ source: "sri_only" }), ["R0990000005001"]);
  assert.deepEqual(ids({ coverage: "single" }), ["O0000000001", "R0990000005001"]);
  assert.deepEqual(ids({ coverage: "multi" }), ["R0990000004001", "E9"]);
  assert.deepEqual(ids({ coverage: "candidate" }), ["O0000000001"]);
  const p = parseQuery(new URLSearchParams("kind=evil&reg=registered&inst=12&coverage=x"));
  assert.equal(p.kind, "");
  assert.equal(p.reg, "registered");
  assert.equal(p.inst, "12");
  assert.equal(p.coverage, "");
});

test("mapa SUIOS: territorio sin registros es «Sin dato», no cero; porcentaje derivado", () => {
  const ind = (id, kind = "count") => ({ id, label: "x", unit: "u", source: "SUIOS", period: "2026-12-26", level: "province", kind });
  assert.equal(territoryValue({ name: "SYN" }, ind("suios.all")).value, null);
  assert.equal(territoryValue({ name: "SYN" }, ind("suios.all")).display, "Sin dato");
  const u = { suios: { all: 40, registered: 30, linked: 10, by_type: { fundacion: 5, corporacion_1: 20, corporacion_3: 2 } } };
  assert.equal(territoryValue(u, ind("suios.registered")).value, 30);
  assert.equal(territoryValue(u, ind("suios.corporacion")).value, 22);
  assert.equal(territoryValue({ suios: { all: 3, by_type: { otras_os: 3 } } }, ind("suios.fundacion")).value, null);
  const pct = territoryValue(u, ind("suios.linked_pct", "rate"));
  assert.equal(pct.value, 25);
  assert.match(pct.note, /Derivado por THEMIS/);
});

test("la página interna del observatorio sigue oculta y no usa el conjunto sintético", () => {
  assert.equal(isInternalPath("/observatory"), true);
  // 051: los datos de la construcción pública alimentan /observatorio y /directorio.
  assert.equal(isInternalPath("/observatory/companies"), false);
  assert.equal(isInternalPath("/observatoryx"), false);
  const src = ["observatory.tsx", "model.ts", "store.ts"].map((f) => readFileSync(new URL(`../app/observatory/${f}`, import.meta.url), "utf8")).join("\n");
  assert.doesNotMatch(src, /SYN-RANK|ranking-prototype\/data|research\/ranking/);
  assert.doesNotMatch(src, /\/api\/v1/);
});

// ---------------------------------------------------------------------------------------------
// 039-B: ficha compacta, cronología y textos largos. Datos SYN «SINTÉTICA».

const TCTX = { sriVersion: "2026-12-01", scvsYear: 2025, suiosVersion: "2026-12-26", sdhCut: "2022-08",
  downloads: { SRI: "2026-12-26", SCVS: "2026-12-26", SUIOS: "2026-12-26", "SDH-OS": "2026-12-26" } };

test("cronología: solo fechas publicadas, ordenadas y con su tipo; sin fechas no válidas", () => {
  const d = { sri: SRI, suios: { ...SUIOS, ruc: SRI.ruc }, suios_2022: { ruc: null, ruc_note: "absent", updated: "2017-07-28" } };
  const tl = timelineOf(d, TCTX);
  assert.deepEqual(tl.filter((x) => x.kind === "event").map((x) => x.source).sort(), ["SRI", "SUIOS"]);
  assert.ok(tl.some((x) => x.date === "2001-02-03" && x.source === "SUIOS"));
  assert.ok(tl.every((x, i) => i === 0 || tl[i - 1].date <= x.date));
  const downloads = tl.filter((x) => x.kind === "download");
  assert.equal(downloads.length, 1); // una sola entrada por fecha de descarga
  assert.match(downloads[0].label, /SRI, SUIOS, SDH 2022/);
  assert.ok(tl.some((x) => x.kind === "update" && x.historical));
  assert.ok(tl.some((x) => x.kind === "cut" && x.date === "2022-08"));
  const bad = timelineOf({ suios: { ...SUIOS, date: null, date_raw: "04-12-0031" } }, TCTX);
  assert.ok(bad.every((x) => x.date !== "04-12-0031"));
  assert.ok(bad.every((x) => x.kind === "download"));
  assert.equal(timelineOf({ scvs: SCVS }, { ...TCTX, downloads: {} }).every((x) => x.kind !== "download"), true);
});

test("presentación según cobertura: familia, tipo y otras instituciones", () => {
  assert.equal(sheetFamily({ scvs: SCVS, sri: SRI }), "mercantil");
  assert.equal(sheetFamily({ suios: SUIOS }), "social");
  assert.equal(sheetFamily({ sri: SRI }), "tributaria");
  assert.equal(orgKindOf({ suios: SUIOS }), "fundacion");
  assert.equal(orgKindOf({ sri: SRI }), "no_determinado");
  assert.equal(otherInstitutionsState({ suios: SUIOS, suios_2022: { ruc: null, ruc_note: "absent" } }).state, "registered");
  assert.equal(otherInstitutionsState({ suios: SUIOS, sgdpn_acts: [{ kind: "personeria", number: "SYN-1", date: null, service: null, province: null }] }).state, "candidate");
  assert.equal(otherInstitutionsState({ suios: SUIOS }).state, "not_found");
  assert.equal(otherInstitutionsState({ scvs: SCVS }).state, "no_coverage");
});

test("texto largo: se conserva completo, con vista previa y marca de recorte explícita", () => {
  assert.equal(textBlock(null), null);
  assert.equal(textBlock("   "), null);
  const short = textBlock("SYN ÁMBITO SINTÉTICO");
  assert.equal(short.long, false);
  assert.equal(short.preview, "SYN ÁMBITO SINTÉTICO");
  const longText = "SYN FINES SINTÉTICOS ".repeat(40).trim();
  const b = textBlock(longText);
  assert.equal(b.long, true);
  assert.equal(b.text, longText);
  assert.ok(b.preview.length < longText.length && b.preview.endsWith("…"));
  assert.equal(textBlock(`${longText} […]`).truncated, true);
});
