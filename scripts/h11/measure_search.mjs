// HER-11 (ADR-0029): medición local del buscador sobre una instantánea H11, fuera del repositorio.
//
//   node scripts/h11/measure_search.mjs --snapshot FILE --fingerprint SHA256 --queries FILE
//
// Usa el mismo código que el navegador (employer.ts: parseSnapshot y searchPage). El archivo de
// consultas, una por línea, lo escribe el responsable en la carpeta de custodia. Solo imprime
// tiempos y recuentos agregados: nunca una consulta, un nombre, un identificador ni una ruta.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname, isAbsolute, relative, resolve } from "node:path";
import { performance } from "node:perf_hooks";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { parseSnapshot, searchPage } from "../../apps/web/app/research-prototype/employer.ts";

const repository = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const CODE = /^H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$/;

function refuse(code) {
  process.stderr.write(`refused: ${code}\n`);
  process.exit(2);
}

function outside(path) {
  const full = resolve(path);
  const rel = relative(repository, full);
  // Otra unidad (Windows) da una ruta absoluta: también está fuera.
  if (!rel.startsWith("..") && !isAbsolute(rel)) refuse("inside_repository");
  return full;
}

const { values } = parseArgs({
  options: { snapshot: { type: "string" }, fingerprint: { type: "string" }, queries: { type: "string" } },
});
if (!values.snapshot || !values.queries || !/^[0-9a-f]{64}$/.test(values.fingerprint ?? "")) refuse("arguments");

const started = performance.now();
const bytes = readFileSync(outside(values.snapshot));
if (createHash("sha256").update(bytes).digest("hex") !== values.fingerprint) refuse("fingerprint_mismatch");
const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
const code = JSON.parse(text).snapshot;
if (typeof code !== "string" || !CODE.test(code)) refuse("not_h11");
const snapshot = parseSnapshot(text, code);
if (snapshot === null) refuse("malformed");
const loadMs = performance.now() - started;

const queries = readFileSync(outside(values.queries), "utf8").split(/\r?\n/).map((q) => q.trim()).filter(Boolean);
if (queries.length === 0) refuse("no_queries");
const times = [];
let found = 0;
let truncated = 0;
for (const query of queries) {
  const t0 = performance.now();
  const page = searchPage(snapshot, query);
  times.push(performance.now() - t0);
  if (page.hits.length > 0) found += 1;
  if (page.more) truncated += 1;
}
times.sort((a, b) => a - b);
const at = (p) => times[Math.min(times.length - 1, Math.floor(p * times.length))];
const round = (ms) => Math.round(ms * 100) / 100;
process.stdout.write(`${JSON.stringify({
  snapshot: code,
  bytes: bytes.length,
  entries: snapshot.entries.length,
  load_and_parse_ms: round(loadMs),
  queries: queries.length,
  queries_with_results: found,
  queries_without_results: queries.length - found,
  queries_over_20_results: truncated,
  search_ms: { p50: round(at(0.5)), p95: round(at(0.95)), max: round(times.at(-1)) },
  // 025-G: memoria del proceso con el catálogo cargado (MB).
  memory_mb: { rss: Math.round(process.memoryUsage().rss / 2 ** 20), heap_used: Math.round(process.memoryUsage().heapUsed / 2 ** 20) },
})}\n`);
