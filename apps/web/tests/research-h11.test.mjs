// Pruebas del modo H11 del buscador (ADR-0029, Propuesto; HER-11). Solo datos sintéticos.
// Ejecutar desde apps/web: node --test tests/research-h11.test.mjs
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import {
  H11_SNAPSHOT_PATH, isH11, loadSnapshot, normalizeName, parseSnapshot, searchEntries, syntheticSearchHint,
} from "../app/research-prototype/employer.ts";
import { h11Pin, h11Published, h11SnapshotFile, repositoryRoot } from "../lib/h11-snapshot.ts";

const repoRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..", "..");
const outside = join(tmpdir(), "h11-snapshots");
const ENV = { THEMIS_H11_ACT: "H11-TEST", THEMIS_H11_SNAPSHOT_DIR: outside };
const CODE = "H11-UED-SEL-0.1.0";

function entry(id, name) {
  return {
    former: [], id, name, name_norm: normalizeName(name), province: null, status: "active",
    trade: null, trade_norm: null, v18: "SYN-V18-OTR", v20: "SYN-V20-G",
  };
}

function snapshot(code, entries) {
  return JSON.stringify({ format: "UED-SEL v1", snapshot: code, normalization: { version: "UED-NORM-3" }, entries });
}

const H11_TEXT = snapshot(CODE, [entry("SYN0000000101001", "EMPRESA ANDINA SINTÉTICA")]);
const H11_PIN = { code: CODE, fingerprint: createHash("sha256").update(H11_TEXT).digest("hex") };

function fetcherFor(text) {
  const calls = [];
  const fetcher = async (url) => {
    calls.push(url);
    return new Response(text, { status: 200 });
  };
  return { calls, fetcher };
}

test("la ubicación H11 está deshabilitada por omisión", () => {
  assert.equal(h11SnapshotFile({}, CODE, "127.0.0.1:3000", repoRoot), null);
  assert.equal(h11SnapshotFile({ THEMIS_H11_ACT: "H11-TEST" }, CODE, "127.0.0.1:3000", repoRoot), null);
  assert.equal(h11SnapshotFile({ THEMIS_H11_SNAPSHOT_DIR: outside }, CODE, "127.0.0.1:3000", repoRoot), null);
});

test("la ubicación H11 exige bucle local, código H11 y carpeta fuera del repositorio", () => {
  assert.equal(h11SnapshotFile(ENV, CODE, "127.0.0.1:3000", repoRoot), join(outside, `${CODE}.json`));
  assert.equal(h11SnapshotFile(ENV, CODE, "localhost:3000", repoRoot), join(outside, `${CODE}.json`));
  for (const host of [null, "192.168.1.10:3000", "themis.example:3000", "127.0.0.1"]) {
    assert.equal(h11SnapshotFile(ENV, CODE, host, repoRoot), null, String(host));
  }
  for (const code of ["SYN-UED-SEL-1.0.0", "H11-UED-SEL-0.1.0/../x", "../H11-UED-SEL-0.1.0", "H11-UED-SEL-1"]) {
    assert.equal(h11SnapshotFile(ENV, code, "127.0.0.1:3000", repoRoot), null, code);
  }
  const inside = { ...ENV, THEMIS_H11_SNAPSHOT_DIR: join(repoRoot, "apps", "web", "public") };
  assert.equal(h11SnapshotFile(inside, CODE, "127.0.0.1:3000", repoRoot), null);
  assert.equal(h11SnapshotFile({ ...ENV, THEMIS_H11_SNAPSHOT_DIR: "relativa" }, CODE, "127.0.0.1:3000", repoRoot), null);
});

test("el pin H11 solo existe con el acta", () => {
  const pin = `${H11_PIN.code}:${H11_PIN.fingerprint}`;
  assert.equal(h11Pin({ THEMIS_H11_SELECTOR_PIN: pin }), null);
  assert.deepEqual(h11Pin({ THEMIS_H11_ACT: "H11-TEST", THEMIS_H11_SELECTOR_PIN: pin }), H11_PIN);
  for (const bad of ["SYN-UED-SEL-1.0.0:" + H11_PIN.fingerprint, `${CODE}:abc`, `${pin}:x`, ""]) {
    assert.equal(h11Pin({ THEMIS_H11_ACT: "H11-TEST", THEMIS_H11_SELECTOR_PIN: bad }), null, bad);
  }
});

// 050: con el acta de publicación, la página lo indica y el navegador descarga desde el dominio
// público; sin ella, el dominio público sigue rechazado antes de cualquier petición.
test("la instantánea H11 se carga desde el dominio público solo con el acta de publicación", async () => {
  const unpublished = fetcherFor(H11_TEXT);
  assert.equal(await loadSnapshot(H11_PIN, unpublished.fetcher, "themis.example", false), null);
  assert.deepEqual(unpublished.calls, []);
  const published = fetcherFor(H11_TEXT);
  const loaded = await loadSnapshot(H11_PIN, published.fetcher, "themis.example", true);
  assert.deepEqual(published.calls, [`${H11_SNAPSHOT_PATH}${CODE}.json`]);
  assert.equal(loaded?.entries.length, 1);
  assert.equal(h11Published({ THEMIS_H11_ACT: "H11-TEST" }), false);
  assert.equal(h11Published({ THEMIS_H11_ACT: "H11-TEST", THEMIS_H11_PUBLICATION_ACT: "pub lica" }), false);
  assert.equal(h11Published({ THEMIS_H11_PUBLICATION_ACT: "H11-PUB-042" }), false);
  assert.equal(h11Published({ THEMIS_H11_ACT: "H11-TEST", THEMIS_H11_PUBLICATION_ACT: "H11-PUB-042" }), true);
});
test("la instantánea H11 solo se carga desde la interfaz de bucle local", async () => {
  const remote = fetcherFor(H11_TEXT);
  assert.equal(await loadSnapshot(H11_PIN, remote.fetcher, "themis.example"), null);
  assert.equal(await loadSnapshot(H11_PIN, remote.fetcher, undefined), null);
  assert.deepEqual(remote.calls, []);
  const local = fetcherFor(H11_TEXT);
  const loaded = await loadSnapshot(H11_PIN, local.fetcher, "127.0.0.1");
  assert.deepEqual(local.calls, [`${H11_SNAPSHOT_PATH}${CODE}.json`]);
  assert.equal(loaded?.entries.length, 1);
  assert.equal(searchEntries(loaded, "andina")[0].entry.id, "SYN0000000101001");
  assert.equal(syntheticSearchHint(H11_PIN), null);
  assert.ok(isH11(H11_PIN));
});

test("la raíz del repositorio se busca por AGENTS.md; sin él, la del código", () => {
  const web = join(repoRoot, "apps", "web");
  assert.equal(repositoryRoot(web, (dir) => existsSync(join(dir, "AGENTS.md"))), repoRoot);
  assert.equal(repositoryRoot("/app", () => false), resolve("/app"));
});

test("la medición solo imprime agregados", () => {
  const dir = mkdtempSync(join(tmpdir(), "h11-measure-"));
  try {
    const file = join(dir, `${CODE}.json`);
    writeFileSync(file, H11_TEXT);
    writeFileSync(join(dir, "consultas.txt"), "andina\nbosque\n");
    const script = join(repoRoot, "scripts", "h11", "measure_search.mjs");
    const run = (snapshotFile) => spawnSync(process.execPath, ["--no-warnings", script, "--snapshot", snapshotFile,
      "--fingerprint", H11_PIN.fingerprint, "--queries", join(dir, "consultas.txt")], { encoding: "utf8" });
    const ok = run(file);
    assert.equal(ok.status, 0, ok.stderr);
    const summary = JSON.parse(ok.stdout);
    assert.equal(summary.entries, 1);
    assert.equal(summary.queries_with_results, 1);
    assert.equal(summary.queries_without_results, 1);
    for (const leaked of ["andina", "ANDINA", "bosque", "SYN0", dir]) assert.ok(!ok.stdout.includes(leaked), leaked);
    const inside = run(join(repoRoot, "AGENTS.md"));
    assert.equal(inside.status, 2);
    assert.equal(inside.stderr.trim(), "refused: inside_repository");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("cada modo admite solo sus identificadores", () => {
  assert.equal(parseSnapshot(H11_TEXT.replace(CODE, "SYN-UED-SEL-0.1.0"), "SYN-UED-SEL-0.1.0"), null);
  const shortIds = snapshot(CODE, [entry("SYN0000000101", "EMPRESA ANDINA SINTÉTICA")]);
  assert.equal(parseSnapshot(shortIds, CODE), null);
  assert.notEqual(parseSnapshot(H11_TEXT, CODE), null);
});

test("en H11, un nombre hecho solo de signos se admite y se encuentra por el RUC", () => {
  // 025-H: 12 de 576 201 entradas reales tienen un nombre que se normaliza como "".
  const signs = { ...entry("SYN0000000102001", "***"), trade: "...", trade_norm: "" };
  assert.equal(signs.name_norm, "");
  const text = snapshot(CODE, [entry("SYN0000000101001", "EMPRESA ANDINA SINTÉTICA"), signs]);
  const parsed = parseSnapshot(text, CODE);
  assert.notEqual(parsed, null);
  assert.deepEqual(searchEntries(parsed, "SYN0000000102001").map((h) => h.entry.name), ["***"]);
  assert.deepEqual(searchEntries(parsed, "***"), []);
  // El modo ordinario mantiene la exigencia de una forma normalizada no vacía.
  const valid = entry("SYN0000000102", "EMPRESA ANDINA SINTÉTICA");
  const ordinary = (norm) => snapshot("SYN-UED-SEL-0.1.0", [{ ...valid, name_norm: norm }]);
  assert.notEqual(parseSnapshot(ordinary(valid.name_norm), "SYN-UED-SEL-0.1.0"), null);
  assert.equal(parseSnapshot(ordinary(""), "SYN-UED-SEL-0.1.0"), null);
});

// ADR-0030 (028): detrás del proxy público, solo con el acta de publicación.
test("la instantánea H11 no se sirve por el proxy público sin el acta de publicación", () => {
  const file = join(outside, `${CODE}.json`);
  assert.equal(h11SnapshotFile(ENV, CODE, "127.0.0.1:3000", repoRoot, true), null);
  assert.equal(h11SnapshotFile({ ...ENV, THEMIS_H11_PUBLICATION_ACT: "" }, CODE, "127.0.0.1:3000", repoRoot, true), null);
  assert.equal(h11SnapshotFile({ ...ENV, THEMIS_H11_PUBLICATION_ACT: "pub lica" }, CODE, "127.0.0.1:3000", repoRoot, true), null);
  assert.equal(h11SnapshotFile({ ...ENV, THEMIS_H11_PUBLICATION_ACT: "H11-PUB-1" }, CODE, "127.0.0.1:3000", repoRoot, true), file);
  assert.equal(h11SnapshotFile(ENV, CODE, "127.0.0.1:3000", repoRoot, false), file);
  const route = readFileSync(join(repoRoot, "apps/web/app/research-selector-h11/[code]/route.ts"), "utf8");
  assert.match(route, /x-themis-public/);
});
