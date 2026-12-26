// 029 (ADR-0031): referencia interna de la organización y catálogo DPA 2026 (S1 v0.2).
// Solo datos sintéticos. Ejecutar desde apps/web: node --test tests/research-organisation.test.mjs
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import test from "node:test";
import { activateUnits, cantonsOf, isRegularProvince, parseDpaUnits, provinces } from "../app/research-prototype/catalog.ts";
import { REFERENCE_SUMMARY, S1_ITEM_ROWS, describeAnswer, fromRoute, fromSelection, sentSummary } from "../app/research-prototype/employer.ts";
import {
  EMPLOYER, ORGANISATION_FIELD, advance, answerConsent, answerEmployer, answerF1, answerF2, buildRecord,
  initialState, requestSubmit, withVariant,
} from "../app/research-prototype/flow.ts";
import {
  CONSENT_SECTIONS, CONSENT_SUMMARY, DPA_CATALOG_VERSION, ITEMS, S1_DICTIONARY_VERSION,
  S1_V02_INSTRUMENT_VERSION, S1_V02_PINNED_FINGERPRINT,
} from "../app/research-prototype/instrument.ts";
import { createResearchService, envelope } from "../app/research-prototype/research-service.ts";
import { dpaCatalogFile } from "../lib/h11-snapshot.ts";

const ENTRY = { id: "SYN1790000000001", name: "EMPRESA SINTÉTICA", trade: null, province: null, active: true, v18: "SYN-V18-PRIV", v20: "SYN-V20-G", keys: [] };

function confirmed(answer) {
  let s = withVariant(initialState, "S1");
  s = answerF2(answerF1(answerConsent(s, "accept"), "yes"), "yes");
  while (s.step !== EMPLOYER) s = advance(s);
  return requestSubmit(answerEmployer(s, answer));
}

test("S1 v0.2 reproduce la huella anclada del backend con el catálogo DPA 2026", () => {
  const rows = [
    ...ITEMS.map((i) => [i.id, i.variable, [...i.codes], [...i.states].sort(), i.territorial, i.multi]),
    ...S1_ITEM_ROWS.map(([id, variable, codes, states]) => [id, variable, [...codes], [...states].sort(), false, false]),
  ];
  const payload = { catalog: DPA_CATALOG_VERSION, dictionary: S1_DICTIONARY_VERSION, items: rows, version: S1_V02_INSTRUMENT_VERSION };
  assert.equal(createHash("sha256").update(JSON.stringify(payload), "utf8").digest("hex"), S1_V02_PINNED_FINGERPRINT);
});

test("el identificador solo acompaña a la selección confirmada y solo si se pide", () => {
  const state = confirmed(fromSelection(ENTRY));
  const plain = buildRecord(state, "SYN-K02-x", { version: S1_V02_INSTRUMENT_VERSION });
  assert.equal(plain[ORGANISATION_FIELD], undefined);
  const withRef = buildRecord(state, "SYN-K02-x", { version: S1_V02_INSTRUMENT_VERSION, organisation: true });
  assert.equal(withRef[ORGANISATION_FIELD], ENTRY.id);
  assert.equal(withRef.M01a, S1_V02_INSTRUMENT_VERSION);
  // El sobre lo saca de las respuestas: nunca es una variable del corpus.
  const body = envelope(withRef);
  assert.equal(body.organisation, ENTRY.id);
  assert.ok(!(ORGANISATION_FIELD in body.answers) && !JSON.stringify(body.answers).includes(ENTRY.id));
  for (const route of ["particular", "not_found", "dont_know", "not_identified", "refused"]) {
    const other = buildRecord(confirmed(fromRoute(route)), "SYN-K02-x", { organisation: true });
    assert.equal(other[ORGANISATION_FIELD], undefined, route);
    assert.ok(!("organisation" in envelope(other)), route);
  }
});

test("la persona ve que se envía el RUC y que no se guarda", () => {
  const answer = fromSelection(ENTRY);
  assert.ok(!sentSummary(answer).includes("RUC"));
  assert.ok(sentSummary(answer, true).endsWith(REFERENCE_SUMMARY));
  assert.ok(describeAnswer(answer, true).includes("no guarda el RUC ni el nombre"));
  assert.ok(!sentSummary(fromRoute("particular"), true).includes("RUC"));
  // Las partes de la hoja que dicen «solo tipo y actividad» tienen su texto con la referencia.
  const parts = [...CONSENT_SUMMARY, ...CONSENT_SECTIONS.flatMap((s) => s.parts)];
  for (const part of parts.filter((p) => p.s1 && /no se envían|Solo se envían/.test(p.text))) {
    assert.ok(part.withReference && /código interno/.test(part.withReference), part.title);
  }
  // 033: el código es un HMAC; ningún texto lo presenta como cifrado.
  for (const part of parts) assert.doesNotMatch(`${part.text} ${part.withReference ?? ""}`, /cifrada|código cifrado/, part.title);
  // 033 (P-v0.6): se informa el uso futuro en clasificaciones, condicionado a su validación.
  assert.ok(parts.some((p) => p.reference && /clasificaciones de organizaciones/.test(p.text) && /validación metodológica, ética, jurídica y de privacidad/.test(p.text)));
});

test("la apertura de S1 v0.2 devuelve la versión servida", async () => {
  const selector = { code: "H11-UED-SEL-1.0.0", fingerprint: "a".repeat(64) };
  const opening = await createResearchService(async () => new Response(JSON.stringify({
    status: "open", instrument_version: S1_V02_INSTRUMENT_VERSION, consent_version: "SYN-CONSENT-S0-v0.1", selector,
  }), { status: 200 })).open();
  assert.deepEqual(opening, { status: "open", selector, instrument: S1_V02_INSTRUMENT_VERSION });
});

test("catálogo DPA: solo provincias y cantones; las unidades 90 nunca se eligen", () => {
  const unit = (code, level, parent) => ({ code, level, name: `UNIDAD SINTÉTICA ${code}`, parent, region: null, selectable: level !== "special", type: level === "special" ? "special" : "regular" });
  const doc = { catalog: DPA_CATALOG_VERSION, format: "THEMIS-DPA v1", units: [unit("01", "province", null), unit("0101", "canton", "01"), unit("90", "special", null), unit("9006", "special", "90")] };
  const units = parseDpaUnits(JSON.stringify(doc), DPA_CATALOG_VERSION);
  assert.ok(units);
  activateUnits(units);
  try {
    assert.deepEqual(provinces().map((u) => u.code), ["01"]);
    assert.deepEqual(cantonsOf("01").map((u) => u.code), ["0101"]);
    assert.ok(!isRegularProvince("90") && cantonsOf("90").length === 0);
  } finally {
    activateUnits(null);
  }
  assert.ok(isRegularProvince("SYN-P01"), "sin activar, el catálogo sintético");
  assert.equal(parseDpaUnits(JSON.stringify({ ...doc, catalog: "SYN-CAT-v1" }), DPA_CATALOG_VERSION), null);
  const selectable90 = { ...doc, units: [...doc.units, { ...unit("91", "special", null), selectable: true }] };
  assert.equal(parseDpaUnits(JSON.stringify(selectable90), DPA_CATALOG_VERSION), null);
});

test("el catálogo DPA solo se lee con el acta y fuera del repositorio", () => {
  const env = { THEMIS_H11_ACT: "H11-029", THEMIS_H11_SNAPSHOT_DIR: "/custody" };
  assert.match(dpaCatalogFile(env, "SYN-CAT-DPA2026.json", "/repo") ?? "", /custody[\\/]SYN-CAT-DPA2026\.json$/);
  assert.equal(dpaCatalogFile({ ...env, THEMIS_H11_ACT: undefined }, "SYN-CAT-DPA2026.json", "/repo"), null);
  assert.equal(dpaCatalogFile({ ...env, THEMIS_H11_SNAPSHOT_DIR: "/repo/data" }, "SYN-CAT-DPA2026.json", "/repo"), null);
  assert.equal(dpaCatalogFile(env, "../secret.json", "/repo"), null);
});
