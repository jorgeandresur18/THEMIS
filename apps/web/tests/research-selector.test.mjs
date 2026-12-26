// Pruebas del selector de organización empleadora (HER-10b, variante S1 sintética, R0/S0).
// Solo datos sintéticos. Ejecutar desde apps/web: node --test tests/research-selector.test.mjs
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import {
  DEMO_SELECTOR, EMPLOYER_VARIABLES, GROUP_OF_SECTION, MAX_RESULTS, OMISSION_TEXT, S1_ITEM_ROWS,
  V18_DECLARABLE, V18_DERIVABLE, describeAnswer, fromRoute, fromSelection, hitLabel, loadSnapshot,
  MORE_RESULTS_TEXT, SYNTHETIC_SEARCH_EXAMPLES, normalizeName, parseSnapshot, searchEntries, searchPage,
  sentSummary, syntheticSearchHint,
} from "../app/research-prototype/employer.ts";
import { enterAction } from "../app/research-prototype/search.ts";
import {
  EMPLOYER, FlowError, advance, answerConsent, answerEmployer, answerF1, answerF2, back, buildRecord,
  initialState, requestSubmit, revisit, withVariant,
} from "../app/research-prototype/flow.ts";
import {
  ACTIVITY_LABELS, CATALOG_VERSION, CONSENT_VERSION, ITEMS, S1_DICTIONARY_VERSION, S1_INSTRUMENT_VERSION,
  S1_PINNED_FINGERPRINT,
} from "../app/research-prototype/instrument.ts";
import { createResearchService } from "../app/research-prototype/research-service.ts";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, "..", "..", "..");
const SNAPSHOT_FILE = join(here, "..", "public", "research-selector", `${DEMO_SELECTOR.code}.json`);
const BYTES = readFileSync(SNAPSHOT_FILE);
const TEXT = BYTES.toString("utf8");
const SNAPSHOT = parseSnapshot(TEXT, DEMO_SELECTOR.code);

function served(body = BYTES, status = 200) {
  const calls = [];
  const fetcher = async (url, init) => {
    calls.push({ url, init });
    return new Response(body, { status });
  };
  return { fetcher, calls };
}

/** Recorrido S1 completo hasta Q16, con todos los ítems de S0 sin responder. */
function atEmployer() {
  let s = withVariant(initialState, "S1");
  s = answerF2(answerF1(answerConsent(s, "accept"), "yes"), "yes");
  while (s.step !== EMPLOYER) s = advance(s);
  return s;
}

// ---- identidad del instrumento y de la instantánea ----

test("S1 del cliente reproduce la huella SYN-FP-2 anclada del backend", () => {
  const rows = [
    ...ITEMS.map((i) => [i.id, i.variable, [...i.codes], [...i.states].sort(), i.territorial, i.multi]),
    ...S1_ITEM_ROWS.map(([id, variable, codes, states]) => [id, variable, [...codes], [...states].sort(), false, false]),
  ];
  const payload = { catalog: CATALOG_VERSION, dictionary: S1_DICTIONARY_VERSION, items: rows, version: S1_INSTRUMENT_VERSION };
  assert.equal(createHash("sha256").update(JSON.stringify(payload), "utf8").digest("hex"), S1_PINNED_FINGERPRINT);
});

test("la instantánea de demostración es la fijada y se interpreta entera", () => {
  assert.equal(createHash("sha256").update(BYTES).digest("hex"), DEMO_SELECTOR.fingerprint);
  assert.ok(SNAPSHOT && SNAPSHOT.entries.length === JSON.parse(TEXT).entries.length);
  for (const entry of SNAPSHOT.entries) {
    assert.ok(V18_DERIVABLE.includes(entry.v18));
    assert.ok(/^SYN[0-9]{10}$/.test(entry.id) && /SINT[ÉE]TIC/i.test(entry.name), "solo datos sintéticos");
  }
});

test("UED-NORM-3 coincide con los vectores compartidos con HERMES", () => {
  const vectors = JSON.parse(readFileSync(join(repoRoot, "apps", "api", "tests", "fixtures", "ued", "normalization-vectors.json"), "utf8"));
  assert.ok(vectors.length > 5);
  for (const [raw, expected] of vectors) assert.equal(normalizeName(raw), expected, raw);
});

test("la tabla de secciones cubre A a U una sola vez y solo con grupos del instrumento", () => {
  assert.deepEqual(Object.keys(GROUP_OF_SECTION).sort(), [..."ABCDEFGHIJKLMNOPQRSTU"]);
  for (const group of Object.values(GROUP_OF_SECTION)) assert.ok(Object.hasOwn(ACTIVITY_LABELS, group));
});

// ---- descarga (AC28-18, AC28-25, AC28-40) ----

test("la descarga es estática, sin credenciales ni referer, y comprueba la huella", async () => {
  const { fetcher, calls } = served();
  const loaded = await loadSnapshot(DEMO_SELECTOR, fetcher);
  assert.equal(loaded?.entries.length, SNAPSHOT.entries.length);
  assert.equal(calls.length, 1);
  const [{ url, init }] = calls;
  assert.equal(url, `/research-selector/${DEMO_SELECTOR.code}.json`);
  assert.equal(init.method, "GET");
  assert.equal(init.body, undefined);
  assert.equal(init.credentials, "omit");
  assert.equal(init.referrerPolicy, "no-referrer");
  assert.equal(init.mode, "same-origin");
  assert.equal(init.headers, undefined, "ni K02 ni ningún identificador");
});

test("cualquier fallo de la instantánea deja el selector sin listado (fallo cerrado)", async () => {
  const altered = Buffer.from(BYTES);
  altered[altered.length - 3] ^= 1;
  const wrongFormat = TEXT.replace('"UED-SEL v1"', '"UED-SEL v2"');
  const cases = {
    "huella distinta": served(altered),
    "HTTP 404": served(BYTES, 404),
    "formato desconocido": served(Buffer.from(wrongFormat)),
  };
  for (const [name, { fetcher }] of Object.entries(cases)) {
    assert.equal(await loadSnapshot(DEMO_SELECTOR, fetcher), null, name);
  }
  const unfetched = served();
  assert.equal(await loadSnapshot({ code: "SYN-UED-SEL-../x", fingerprint: DEMO_SELECTOR.fingerprint }, unfetched.fetcher), null);
  assert.equal(await loadSnapshot({ ...DEMO_SELECTOR, fingerprint: "x" }, unfetched.fetcher), null);
  assert.equal(unfetched.calls.length, 0);
  assert.equal(await loadSnapshot(DEMO_SELECTOR, async () => { throw new TypeError("offline"); }), null);
  // Con la huella de un formato desconocido, el formato aún se rechaza al interpretarlo.
  assert.equal(parseSnapshot(wrongFormat, DEMO_SELECTOR.code), null);
  assert.equal(parseSnapshot(TEXT, "SYN-UED-SEL-9.9.9"), null);
  assert.equal(parseSnapshot("{", DEMO_SELECTOR.code), null);
  const document = JSON.parse(TEXT);
  document.entries[0].v18 = "SYN-V18-PNAT";
  assert.equal(parseSnapshot(JSON.stringify(document), DEMO_SELECTOR.code), null);
});

// ---- búsqueda local ----

test("búsqueda: de 3 a 100 caracteres, hasta 20 resultados, por nombre, anterior o identificador", () => {
  assert.deepEqual(searchEntries(SNAPSHOT, "si"), []);
  assert.deepEqual(searchEntries(SNAPSHOT, "s".repeat(101)), []);
  const many = searchEntries(SNAPSHOT, "SINTÉTICA");
  assert.equal(many.length, MAX_RESULTS);
  const [first] = SNAPSHOT.entries;
  assert.ok(searchEntries(SNAPSHOT, first.name.toLowerCase()).some((hit) => hit.entry.id === first.id));
  assert.deepEqual(searchEntries(SNAPSHOT, first.id).map((hit) => hit.entry.id), [first.id]);
  assert.deepEqual(searchEntries(SNAPSHOT, first.id.slice(0, 8)), [], "el identificador solo coincide entero");
  const renamed = JSON.parse(TEXT).entries.find((e) => e.former.length);
  const hits = searchEntries(SNAPSHOT, renamed.former[0].name);
  const hit = hits.find((h) => h.entry.id === renamed.id);
  assert.ok(hit && hitLabel(hit).includes(`nombre anterior: ${renamed.former[0].name}`));
  const inactive = SNAPSHOT.entries.find((e) => !e.active);
  assert.ok(hitLabel({ entry: inactive }).includes("ya no está activa"));
});

test("024-F.19: el identificador sintético admite separadores, pero sigue coincidiendo entero", () => {
  const [first] = SNAPSHOT.entries;
  const digits = first.id.slice(3);
  for (const query of [`SYN-${digits}`, `syn ${digits}`, `SYN.${digits}`, ` SYN - ${digits.slice(0, 4)} ${digits.slice(4)} `]) {
    assert.deepEqual(searchEntries(SNAPSHOT, query).map((hit) => hit.entry.id), [first.id], query);
  }
  assert.deepEqual(searchEntries(SNAPSHOT, `SYN-${digits.slice(0, 5)}`), [], "un identificador parcial no coincide");
});

test("024-F.19: aviso del límite de 20 resultados solo cuando quedan más", () => {
  const many = searchPage(SNAPSHOT, "sintética");
  assert.equal(many.hits.length, MAX_RESULTS);
  assert.equal(many.more, true);
  assert.ok(MORE_RESULTS_TEXT.includes(`${MAX_RESULTS} primeros`));
  const few = searchPage(SNAPSHOT, "páramo costa");
  assert.equal(few.more, false);
  assert.ok(few.hits.length >= 1);
  // Exactamente 20 coincidencias: no hay más, así que no hay aviso.
  const twenty = { ...SNAPSHOT, entries: SNAPSHOT.entries.filter((e) => /SINT/.test(e.name)).slice(0, MAX_RESULTS) };
  assert.deepEqual(searchPage(twenty, "sintética"), { hits: searchEntries(twenty, "sintética"), more: false });
  assert.equal(searchPage(twenty, "sintética").hits.length, MAX_RESULTS);
  assert.deepEqual(searchPage(SNAPSHOT, "si"), { hits: [], more: false });
});

test("024-F.19: los ejemplos de búsqueda son sintéticos, existen y solo se muestran con un listado SYN", () => {
  for (const example of SYNTHETIC_SEARCH_EXAMPLES) {
    assert.ok(searchEntries(SNAPSHOT, example).length >= 1, example);
  }
  const hint = syntheticSearchHint(DEMO_SELECTOR);
  assert.ok(hint?.startsWith("Listado sintético de prueba"));
  for (const example of SYNTHETIC_SEARCH_EXAMPLES) assert.ok(hint.includes(`«${example}»`));
  assert.equal(syntheticSearchHint({ code: "UED-SEL-1.0.0", fingerprint: DEMO_SELECTOR.fingerprint }), null);
});

// ---- rutas y fila enviada (AC28-14, AC28-15, AC28-21, AC28-24) ----

test("todas las rutas siguen disponibles y producen solo los cuatro códigos", () => {
  const withActivity = SNAPSHOT.entries.find((e) => e.v20 !== null);
  const withoutActivity = SNAPSHOT.entries.find((e) => e.v20 === null);
  const section = withActivity.v20.slice(-1);
  const cases = [
    [fromSelection(withActivity), { V18: withActivity.v18, P18: "derived", V20: GROUP_OF_SECTION[section], PAR: "derived" }],
    [fromSelection(withoutActivity), { V18: withoutActivity.v18, P18: "derived", V20: "NS", PAR: "unknown" }],
    [fromRoute("particular"), { V18: "SYN-V18-PNAT", P18: "declared", V20: "NS", PAR: "unknown" }],
    // R10B-09: sin tipo marcado, omisión (OM); NS solo si eligió «No sé».
    [fromRoute("not_found"), { V18: "OM", P18: "unknown", V20: "NS", PAR: "unknown" }],
    [fromRoute("not_found", "NS"), { V18: "NS", P18: "unknown", V20: "NS", PAR: "unknown" }],
    [fromRoute("not_found", "SYN-V18-INT"), { V18: "SYN-V18-INT", P18: "declared", V20: "NS", PAR: "unknown" }],
    [fromRoute("not_identified", "PNR"), { V18: "PNR", P18: "unknown", V20: "NS", PAR: "unknown" }],
    [fromRoute("not_identified"), { V18: "OM", P18: "unknown", V20: "NS", PAR: "unknown" }],
    [fromRoute("not_identified", "SYN-V18-PNAT"), { V18: "OM", P18: "unknown", V20: "NS", PAR: "unknown" }],
    [fromRoute("dont_know"), { V18: "NS", P18: "unknown", V20: "NS", PAR: "unknown" }],
    [fromRoute("refused"), { V18: "PNR", P18: "unknown", V20: "PNR", PAR: "unknown" }],
  ];
  for (const [answer, expected] of cases) {
    const record = buildRecord(requestSubmit(answerEmployer(atEmployer(), answer)), "SYN-K02-test");
    assert.equal(record.M01a, S1_INSTRUMENT_VERSION);
    const sent = Object.fromEntries(EMPLOYER_VARIABLES.map((v) => [v, record[v]]));
    assert.deepEqual(sent, expected, answer.route);
    const text = JSON.stringify(record);
    for (const leaked of [withActivity.id, withActivity.name, withActivity.name_norm, answer.route, "SYN-PROV-"]) {
      assert.ok(!leaked || !text.includes(leaked), `no se envía: ${leaked}`);
    }
    assert.deepEqual(Object.keys(record).slice(-4), [...EMPLOYER_VARIABLES]);
    assert.ok(describeAnswer(answer).includes(`Se enviará: ${sentSummary(answer)}.`));
    assert.ok(!describeAnswer(answer).includes("SINT"), "la descripción nunca lleva el nombre");
  }
  assert.ok(!V18_DECLARABLE.includes("SYN-V18-PNAT"), "persona particular tiene su propia ruta");
});

test("Q16 presentado en blanco es OM; no alcanzado es AB; S0 no lleva columnas de S1", () => {
  const blank = buildRecord(requestSubmit(atEmployer()), "SYN-K02-test");
  assert.deepEqual(EMPLOYER_VARIABLES.map((v) => blank[v]), ["OM", "unknown", "OM", "unknown"]);
  let early = withVariant(initialState, "S1");
  early = answerF2(answerF1(answerConsent(early, "accept"), "yes"), "yes");
  const unreached = buildRecord(requestSubmit(early), "SYN-K02-test");
  assert.deepEqual(EMPLOYER_VARIABLES.map((v) => unreached[v]), ["AB", "unknown", "AB", "unknown"]);
  let s0 = answerF2(answerF1(answerConsent(initialState, "accept"), "yes"), "yes");
  const record = buildRecord(requestSubmit(s0), "SYN-K02-test");
  for (const v of EMPLOYER_VARIABLES) assert.ok(!Object.hasOwn(record, v));
  s0 = advance(s0);
  while (s0.step !== "review") s0 = advance(s0);
  assert.throws(() => revisit(s0, EMPLOYER), FlowError);
});

test("navegación de Q16: tras el último ítem, antes de la revisión, y revisable", () => {
  const s = atEmployer();
  const review = advance(answerEmployer(s, fromRoute("dont_know")));
  assert.equal(review.step, "review");
  assert.equal(back(review).step, EMPLOYER);
  assert.equal(revisit(review, EMPLOYER).employer.route, "dont_know");
  assert.notEqual(back(s).step, EMPLOYER);
  assert.throws(() => withVariant(s, "S0"), FlowError);
});

test("apertura S1: sin instantánea fijada no se abre", async () => {
  const opening = (selector) => createResearchService(async () => new Response(JSON.stringify({
    status: "open", instrument_version: S1_INSTRUMENT_VERSION, consent_version: CONSENT_VERSION, selector,
  }), { status: 200, headers: { "Content-Type": "application/json" } })).open();
  assert.deepEqual(await opening(DEMO_SELECTOR), { status: "open", selector: DEMO_SELECTOR, instrument: S1_INSTRUMENT_VERSION });
  assert.deepEqual(await opening(null), { status: "unavailable" });
});

// ---- oráculo del backend ----

function findPython() {
  const candidates = process.env.THEMIS_PYTHON ? [process.env.THEMIS_PYTHON] : ["python3", "python"];
  for (const cmd of candidates) {
    const probe = spawnSync(cmd, ["-c", "import sys; print(sys.version_info >= (3, 12))"], { encoding: "utf8" });
    if (probe.status === 0 && probe.stdout.trim() === "True") return cmd;
  }
  return null;
}
const python = findPython();

test("oráculo: el validador del backend admite cada ruta y cada entrada de la instantánea", { skip: python ? false : "Python 3.12+ no disponible; ejecutar en CASA" }, () => {
  const answers = [
    ...SNAPSHOT.entries.map(fromSelection),
    ...["particular", "not_found", "dont_know", "not_identified", "refused"].map((route) => fromRoute(route)),
    ...[...V18_DECLARABLE, "NS", "PNR"].flatMap((code) => [fromRoute("not_found", code), fromRoute("not_identified", code)]),
    null,
  ];
  const records = answers.map((answer, n) => {
    const hex = n.toString(16).padStart(32, "0");
    return { K01: `SYN-K01-${hex}`, ...buildRecord(requestSubmit(answerEmployer(atEmployer(), answer)), `SYN-K02-${hex}`) };
  });
  const script = join(repoRoot, "scripts", "research", "check_form_prototype.py");
  const run = spawnSync(python, ["-B", script], { input: JSON.stringify(records), encoding: "utf8" });
  assert.equal(run.status, 0, run.stderr);
  assert.deepEqual(JSON.parse(run.stdout), { checked: records.length, rejected: 0 });
});

// ---- correcciones de 024-F.17 ----

test("R10B-03: Intro en el buscador nunca envía la pregunta; en las listas de S0 no cambia", () => {
  assert.equal(enterAction(true, 0, 3, true), "choose");
  for (const [open, active, count] of [[false, -1, 0], [true, -1, 3], [true, 0, 0], [false, 0, 3], [true, 5, 3]]) {
    assert.equal(enterAction(open, active, count, true), "block", `${open} ${active} ${count}`);
    assert.equal(enterAction(open, active, count, false), "pass");
  }
  const combobox = readFileSync(join(here, "..", "app", "research-prototype", "combobox.tsx"), "utf8");
  assert.ok(/enterAction\(open, active, results\.length, search !== undefined\)/.test(combobox));
});

test("R10B-04 y R10B-09: la confirmación no muestra el nombre y solo se registra lo confirmado", () => {
  const selector = readFileSync(join(here, "..", "app", "research-prototype", "employer-selector.tsx"), "utf8");
  assert.ok(!/hitLabel\(candidate/.test(selector), "la confirmación no rotula la entrada");
  // La única salida hacia el formulario es `settle`, con una ruta, una entrada confirmada o nada.
  assert.equal(selector.match(/onAnswer\(/g)?.length, 1);
  assert.ok(/function settle\(next: EmployerAnswer \| null\) \{\s+setCandidate\(null\);\s+onAnswer\(next\);/.test(selector));
  assert.equal(selector.match(/settle\(fromSelection\(/g)?.length, 1, "solo el botón de confirmar");
});

test("R10B-09: omisión expresa y respuestas declaradas se distinguen al enviar y al describir", () => {
  const texts = new Map([
    ["omisión", OMISSION_TEXT],
    ["no sé", describeAnswer(fromRoute("dont_know"))],
    ["no encontrada, sin tipo", describeAnswer(fromRoute("not_found"))],
    ["no encontrada, no sé", describeAnswer(fromRoute("not_found", "NS"))],
    ["no responder", describeAnswer(fromRoute("refused"))],
  ]);
  assert.equal(new Set(texts.values()).size, texts.size);
  assert.ok(texts.get("no encontrada, sin tipo").includes("sin indicar"));
  assert.ok(texts.get("no encontrada, no sé").includes("«No sé»"));
  // 033: los códigos internos no se muestran a la persona.
  for (const text of texts.values()) assert.doesNotMatch(text, /\b(OM|AB|NS|PNR|NA|SE)\b/);
  const blank = buildRecord(requestSubmit(atEmployer()), "SYN-K02-test");
  const cleared = buildRecord(requestSubmit(answerEmployer(answerEmployer(atEmployer(), fromRoute("refused")), null)), "SYN-K02-test");
  assert.deepEqual([blank.V18, cleared.V18], ["OM", "OM"]);
});