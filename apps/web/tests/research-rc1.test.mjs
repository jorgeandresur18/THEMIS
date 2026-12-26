// 030 (ADR-0032, Propuesto): S1 v0.3 de THEMIS RC1. Ocupación (Q4b), V06a derivada de V05 = Sí,
// pantalla de beneficios laborales, catálogo CIUO 08 y mapa de píxeles. Solo datos sintéticos.
// Ejecutar desde apps/web: node --test tests/research-rc1.test.mjs
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import test from "node:test";
import { S1_ITEM_ROWS, fromRoute } from "../app/research-prototype/employer.ts";
import {
  EMPLOYER, advance, answerConsent, answerEmployer, answerF1, answerF2, answerItem, back, buildRecord,
  enabledItems, initialState, isEnabled, requestSubmit, revisit, toggleMulti,
  visibleOptions, withVariant,
} from "../app/research-prototype/flow.ts";
import {
  CONSENT_SUMMARY, DPA_CATALOG_VERSION, EMPLOYER_PROMPTS, ITEM_BY_ID, RC1_ORDER, S1_V03_DICTIONARY_VERSION,
  TENSE_OPTIONS, TENSE_TEXTS, inTense,
  S1_V03_INSTRUMENT_VERSION, S1_V03_PINNED_FINGERPRINT, V21_CODES,
  S1_V04_DICTIONARY_VERSION, S1_V04_INSTRUMENT_VERSION, S1_V04_PINNED_FINGERPRINT, V04_SERVICES_CODES, V04_UNINVOICED,
} from "../app/research-prototype/instrument.ts";
import {
  activateOccupations, occupationGroupName, parseOccupations, searchOccupations, stem,
} from "../app/research-prototype/occupation.ts";
import { codesOf, parsePixelMap, runsOf } from "../app/research-prototype/pixel-map.ts";
import { blockOf } from "../app/research-prototype/presentation.ts";
import { dpaCatalogFile } from "../lib/h11-snapshot.ts";

const PROVENANCE_ROW = ["Q11a.P", "V06a_P", ["derived", "declared"], [], false, false];

test("S1 v0.3 reproduce la huella anclada del backend", () => {
  const rows = [];
  for (const id of RC1_ORDER) {
    const i = ITEM_BY_ID[id];
    rows.push([i.id, i.variable, [...i.codes], [...i.states].sort(), i.territorial, i.multi]);
    if (id === "Q11a") rows.push(PROVENANCE_ROW);
  }
  for (const [id, variable, codes, states] of S1_ITEM_ROWS) rows.push([id, variable, [...codes], [...states].sort(), false, false]);
  const payload = { catalog: DPA_CATALOG_VERSION, dictionary: S1_V03_DICTIONARY_VERSION, items: rows, version: S1_V03_INSTRUMENT_VERSION };
  assert.equal(createHash("sha256").update(JSON.stringify(payload), "utf8").digest("hex"), S1_V03_PINNED_FINGERPRINT);
  assert.equal(V21_CODES.length, 43);
});

function start() {
  let s = withVariant(initialState, "S1", true);
  s = answerF2(answerF1(answerConsent(s, "accept"), "yes"), "yes");
  return advance(s); // primera pregunta
}

function goTo(s, id) {
  while (s.step !== id) s = advance(s);
  return s;
}

test("V06a se deriva de V05 = Sí, con su procedencia; si no, se pregunta", () => {
  let s = goTo(start(), "Q10");
  s = advance(answerItem(s, "Q10", "yes"));
  assert.equal(s.step, "Q11b", "Q11a no se presenta con V05 = Sí");
  assert.ok(!isEnabled(s, "Q11a") && isEnabled(s, "Q11c"));
  let rec = buildRecord(requestSubmit(s), "SYN-K02-x");
  assert.equal(rec.M01a, S1_V03_INSTRUMENT_VERSION);
  assert.deepEqual([rec.V05, rec.V06a, rec.V06a_P], ["yes", "yes", "derived"]);
  assert.equal(rec.V06b, "OM", "Q11b presentada y sin responder");
  // Cambiar a «No» vuelve a preguntar Q11a y descarta lo que dependía de la derivación.
  s = answerItem(s, "Q11b", "from_start");
  s = back(s);
  assert.equal(s.step, "Q10");
  s = answerItem(s, "Q10", "no");
  assert.equal(s.answers.Q11b, undefined);
  s = advance(s);
  assert.equal(s.step, "Q11a");
  rec = buildRecord(requestSubmit(s), "SYN-K02-x");
  assert.deepEqual([rec.V05, rec.V06a, rec.V06a_P, rec.V06b], ["no", "OM", "declared", "SE"]);
  // Sin respuesta en Q10, tampoco se deduce nada.
  for (const value of [null, "NS", "PNR"]) {
    const t = answerItem(goTo(start(), "Q10"), "Q10", value);
    const r = buildRecord(requestSubmit(advance(t)), "SYN-K02-x");
    assert.equal(r.V06a_P, "declared", String(value));
  }
});

test("los cuatro beneficios se preguntan de uno en uno y cada uno se responde por separado", () => {
  const BEN = ["Q15.01", "Q15.02", "Q15.03", "Q15.04"];
  let s = goTo(start(), "Q15.01");
  assert.deepEqual(s.presented.filter((id) => BEN.includes(id)), ["Q15.01"], "solo el primero está presentado");
  for (const id of BEN) assert.equal(blockOf(id, true), "Beneficios laborales");
  // Enviar ahora: los no presentados son AB, el presentado sin respuesta es OM.
  let rec = buildRecord(requestSubmit(s), "SYN-K02-x");
  assert.deepEqual([rec.V14_01, rec.V14_02, rec.V14_03, rec.V14_04], ["OM", "AB", "AB", "AB"]);
  // Secuencia: 1 → 2 → 3 → 4 → organización; al volver se conservan las respuestas.
  s = advance(s);
  assert.equal(s.step, "Q15.02");
  s = advance(answerItem(s, "Q15.02", "not_received"));
  s = advance(answerItem(s, "Q15.03", "not_due_yet"));
  assert.equal(s.step, "Q15.04");
  s = back(back(s));
  assert.equal(s.step, "Q15.02");
  assert.equal(s.answers["Q15.02"], "not_received");
  s = goTo(s, "Q15.04");
  s = answerItem(s, "Q15.04", "NA");
  assert.equal(advance(s).step, EMPLOYER);
  rec = buildRecord(requestSubmit(s), "SYN-K02-x");
  // Ni la afiliación ni otro beneficio cambian lo que se pregunta o se guarda.
  assert.deepEqual([rec.V14_01, rec.V14_02, rec.V14_03, rec.V14_04], ["OM", "not_received", "not_due_yet", "NA"]);
  for (const id of ["Q15.02", "Q15.03", "Q15.04"]) {
    const codes = visibleOptions(ITEM_BY_ID[id], s).map((o) => o.code);
    assert.deepEqual(codes, ["received", "not_received", "not_due_yet", "NA", "NS", "PNR"], id);
  }
  // Revisar un beneficio vuelve a ese mismo beneficio.
  let r = advance(answerEmployer(advance(s), fromRoute("particular")));
  assert.equal(r.step, "review");
  r = revisit(r, "Q15.03");
  assert.equal(r.step, "Q15.03");
});

test("la redacción en presente o pasado solo cambia textos, nunca códigos ni estados", () => {
  assert.deepEqual(TENSE_OPTIONS.map((o) => o.code), ["current", "past", "neutral"]);
  for (const tense of ["current", "past"]) {
    for (const [id, t] of Object.entries(TENSE_TEXTS[tense])) {
      const base = ITEM_BY_ID[id];
      const told = inTense(base, tense);
      assert.deepEqual([told.id, told.variable, told.codes, told.states, told.period], [base.id, base.variable, base.codes, base.states, base.period], id);
      for (const code of Object.keys(t.labels ?? {})) assert.ok(code in base.labels, `${id}.${code}`);
      if (t.prompt) assert.notEqual(told.prompt, base.prompt, id);
    }
  }
  assert.equal(inTense(ITEM_BY_ID.Q4b, "current").prompt, "¿Qué trabajo realiza principalmente? (Opcional)");
  assert.equal(inTense(ITEM_BY_ID.Q4b, "past").prompt, "¿Qué trabajo realizaba principalmente? (Opcional)");
  assert.equal(inTense(ITEM_BY_ID.Q4, "current").prompt, "¿A qué se dedica principalmente su lugar de trabajo?");
  assert.equal(inTense(ITEM_BY_ID.Q6, "past").prompt, "¿Entregaba facturas a quien le contrató por ese trabajo?");
  assert.equal(inTense(ITEM_BY_ID.Q10, "neutral"), ITEM_BY_ID.Q10, "sin respuesta, la redacción neutral");
  assert.equal(inTense(ITEM_BY_ID.Q10, "current").note, undefined, "en presente no hace falta la nota del final");
  assert.equal(EMPLOYER_PROMPTS.current, "¿Qué empresa, institución u organización le contrató para ese trabajo? (Opcional)");
  assert.equal(EMPLOYER_PROMPTS.past, EMPLOYER_PROMPTS.current, "035: «le contrató» vale en presente y en pasado");
  // La respuesta de la guía no forma parte del estado del recorrido ni de la fila enviada.
  const rec = buildRecord(requestSubmit(start()), "SYN-K02-x");
  assert.ok(!JSON.stringify(rec).match(/current|past|neutral|tense/i));
});
test("la ocupación es opcional y solo guarda el subgrupo principal", () => {
  let s = goTo(start(), "Q4b");
  assert.equal(blockOf("Q4b", true), "Ocupación");
  assert.equal(buildRecord(requestSubmit(s), "SYN-K02-x").V21, "OM");
  s = answerItem(s, "Q4b", "ciuo_22");
  assert.equal(buildRecord(requestSubmit(s), "SYN-K02-x").V21, "ciuo_22");
  const states = visibleOptions(ITEM_BY_ID.Q4b, s).map((o) => o.code).filter((c) => !c.startsWith("ciuo_"));
  assert.deepEqual(states, ["NS", "PNR"]);
});

test("la hoja de información de S1 v0.3 nombra la ocupación y los beneficios", () => {
  const what = CONSENT_SUMMARY.find((p) => p.withRc1);
  assert.ok(what?.withRc1.includes("ocupación") && what.withRc1.includes("utilidades"));
});

// ---- catálogo CIUO 08 (forma sintética; el oficial queda en custodia) ----

const GROUPS = ["22", "25", "52"];
function ciuo(titles, extra = {}) {
  return JSON.stringify({
    format: "THEMIS-CIUO v1", catalog: "SYN-CAT-CIUO08", attribution: "FUENTE SINTÉTICA",
    groups: GROUPS.map((code) => ({ code, name: `GRUPO SINTÉTICO ${code}` })), titles, ...extra,
  });
}

test("el catálogo CIUO se rechaza ante cualquier forma inesperada", () => {
  const ok = parseOccupations(ciuo([["Enfermero sintético", "22"]]), "SYN-CAT-CIUO08", GROUPS);
  assert.equal(ok?.titles.length, 1);
  for (const bad of [
    ciuo([["Título", "99"]]), ciuo([["Título"]]), ciuo([]), ciuo([["T", "22"]], { format: "otro" }),
    ciuo([["T", "22"]], { catalog: "SYN-CAT-X" }), "no es JSON",
  ]) assert.equal(parseOccupations(bad, "SYN-CAT-CIUO08", GROUPS), null);
  assert.equal(parseOccupations(ciuo([["T", "22"]]), "SYN-CAT-CIUO08", [...GROUPS, "96"]), null);
});

test("la búsqueda de ocupaciones ignora género, número y tildes, y los sinónimos solo amplían", () => {
  const catalog = parseOccupations(ciuo([
    ["Enfermero sintético", "22"], ["Médico sintético", "22"], ["Programador de software sintético", "25"],
    ["Vendedores sintéticos", "52"], ["Maestro sintético", "52"],
  ]), "SYN-CAT-CIUO08", GROUPS);
  const titles = (q) => searchOccupations(catalog, q).hits.map((h) => h.title);
  assert.deepEqual(titles("enfermera"), ["Enfermero sintético"]);
  assert.deepEqual(titles("vendedora"), ["Vendedores sintéticos"]);
  assert.deepEqual(titles("medicos"), ["Médico sintético"]);
  assert.deepEqual(titles("doctor"), ["Médico sintético"]);
  assert.deepEqual(titles("programador software"), ["Programador de software sintético"]);
  assert.deepEqual(titles("d"), [], "al menos dos letras");
  assert.equal(stem("enfermeras"), stem("enfermero"));
  activateOccupations(catalog);
  assert.equal(occupationGroupName("ciuo_25"), "GRUPO SINTÉTICO 25");
  activateOccupations(null);
  assert.equal(occupationGroupName("ciuo_25"), undefined);
});

// ---- mapa de píxeles (forma sintética; el oficial queda en custodia) ----

function pixmap(extra = {}) {
  return JSON.stringify({
    format: "THEMIS-PIXMAP v1", catalog: "SYN-CAT-DPA2026", attribution: "FUENTE SINTÉTICA",
    national: { width: 4, height: 2, legend: ["01", "02"], rows: ["AAB.", ".BB."] },
    inset: { width: 2, height: 1, legend: ["20"], rows: ["A."] },
    provinces: { "01": { width: 2, height: 1, legend: ["0101", "0102"], rows: ["AB"] } },
    ...extra,
  });
}

test("el mapa de píxeles se lee en tramos y se rechaza ante cualquier forma inesperada", () => {
  const map = parsePixelMap(pixmap(), "SYN-CAT-DPA2026");
  assert.deepEqual(runsOf(map.national), [
    { code: "01", x: 0, y: 0, length: 2 }, { code: "02", x: 2, y: 0, length: 1 }, { code: "02", x: 1, y: 1, length: 2 },
  ]);
  assert.deepEqual([...codesOf(map.provinces["01"])], ["0101", "0102"]);
  for (const bad of [
    pixmap({ format: "otro" }),
    pixmap({ national: { width: 4, height: 2, legend: ["01"], rows: ["AAB.", "...."] } }), // índice sin código
    pixmap({ national: { width: 4, height: 2, legend: ["01"], rows: ["AA", "...."] } }), // ancho
    pixmap({ provinces: { "01": { width: 1, height: 1, legend: ["0201"], rows: ["A"] } } }), // otra provincia
    pixmap({ inset: { width: 1, height: 1, legend: ["xx"], rows: ["A"] } }), // código no DPA
  ]) assert.equal(parsePixelMap(bad, "SYN-CAT-DPA2026"), null);
  assert.equal(parsePixelMap(pixmap(), "SYN-CAT-v1"), null);
});

test("el mapa y el catálogo CIUO solo se sirven desde la custodia y con el acta", () => {
  const env = { THEMIS_H11_ACT: "H11-030", THEMIS_H11_SNAPSHOT_DIR: "/custody" };
  for (const file of ["SYN-MAP-DPA2026.json", "SYN-CAT-CIUO08.json"]) {
    assert.match(dpaCatalogFile(env, file, "/repo") ?? "", /custody[\\/]SYN-/);
    assert.equal(dpaCatalogFile({ ...env, THEMIS_H11_ACT: undefined }, file, "/repo"), null);
    assert.equal(dpaCatalogFile({ ...env, THEMIS_H11_SNAPSHOT_DIR: "/repo/x" }, file, "/repo"), null);
  }
  assert.equal(dpaCatalogFile(env, "H11-UED-SEL-1.0.0.json", "/repo"), null);
});

// ---- recorridos aleatorios de S1 v0.3 (el oráculo del backend los valida fuera de esta prueba) ----

function mulberry32(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function rc1Records(count, seed) {
  const rnd = mulberry32(seed);
  const pick = (list) => list[Math.floor(rnd() * list.length)];
  const routes = ["particular", "not_found", "dont_know", "not_identified", "refused"];
  const records = [];
  for (let n = 0; n < count; n++) {
    let s = start();
    for (let steps = 0; steps < 120 && s.step !== "confirm"; steps++) {
      const r = rnd();
      if (s.step === "review") s = r < 0.3 ? revisit(s, pick(s.presented.filter((id) => enabledItems(s).includes(id)))) : requestSubmit(s);
      else if (s.step === EMPLOYER) s = advance(r < 0.8 ? answerEmployer(s, fromRoute(pick(routes))) : s);
      else {
        {
          const id = s.step;
          const item = ITEM_BY_ID[id];
          const options = visibleOptions(item, s).filter((o) => item.id !== "Q3" || o.code.startsWith("SYN-"));
          if (rnd() < 0.75 && options.length) {
            const code = pick(options).code;
            s = answerItem(s, id, item.multi ? toggleMulti(item, undefined, code, true) : code);
          } else if (rnd() < 0.2) s = answerItem(s, id, null);
        }
        s = r < 0.03 ? requestSubmit(s) : r < 0.12 && s.step !== RC1_ORDER[0] ? back(s) : advance(s);
      }
    }
    if (s.step !== "confirm") s = requestSubmit(s);
    const hex = n.toString(16).padStart(32, "0");
    records.push({ K01: `SYN-K01-${hex}`, ...buildRecord(s, `SYN-K02-${hex}`) });
  }
  return records;
}

test("recorridos aleatorios de S1 v0.3: V06a_P coherente y beneficios sin saltos", () => {
  for (const rec of rc1Records(300, 20261225)) {
    assert.equal(rec.M01a, S1_V03_INSTRUMENT_VERSION);
    assert.equal(rec.V06a_P, rec.V05 === "yes" ? "derived" : "declared");
    if (rec.V05 === "yes") assert.equal(rec.V06a, "yes");
    for (const v of ["V14_02", "V14_03", "V14_04"]) assert.notEqual(rec[v], "SE", v);
    assert.ok(V21_CODES.includes(rec.V21) || ["NS", "PNR", "OM", "AB"].includes(rec.V21), rec.V21);
  }
});

// 035 (ADR-0032 D32-14, Propuesto): S1 v0.4 = S1 v0.3 con «servicios prestados sin factura acordada».
test("S1 v0.4 reproduce la huella anclada del backend y solo cambia Q5", () => {
  const rows = [];
  for (const id of RC1_ORDER) {
    const i = ITEM_BY_ID[id];
    rows.push([i.id, i.variable, id === "Q5" ? [...V04_SERVICES_CODES] : [...i.codes], [...i.states].sort(), i.territorial, i.multi]);
    if (id === "Q11a") rows.push(PROVENANCE_ROW);
  }
  for (const [id, variable, codes, states] of S1_ITEM_ROWS) rows.push([id, variable, [...codes], [...states].sort(), false, false]);
  const payload = { catalog: DPA_CATALOG_VERSION, dictionary: S1_V04_DICTIONARY_VERSION, items: rows, version: S1_V04_INSTRUMENT_VERSION };
  assert.equal(createHash("sha256").update(JSON.stringify(payload), "utf8").digest("hex"), S1_V04_PINNED_FINGERPRINT);
  assert.deepEqual(V04_SERVICES_CODES.filter((c) => !ITEM_BY_ID.Q5.codes.includes(c)), [V04_UNINVOICED]);
});

test("la opción de servicios sin factura acordada solo se ofrece en S1 v0.4", () => {
  const at = (v04) => goTo(advance(answerF2(answerF1(answerConsent(withVariant(initialState, "S1", true, v04), "accept"), "yes"), "yes")), "Q5");
  const codes = (s) => visibleOptions(ITEM_BY_ID.Q5, s).map((o) => o.code);
  assert.ok(!codes(at(false)).includes(V04_UNINVOICED), "S1 v0.3 no cambia");
  const v04 = codes(at(true));
  assert.deepEqual(v04.slice(0, 6), [...V04_SERVICES_CODES]);
  assert.ok(v04.indexOf(V04_UNINVOICED) < v04.indexOf("verbal_agreement"), "lo de palabra va después de los servicios");
  // Sin S1 (S0) tampoco aparece.
  assert.ok(!visibleOptions(ITEM_BY_ID.Q5, initialState).some((o) => o.code === V04_UNINVOICED));
});

test("S1 v0.4: servicios sin factura acordada, con facturas, horario fijo y sin afiliación", () => {
  let s = goTo(advance(answerF2(answerF1(answerConsent(withVariant(initialState, "S1", true, true), "accept"), "yes"), "yes")), "Q5");
  s = advance(answerItem(s, "Q5", V04_UNINVOICED));
  assert.equal(s.step, "Q6", "Q6 se pregunta siempre: la facturación no se deduce de Q5");
  s = advance(answerItem(s, "Q6", "yes"));
  assert.equal(s.step, "Q7");
  s = goTo(answerItem(s, "Q7", "yes"), "Q10");
  s = advance(answerItem(s, "Q10", "no"));
  assert.equal(s.step, "Q11a");
  s = answerItem(s, "Q11a", "no");
  const rec = buildRecord(requestSubmit(s), "SYN-K02-x");
  assert.equal(rec.M01a, S1_V04_INSTRUMENT_VERSION);
  assert.deepEqual([rec.V04, rec.V10, rec.V11, rec.V05, rec.V06a, rec.V06a_P], [V04_UNINVOICED, "yes", "yes", "no", "no", "declared"]);
  // Ningún beneficio se deduce de la afiliación ni de la modalidad.
  for (const v of ["V14_01", "V14_02", "V14_03", "V14_04"]) assert.equal(rec[v], "AB", v);
});

test("035: textos de Q5, Q6, Q12, Q13, beneficios y organización", () => {
  const q5 = ITEM_BY_ID.Q5;
  assert.match(q5.note, /acuerdo de palabra/);
  assert.match(q5.help, /no decide qué tipo de relación laboral es/);
  assert.match(q5.labels.invoiced_services, /factura/);
  for (const t of ["current", "past"]) assert.match(inTense(ITEM_BY_ID.Q6, t).note, /en la práctica/);
  assert.match(ITEM_BY_ID.Q12.note, /semana, quincena, comisión o tarea/);
  assert.match(ITEM_BY_ID.Q12.prompt, /antes de descuentos/);
  // HARM-01: «Todas las veces» y «No aplica» conservan su definición.
  assert.match(ITEM_BY_ID.Q13.help, /Marque «Todas las veces» si el único pago que venció llegó tarde o se lo deben/);
  assert.match(ITEM_BY_ID.Q13.naLabel, /no venció ningún pago/);
  for (const id of ["Q15.02", "Q15.03", "Q15.04"]) {
    for (const label of ["No aplica a mi situación", "Todavía no me correspondía", "No sé"]) assert.ok(ITEM_BY_ID[id].help.includes(`«${label}»`), `${id} ${label}`);
    // 036: el criterio de vacaciones (HARM-02) no se traslada a décimos ni utilidades.
    assert.doesNotMatch(ITEM_BY_ID[id].help, /encargo puntual|precio único/, id);
  }
  for (const t of ["current", "past", "neutral"]) assert.match(EMPLOYER_PROMPTS[t], /le contrató/);
});
