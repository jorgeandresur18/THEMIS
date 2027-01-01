// 056: seguimiento público de R1 y bloque laboral de las fichas. Ejecutar desde apps/web:
// node --test tests/r1-progress.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { goalPercent, parseR1Progress, participationText, statusText } from "../app/observatory/r1-progress.ts";
import { LABOUR_INSUFFICIENT, labourBlock } from "../app/observatory/model.ts";

const read = (...parts) => readFileSync(new URL(`../${parts.join("/")}`, import.meta.url), "utf8");
const BASE = {
  format: "THEMIS-R1-PROGRESS v1",
  study: "Estudio sobre condiciones de trabajo en Ecuador (R1)",
  source: "Cuestionario voluntario de THEMIS",
  status: "open",
  opens_on: "2026-12-29",
  deadline: "2027-02-22",
  goal: 400,
  participation: { below_threshold: true, at_least: 0 },
  threshold: 10,
  updated_on: "2027-01-02",
  results: { status: "not_published" },
};
const doc = (over = {}) => JSON.stringify({ ...BASE, ...over });

test("por debajo del umbral dice «Menos de 10» y nunca una cifra", () => {
  const p = parseR1Progress(doc());
  assert.ok(p);
  assert.equal(participationText(p), "Menos de 10 participaciones");
  assert.equal(statusText(p), "Recopilación abierta");
  assert.equal(goalPercent(p), 0);
});

test("por encima, la decena inferior y el avance redondeado", () => {
  const p = parseR1Progress(doc({ participation: { below_threshold: false, at_least: 130 } }));
  assert.ok(p);
  assert.match(participationText(p), /^Al menos 130 participaciones válidas$/);
  assert.equal(goalPercent(p), 32);
});

test("se rechaza cualquier archivo con cifras exactas, resultados o forma inesperada", () => {
  for (const bad of [
    doc({ participation: { below_threshold: false, at_least: 27 } }),
    doc({ participation: { below_threshold: false, at_least: 0 } }),
    doc({ participation: { below_threshold: true, at_least: 10 } }),
    doc({ threshold: 5, participation: { below_threshold: false, at_least: 5 } }),
    doc({ results: { status: "published", national: [] } }),
    doc({ results: { status: "not_published", provincial: [] } }),
    doc({ format: "otro" }),
    doc({ status: "abierta" }),
    doc({ deadline: "2027-02-30" }),
    doc({ goal: 0 }),
    "no es json",
    "[]",
  ]) assert.equal(parseR1Progress(bad), null, bad);
});

test("la sección pública distingue la fuente y no usa JavaScript del navegador", () => {
  const source = read("app", "observatory", "r1-follow-up.tsx");
  assert.doesNotMatch(source, /"use client"/);
  assert.match(source, /no es un dato oficial/);
  assert.match(source, /href="\/research"/);
  assert.doesNotMatch(source, /anónim/);
  const page = read("app", "observatorio", "page.tsx");
  assert.match(page, /<R1FollowUp \/>/);
});

test("sin bloque publicado, la ficha dice «Sin información suficiente» y no cuenta respuestas", () => {
  for (const raw of [undefined, null, {}, { format: "THEMIS-LABOUR-ORG v1", status: "insufficient", count: 3 }]) {
    const b = labourBlock(raw);
    assert.equal(b.status, "insufficient");
    assert.deepEqual(b.indicators, []);
  }
  assert.equal(LABOUR_INSUFFICIENT, "Sin información suficiente para generar indicadores laborales");
  const published = {
    format: "THEMIS-LABOUR-ORG v1", status: "published", publication_act: "ACTA-X", updated_on: "2027-04-01",
    coverage: "cobertura", uncertainty: "límites", indicators: [{ key: "E1", label: "Sin afiliación", share: 0.25, base: 40 }],
  };
  assert.equal(labourBlock(published).status, "published");
  // Una base menor que 10 anula el bloque entero.
  assert.equal(labourBlock({ ...published, indicators: [{ key: "E1", label: "x", share: 0.5, base: 4 }] }).status, "insufficient");
  assert.equal(labourBlock({ ...published, publication_act: undefined }).status, "insufficient");
});
