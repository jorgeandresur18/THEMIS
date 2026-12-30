// Pruebas del prototipo aislado del formulario científico S0 (PROMPT 024-D.8). Solo datos
// sintéticos. Ejecutar desde apps/web: node --test tests/research-prototype.test.mjs
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { searchCantons } from "../app/research-prototype/catalog.ts";
import {
  FlowError, advance, answerConsent, answerF1, answerF2, answerItem, back, buildRecord, enabledItems,
  exit, initialState, requestSubmit, revisit, toggleMulti, visibleOptions,
} from "../app/research-prototype/flow.ts";
import {
  CATALOG_VERSION, CONSENT_VERSION, DICTIONARY_VERSION, INSTRUMENT_VERSION, ITEMS, ITEM_BY_ID,
  PINNED_FINGERPRINT,
} from "../app/research-prototype/instrument.ts";
import { createMockService, newSubmissionKey } from "../app/research-prototype/mock-service.ts";
import {
  BLOCKS, COMBOBOX_ITEMS, markPending, splitOptions, stageOf,
} from "../app/research-prototype/presentation.ts";
import { ACTIVITY_SEARCH_TERMS, filterOptions, normalize } from "../app/research-prototype/search.ts";
import { CONSENT_SECTIONS, CONSENT_SUMMARY, ITEM_ORDER } from "../app/research-prototype/instrument.ts";
import { LOPDP_TEXT_FINGERPRINT, PILOT_TEXT_FINGERPRINT, TEXT_FINGERPRINT, TEXT_VERSION, textPayload } from "../app/research-prototype/text-version.ts";
import { LOPDP_NOTICE, LOPDP_NOTICE_VERSION, lopdpPayload } from "../app/research-prototype/lopdp-notice.ts";
import { MESSAGES as P10_MESSAGES } from "../app/research-prototype/instrument.ts";
import { PILOT_ESSENTIALS, PILOT_MESSAGES, PILOT_NOTICE, PILOT_SECTIONS, PILOT_TEXT_VERSION, PILOT_TITLE, pilotPayload } from "../app/research-prototype/pilot-sheet.ts";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, "..", "..", "..");
const VARIABLES = ITEMS.map((i) => i.variable);

// ---- utilidades ----

function eligible() {
  let s = answerConsent(initialState, "accept");
  s = answerF1(s, "yes");
  s = answerF2(s, "yes");
  return s;
}

/** Recorre en orden respondiendo según `plan` (id → valor; null = en blanco). */
function walk(plan, { stopAfter } = {}) {
  let s = advance(eligible());
  while (s.step !== "review") {
    const id = s.step;
    if (Object.hasOwn(plan, id)) s = answerItem(s, id, plan[id]);
    if (id === stopAfter) return s;
    s = advance(s);
  }
  return s;
}

const submitNow = (s, k02 = "SYN-K02-test") => buildRecord(requestSubmit(s), k02);

// ---- identidad del instrumento ----

test("el instrumento del cliente reproduce la huella SYN-FP-2 anclada del backend", () => {
  const payload = {
    catalog: CATALOG_VERSION,
    dictionary: DICTIONARY_VERSION,
    items: ITEMS.map((i) => [i.id, i.variable, [...i.codes], [...i.states].sort(), i.territorial, i.multi]),
    version: INSTRUMENT_VERSION,
  };
  const digest = createHash("sha256").update(JSON.stringify(payload), "utf8").digest("hex");
  assert.equal(digest, PINNED_FINGERPRINT);
});

test("el cliente usa la versión del backend y no reutiliza códigos retirados (HARM-02)", () => {
  const backend = readFileSync(join(repoRoot, "apps/api/src/themis/research/domain/instrument.py"), "utf8");
  for (const version of [INSTRUMENT_VERSION, DICTIONARY_VERSION, CONSENT_VERSION, CATALOG_VERSION, PINNED_FINGERPRINT]) {
    assert.ok(backend.includes(`"${version}"`), version);
  }
  const codes = ITEMS.flatMap((i) => i.codes);
  assert.ok(!codes.includes("receives") && !codes.includes("not_receives"));
  for (const item of ITEMS) for (const code of item.codes) assert.ok(item.labels[code], `${item.id}:${code}`);
});

// ---- entrada y filtros ----

test("C1 sin elección no avanza; rechazo explícito termina sin respuesta", () => {
  assert.throws(() => answerConsent(initialState, null), FlowError);
  const declined = answerConsent(initialState, "decline");
  assert.equal(declined.ending, "declined");
  assert.throws(() => answerF1(declined, "yes"), FlowError);
  assert.throws(() => answerF1(initialState, "yes"), FlowError);
});

test("F1 y F2: solo Sí abre el paso siguiente; No, NS y PNR terminan", () => {
  const consented = answerConsent(initialState, "accept");
  assert.throws(() => answerF1(consented, null), FlowError);
  for (const v of ["no", "PNR"]) assert.equal(answerF1(consented, v).ending, "filtered");
  const f1 = answerF1(consented, "yes");
  assert.throws(() => answerF2(f1, null), FlowError);
  for (const v of ["no", "NS", "PNR"]) assert.equal(answerF2(f1, v).ending, "filtered");
  assert.equal(answerF2(f1, "yes").step, "guide");
});

test("salir antes de confirmar no permite construir una fila", () => {
  const exited = exit(advance(eligible()));
  assert.equal(exited.ending, "exited");
  assert.throws(() => buildRecord(exited, "SYN-K02-x"), FlowError);
  assert.throws(() => requestSubmit(exited), FlowError);
});

test("sin confirmación explícita no hay fila (PP-11)", () => {
  assert.throws(() => buildRecord(walk({}), "SYN-K02-x"), FlowError);
});

// ---- saltos y clasificación ----

test("envío anticipado desde la guía: AB en lo aplicable y SE en lo excluido", () => {
  const rec = buildRecord(requestSubmit(eligible()), "SYN-K02-a");
  assert.deepEqual(Object.keys(rec), ["K02", "M01a", "M01b", ...VARIABLES]);
  assert.equal(rec.V17, "AB");
  assert.equal(rec.V02, "AB");
  assert.equal(rec.V16, "SE");
  assert.equal(rec.V06b, "SE");
  assert.equal(rec.V06c, "SE");
  assert.equal(rec.V14_01, "AB");
});

test("Q1 = PNR salta a Q4 y deja Q2 y Q3 como SE", () => {
  let s = answerItem(advance(eligible()), "Q1", "PNR");
  s = advance(s);
  assert.equal(s.step, "Q4");
  const rec = submitNow(s);
  assert.equal(rec.V02, "SE");
  assert.equal(rec.V16, "SE");
});

test("lugar fijo y provincia regular abren Q3; remoto o zona especial lo excluyen", () => {
  const fixed = walk({ Q1: "fixed_site", Q2: "SYN-P01" }, { stopAfter: "Q2" });
  assert.equal(advance(fixed).step, "Q3");
  const remote = walk({ Q1: "remote", Q2: "SYN-P01" }, { stopAfter: "Q2" });
  assert.equal(advance(remote).step, "Q4");
  const special = walk({ Q1: "fixed_site", Q2: "special_or_undetermined" }, { stopAfter: "Q2" });
  assert.equal(advance(special).step, "Q4");
  assert.equal(submitNow(special).V16, "SE");
});

test("ítem presentado y dejado en blanco produce OM; no alcanzado, AB", () => {
  const s = walk({ Q1: null }, { stopAfter: "Q1" });
  const early = submitNow(s); // envío anticipado desde Q1
  assert.equal(early.V17, "OM");
  assert.equal(early.V02, "AB");
  const rec = submitNow(advance(s)); // Q2 se presentó al avanzar
  assert.equal(rec.V02, "OM");
  assert.equal(rec.V03, "AB");
});

test("Q11a = Sí abre Q11b y Q11c; cambiarla borra sus respuestas", () => {
  let s = walk({ Q11a: "yes", Q11b: "after_start", Q11c: "yes" });
  let rec = submitNow(s);
  assert.equal(rec.V06b, "after_start");
  assert.equal(rec.V06c, "yes");
  s = revisit(s, "Q11a");
  s = answerItem(s, "Q11a", "NS");
  assert.equal(s.answers.Q11b, undefined);
  assert.ok(!enabledItems(s).includes("Q11b"));
  rec = submitNow(s);
  assert.equal(rec.V06b, "SE");
  assert.equal(rec.V06c, "SE");
  // Si vuelve a ser Sí, quedan sin selección y, sin presentarse otra vez, son AB.
  s = answerItem(s, "Q11a", "yes");
  rec = submitNow(s);
  assert.equal(rec.V06b, "AB");
  assert.equal(rec.V06c, "AB");
});

test("cambiar Q1 invalida multi_province y Q3; cambiar Q2 borra Q3", () => {
  let s = walk({ Q1: "itinerant", Q2: "multi_province" }, { stopAfter: "Q2" });
  assert.ok(visibleOptions(ITEM_BY_ID.Q2, s).some((o) => o.code === "multi_province"));
  s = back(s);
  assert.equal(s.step, "Q1");
  s = answerItem(s, "Q1", "fixed_site");
  assert.equal(s.answers.Q2, undefined);
  assert.ok(!visibleOptions(ITEM_BY_ID.Q2, s).some((o) => o.code === "multi_province"));
  assert.equal(submitNow(s).V02, "OM"); // presentada antes y ahora en blanco

  let t = walk({ Q1: "fixed_site", Q2: "SYN-P01", Q3: "SYN-P01-C02" }, { stopAfter: "Q3" });
  t = back(t);
  t = answerItem(t, "Q2", "SYN-P02");
  assert.equal(t.answers.Q3, undefined);
  assert.ok(!t.presented.includes("Q3"));
  assert.deepEqual(visibleOptions(ITEM_BY_ID.Q3, t).map((o) => o.code).slice(0, 1), ["SYN-P02-C01"]);

  let u = walk({ Q1: "fixed_site", Q2: "SYN-P01", Q3: "SYN-P01-C01" }, { stopAfter: "Q3" });
  u = back(back(u));
  u = answerItem(u, "Q1", "remote");
  assert.equal(u.answers.Q3, undefined);
  assert.equal(submitNow(u).V16, "SE");
});

test("Q14: las opciones excluyentes sustituyen a las demás", () => {
  const q14 = ITEM_BY_ID.Q14;
  let v = toggleMulti(q14, undefined, "other_explained", true);
  v = toggleMulti(q14, v, "ss_contribution", true);
  assert.deepEqual(v, ["ss_contribution", "other_explained"]);
  assert.deepEqual(toggleMulti(q14, v, "none", true), ["none"]);
  assert.equal(toggleMulti(q14, v, "NS", true), "NS");
  assert.deepEqual(toggleMulti(q14, ["none"], "ss_contribution", true), ["ss_contribution"]);
  assert.deepEqual(toggleMulti(q14, "PNR", "other_unexplained", true), ["other_unexplained"]);
  assert.equal(toggleMulti(q14, ["ss_contribution"], "ss_contribution", false), null);
  const rec = submitNow(walk({ Q14: v }));
  assert.deepEqual(rec.V13, ["ss_contribution", "other_explained"]);
});

test("Q13 y Q15.01 ofrecen NA; Q1 no ofrece NS", () => {
  const codes = (id) => visibleOptions(ITEM_BY_ID[id], initialState).map((o) => o.code);
  assert.ok(codes("Q13").includes("NA"));
  assert.ok(codes("Q15.01").includes("NA"));
  assert.ok(!codes("Q1").includes("NS") && codes("Q1").includes("PNR"));
  assert.ok(!codes("Q10").includes("NA"));
});

test("la búsqueda de cantón solo conduce a cantones de la provincia elegida", () => {
  assert.deepEqual(searchCantons("SYN-P01", "localidad sintetica a1"), ["SYN-P01-C01"]);
  assert.deepEqual(searchCantons("SYN-P02", "A1"), []);
  assert.deepEqual(searchCantons("SYN-ZND-01", "zona"), []);
});

// ---- búsqueda y presentación (024-D.9) ----

const codesOf = (options) => options.map((o) => o.code);

test("normalización tolerante a mayúsculas, acentos y signos", () => {
  assert.equal(normalize("  Construcción,  MINERÍA  "), "construccion mineria");
  assert.equal(normalize("Cantón Sintética A1"), "canton sintetica a1");
});

test("combobox de actividad: busca por etiqueta y por términos equivalentes", () => {
  const list = splitOptions("Q4", advance(eligible())).list;
  assert.deepEqual(codesOf(list), ITEM_BY_ID.Q4.codes);
  assert.equal(filterOptions(list, "CONSTRUCCION")[0].code, "act_g03");
  assert.equal(filterOptions(list, "ensenanza")[0].code, "act_g09");
  assert.equal(filterOptions(list, "hospital")[0].code, "act_g10");
  assert.equal(filterOptions(list, "taller mecanico")[0].code, "act_g04");
  assert.deepEqual(codesOf(filterOptions(list, "salud")), ["act_g10"]);
  assert.deepEqual(filterOptions(list, "zzzz"), []);
  assert.equal(filterOptions(list, "").length, 12);
});

test("los términos equivalentes solo apuntan a grupos existentes y no se repiten entre grupos", () => {
  const codes = new Set(ITEM_BY_ID.Q4.codes);
  const seen = new Map();
  for (const [code, terms] of Object.entries(ACTIVITY_SEARCH_TERMS)) {
    assert.ok(codes.has(code), code);
    for (const term of terms) {
      const key = normalize(term);
      assert.ok(!seen.has(key), `${term} en ${code} y ${seen.get(key)}`);
      seen.set(key, code);
    }
  }
  // Sin opción «Otra actividad»: el instrumento vigente no la define (act_g12 incluye «otros servicios»).
  assert.ok(!ITEM_BY_ID.Q4.codes.some((c) => !c.startsWith("act_g")));
});

test("el reparto entre combobox y tarjetas no añade, quita ni reordena opciones", () => {
  const states = [
    walk({ Q1: "itinerant" }, { stopAfter: "Q1" }),
    walk({ Q1: "remote" }, { stopAfter: "Q1" }),
    walk({ Q1: "fixed_site", Q2: "SYN-P01" }, { stopAfter: "Q2" }),
    walk({ Q1: "fixed_site", Q2: "SYN-P02" }, { stopAfter: "Q2" }),
  ];
  for (const s of states) {
    for (const id of ITEM_ORDER) {
      const all = codesOf(visibleOptions(ITEM_BY_ID[id], s));
      const { list, cards } = splitOptions(id, s);
      assert.deepEqual([...codesOf(list), ...codesOf(cards)].sort(), [...all].sort(), id);
      assert.deepEqual(codesOf(list), all.filter((c) => codesOf(list).includes(c)), id);
      if (!COMBOBOX_ITEMS.includes(id)) assert.equal(list.length, 0, id);
    }
  }
  const q2 = splitOptions("Q2", states[0]);
  assert.deepEqual(codesOf(q2.list), ["SYN-P01", "SYN-P02", "SYN-P05"]);
  assert.deepEqual(codesOf(q2.cards), ["multi_province", "special_or_undetermined", "NS", "PNR"]);
  assert.deepEqual(codesOf(splitOptions("Q4", states[0]).cards), ["NS", "PNR"]);
});

test("combobox de cantón: alias de cabecera dentro de la provincia elegida", () => {
  const s = walk({ Q1: "fixed_site", Q2: "SYN-P01" }, { stopAfter: "Q2" });
  const list = splitOptions("Q3", s).list;
  assert.deepEqual(codesOf(list), ["SYN-P01-C01", "SYN-P01-C02", "SYN-P01-C03"]);
  assert.deepEqual(codesOf(filterOptions(list, "localidad sintetica a2")), ["SYN-P01-C02"]);
  assert.deepEqual(codesOf(filterOptions(list, "b1")), []);
});

test("presentación: etapas, bloques y hoja de información completos", () => {
  assert.deepEqual(BLOCKS.flatMap((b) => b.items), [...ITEM_ORDER]);
  assert.deepEqual(["consent", "f1", "guide", "Q5", "review", "confirm"].map(stageOf), [0, 1, 2, 3, 4, 4]);
  assert.deepEqual(markPending("Hola [D-26] fin").map((p) => p.pending), [false, true, false]);
  // 053 (P-v1.0): la hoja de R1 ya no tiene marcadores pendientes; conserva la advertencia de
  // anonimato, el canal del estudio y la página de retiro.
  const sheet = [...CONSENT_SUMMARY, ...CONSENT_SECTIONS.flatMap((s) => s.parts)]
    .flatMap((p) => [p.text, p.withReference ?? ""]).join(" ");
  assert.doesNotMatch(sheet, /\[[^\]]*\]/);
  for (const phrase of ["No podemos garantizar el anonimato", "themis@jorgeandres.dev", "themis.jorgeandres.dev/research/retiro"]) {
    assert.ok(sheet.includes(phrase), phrase);
  }
  assert.doesNotMatch(Object.values(P10_MESSAGES).join(" "), /\[[^\]]*\]/);
  // Solo el contenido del ítem de organización depende de S1.
  assert.ok([...CONSENT_SUMMARY, ...CONSENT_SECTIONS.flatMap((s) => s.parts)].filter((p) => p.s1)
    .every((p) => /organizaci/.test(p.text)));
  // Las ayudas que definen límites (HARM-01, HARM-02, Q4) siguen visibles, no plegadas.
  assert.ok(["Q4", "Q13", "Q15.01"].every((id) => ITEM_BY_ID[id].note));
});

// ---- servicio simulado ----

test("servicio simulado: reintento con la misma K02 no duplica; rechazo no guarda", () => {
  const service = createMockService();
  const k02 = newSubmissionKey();
  assert.match(k02, /^SYN-K02-[0-9a-f]{32}$/);
  const record = submitNow(walk({ Q1: "remote" }), k02);
  assert.equal(service.submit(record, "rejected").status, "rejected");
  assert.equal(service.count(), 0);
  assert.equal(service.submit(record, "uncertain").status, "uncertain");
  const retry = service.submit(record, "uncertain");
  assert.equal(retry.status, "admitted");
  assert.equal(retry.duplicate, true);
  assert.equal(service.count(), 1);
  assert.match(retry.record.K01, /^SYN-K01-/);
});

// ---- sin rastreadores ni persistencia (RNF-22, PA-24 en lo que el prototipo controla) ----

test("el prototipo no usa red, almacenamiento del navegador ni recursos externos", () => {
  const dir = join(here, "..", "app", "research-prototype");
  // HER-06: research-service.ts tiene red (fetch same-origin relativo al proxy). HER-10b:
  // employer.ts solo descarga la instantánea estática (una única llamada, a SNAPSHOT_PATH).
  // HER-11 (ADR-0029): la misma llamada puede ir a H11_SNAPSHOT_PATH, solo en bucle local.
  // 030: custody.ts solo descarga el catálogo CIUO 08 y el mapa (una única llamada, same-origin).
  const withNetwork = new Set(["research-service.ts", "employer.ts", "custody.ts"]);
  const custody = readFileSync(join(dir, "custody.ts"), "utf8");
  assert.equal(custody.match(/fetch\(/g)?.length, 1);
  assert.ok(custody.includes("fetch(`/research-catalog/${file}`"));
  const employer = readFileSync(join(dir, "employer.ts"), "utf8");
  assert.equal(employer.match(/fetcher\(/g)?.length, 1);
  assert.ok(/fetcher\(`\$\{h11 \? H11_SNAPSHOT_PATH : SNAPSHOT_PATH\}\$\{pin\.code\}\.json`/.test(employer));
  for (const file of readdirSync(dir)) {
    const source = readFileSync(join(dir, file), "utf8");
    const network = withNetwork.has(file) ? [] : [/\bfetch\b/];
    // ADR-0027 D27-04: pending-submission.ts is the only module with sessionStorage.
    const storage = file === "pending-submission.ts" ? [] : [/sessionStorage/];
    for (const forbidden of [...network, ...storage, /localStorage/, /indexedDB/, /document\.cookie/,
      /navigator\.(userAgent|sendBeacon)/, /https?:\/\//, /<script/i, /XMLHttpRequest/, /WebSocket/]) {
      assert.ok(!forbidden.test(source), `${file}: ${forbidden}`);
    }
  }
});

// ---- recorridos aleatorios con semilla y oráculo del backend ----

function mulberry32(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function randomRecords(count, seed) {
  const rnd = mulberry32(seed);
  const pick = (list) => list[Math.floor(rnd() * list.length)];
  const records = [];
  for (let n = 0; n < count; n++) {
    let s = eligible();
    for (let steps = 0; steps < 80 && s.step !== "confirm"; steps++) {
      const r = rnd();
      if (s.step === "guide") s = r < 0.05 ? requestSubmit(s) : advance(s);
      else if (s.step === "review") {
        if (r < 0.3) s = revisit(s, pick(s.presented.filter((id) => enabledItems(s).includes(id))));
        else s = requestSubmit(s);
      } else {
        const item = ITEM_BY_ID[s.step];
        if (r < 0.7) {
          const options = visibleOptions(item, s);
          if (item.multi) {
            let v;
            for (const o of options) if (rnd() < 0.35) v = toggleMulti(item, v, o.code, true);
            s = answerItem(s, s.step, v ?? null);
          } else if (options.length) s = answerItem(s, s.step, pick(options).code);
        } else if (r < 0.75) s = answerItem(s, s.step, null);
        if (r < 0.03) s = requestSubmit(s);
        else if (r < 0.15) s = back(s);
        else s = advance(s);
      }
    }
    if (s.step !== "confirm") s = requestSubmit(s);
    const hex = n.toString(16).padStart(32, "0");
    records.push({ K01: `SYN-K01-${hex}`, ...buildRecord(s, `SYN-K02-${hex}`) });
  }
  return records;
}

test("recorridos aleatorios: columnas exactas y solo códigos o estados del instrumento", () => {
  for (const rec of randomRecords(400, 20261218)) {
    assert.deepEqual(Object.keys(rec), ["K01", "K02", "M01a", "M01b", ...VARIABLES]);
    for (const item of ITEMS) {
      const value = rec[item.variable];
      const values = Array.isArray(value) ? value : [value];
      for (const v of values) {
        const territorial = item.territorial && v.startsWith("SYN-");
        assert.ok(territorial || item.codes.includes(v) || item.states.includes(v), `${item.variable}=${v}`);
      }
    }
  }
});

function findPython() {
  const candidates = process.env.THEMIS_PYTHON ? [process.env.THEMIS_PYTHON] : ["python3", "python"];
  for (const cmd of candidates) {
    const probe = spawnSync(cmd, ["-c", "import sys; print(sys.version_info >= (3, 12))"], { encoding: "utf8" });
    if (probe.status === 0 && probe.stdout.trim() === "True") return cmd;
  }
  return null;
}

const python = findPython();

test("oráculo: el validador del backend admite todas las filas del prototipo", { skip: python ? false : "Python 3.12+ no disponible; ejecutar en CASA" }, () => {
  const records = randomRecords(400, 20261218);
  const script = join(repoRoot, "scripts", "research", "check_form_prototype.py");
  const run = spawnSync(python, ["-B", script], { input: JSON.stringify(records), encoding: "utf8" });
  assert.equal(run.status, 0, run.stderr);
  assert.deepEqual(JSON.parse(run.stdout), { checked: 400, rejected: 0 });
});

// 027 (B-6): el texto visible tiene versión y huella registradas; cambiarlo exige una versión nueva.
test("el texto visible coincide con la huella registrada de su versión", () => {
  assert.equal(TEXT_VERSION, "P-v1.0");
  const digest = createHash("sha256").update(textPayload(), "utf8").digest("hex");
  assert.equal(digest, TEXT_FINGERPRINT, "texto cambiado: registre una versión nueva y su huella");
  assert.ok(!/SYN-K02-|SYN-RET-/.test(textPayload()));
});

// 050: la presentación del piloto tiene versión y huella propias, sin marcadores ni identificadores
// internos, y no altera la hoja de R1 (P-v1.0).
test("la presentación del piloto coincide con su huella y no muestra marcadores ni códigos internos", () => {
  assert.equal(PILOT_TEXT_VERSION, "PILOTO-1");
  assert.equal(createHash("sha256").update(pilotPayload(), "utf8").digest("hex"), PILOT_TEXT_FINGERPRINT);
  const visible = [PILOT_TITLE, ...Object.values(PILOT_NOTICE), ...PILOT_ESSENTIALS.flatMap((p) => [p.title, p.text]),
    ...PILOT_SECTIONS.flatMap((s) => [s.heading, ...s.parts]), ...Object.values(PILOT_MESSAGES)].join("\n");
  assert.doesNotMatch(visible, /\[[^\]]*\]|CP-\d|H11|P-v0|SYN|R1|R0|S0|sintétic/);
  for (const topic of ["Participación", "Sus datos", "Organización (opcional)", "Riesgo", "Retiro"]) {
    assert.ok(PILOT_ESSENTIALS.some((p) => p.title === topic), topic);
  }
  // 053: los mensajes propios del piloto no cambian los de P-v1.0, que ya no tienen marcadores.
  assert.notEqual(PILOT_MESSAGES.rejected, P10_MESSAGES.rejected);
  assert.equal(PILOT_MESSAGES.admitted, P10_MESSAGES.admitted);
});

// 054: el aviso LOPDP-1 completa la LOPDP art. 12 sin cambiar la hoja P-v1.0 ni su huella.
test("el aviso LOPDP-1 coincide con su huella y cubre los numerales que faltaban del art. 12", () => {
  assert.equal(LOPDP_NOTICE_VERSION, "LOPDP-1");
  assert.equal(createHash("sha256").update(lopdpPayload(), "utf8").digest("hex"), LOPDP_TEXT_FINGERPRINT);
  const text = LOPDP_NOTICE.parts.join("\n");
  for (const phrase of ["Domicilio:", "Teléfono:", "themis@jorgeandres.dev", "Superintendencia de Protección de Datos Personales",
    "decisiones automatizadas", "respuesta inexacta", "portabilidad", "revocar su consentimiento"]) {
    assert.ok(text.includes(phrase), phrase);
  }
  assert.doesNotMatch(text, /\[[^\]]*\]|CP-\d|H11|P-v0|SYN|R0|S0|sintétic|ficticia/);
  const form = readFileSync(join(here, "..", "app", "research-prototype", "form.tsx"), "utf8");
  assert.match(form, /LOPDP_NOTICE\.heading/);
});
