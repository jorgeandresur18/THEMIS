// Pruebas del servicio real del canal A (HER-06) con un fetch simulado. Solo datos sintéticos.
// Ejecutar desde apps/web: node --test tests/research-service.test.mjs
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { answerConsent, answerF1, answerF2, buildRecord, requestSubmit } from "../app/research-prototype/flow.ts";
import { initialState } from "../app/research-prototype/flow.ts";
import { CONSENT_VERSION, INSTRUMENT_VERSION, ITEMS } from "../app/research-prototype/instrument.ts";
import { newSubmissionKey } from "../app/research-prototype/mock-service.ts";
import { createResearchService, envelope } from "../app/research-prototype/research-service.ts";
import { createSubmissionGate } from "../app/research-prototype/submission-gate.ts";

const here = dirname(fileURLToPath(import.meta.url));
const app = resolve(here, "..", "app");
const CODE = "SYN-RET-0000-1111-2222-3333-4444-5555-6666-7777-abcd"; // synthetic, never real

function record() {
  let s = answerConsent(initialState, "accept");
  s = answerF1(s, "yes");
  s = answerF2(s, "yes");
  return buildRecord(requestSubmit(s), newSubmissionKey());
}

function fake(responses) {
  const calls = [];
  const queue = [...responses];
  const fetcher = async (url, init) => {
    calls.push({ url, init, body: JSON.parse(init.body) });
    const next = queue.shift();
    if (next instanceof Error) throw next;
    return new Response(typeof next.body === "string" ? next.body : JSON.stringify(next.body ?? {}), {
      status: next.status ?? 200, headers: { "Content-Type": "application/json" },
    });
  };
  return { fetcher, calls };
}

test("envelope separates the key and versions from the answers by variable", () => {
  const row = record();
  const sent = envelope(row);
  assert.equal(sent.submission_key, row.K02);
  assert.match(sent.submission_key, /^SYN-K02-[0-9a-f]{32}$/);
  assert.equal(sent.instrument_version, INSTRUMENT_VERSION);
  assert.equal(sent.consent_version, CONSENT_VERSION);
  assert.equal(sent.consent_affirmed, true);
  assert.deepEqual(Object.keys(sent.answers).sort(), ITEMS.map((i) => i.variable).sort());
  for (const name of ["K01", "K02", "M01a", "M01b"]) assert.equal(name in sent.answers, false);
});

test("requests are same-origin JSON without credentials", async () => {
  const { fetcher, calls } = fake([{ body: { status: "open" } }, { body: { recorded: true } }]);
  const service = createResearchService(fetcher);
  assert.deepEqual(await service.open(), { status: "open" });
  await service.record("consent_accepted");
  assert.equal(calls[0].url, "/api/v1/research/s0/opening");
  assert.deepEqual(calls[1].body, { event: "consent_accepted" });
  for (const { init } of calls) {
    assert.equal(init.method, "POST");
    assert.equal(init.credentials, "omit");
    assert.equal(init.headers["Content-Type"], "application/json");
  }
});

test("opening maps closed, refused and failing services", async () => {
  const cases = [
    [{ body: { status: "unavailable" } }, "unavailable"],
    [{ status: 403, body: {} }, "unavailable"],
    [{ status: 503, body: {} }, "uncertain"],
    [new Error("offline"), "uncertain"],
  ];
  for (const [response, expected] of cases) {
    const { fetcher } = fake([response]);
    assert.deepEqual(await createResearchService(fetcher).open(), { status: expected });
  }
});

test("submission outcomes: admitted, duplicate, verified rejection and uncertain", async () => {
  const cases = [
    [{ body: { result: "admitted" } }, { status: "admitted", duplicate: false, code: null }],
    [{ body: { result: "admitted", withdrawal_code: CODE } },
      { status: "admitted", duplicate: false, code: CODE }],
    // MNE-11: a duplicate never carries a code, even if one were sent.
    [{ body: { result: "duplicate", withdrawal_code: CODE } },
      { status: "admitted", duplicate: true, code: null }],
    ...["invalid", "consent_missing", "not_open", "paused", "limit", "deadline", "closed_limit",
      "closed_deadline", "closed_early"].map((r) => [{ body: { result: r } }, { status: "rejected" }]),
    [{ status: 422, body: {} }, { status: "rejected" }],
    [{ status: 413, body: {} }, { status: "rejected" }],
    [{ status: 429, body: {} }, { status: "uncertain" }],
    [{ status: 503, body: {} }, { status: "uncertain" }],
    [{ body: "not json" }, { status: "uncertain" }],
    [{ body: { result: "unknown" } }, { status: "uncertain" }],
    [new Error("timeout"), { status: "uncertain" }],
  ];
  for (const [response, expected] of cases) {
    const { fetcher } = fake([response]);
    assert.deepEqual(await createResearchService(fetcher).submit(record()), expected, JSON.stringify(response));
  }
});

test("a retry after an uncertain result reuses the same submission key (RL-07)", async () => {
  const { fetcher, calls } = fake([{ status: 503 }, { body: { result: "duplicate" } }]);
  const service = createResearchService(fetcher);
  const row = record();
  assert.deepEqual(await service.submit(row), { status: "uncertain" });
  assert.deepEqual(await service.submit(row), { status: "admitted", duplicate: true, code: null });
  assert.equal(calls[0].body.submission_key, calls[1].body.submission_key);
});

// MNE-11 (ADR-0026 D11-02): the code only travels in the body of a same-origin request.
test("withdrawal requests send only the code and map every outcome", async () => {
  const cases = [
    [{ body: { result: "received" } }, "received"],
    [{ body: { result: "malformed" } }, "malformed"],
    [{ body: { result: "throttled" } }, "throttled"],
    [{ status: 422, body: {} }, "malformed"],
    [{ status: 503, body: {} }, "uncertain"],
    [{ body: "not json" }, "uncertain"],
    [{ body: { result: "applied" } }, "uncertain"],
    [new Error("offline"), "uncertain"],
  ];
  for (const [response, expected] of cases) {
    const { fetcher, calls } = fake([response]);
    assert.equal(await createResearchService(fetcher).withdraw(CODE), expected, JSON.stringify(response));
    assert.equal(calls[0].url, "/api/v1/research/s0/withdrawals");
    assert.deepEqual(calls[0].body, { code: CODE });
    assert.equal(calls[0].init.credentials, "omit");
    assert.doesNotMatch(calls[0].url, /SYN-RET/);
  }
});

test("event failures never interrupt the participant", async () => {
  const { fetcher } = fake([new Error("offline")]);
  await assert.doesNotReject(createResearchService(fetcher).record("ended_by_f1"));
});

function sources(dir) {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? sources(path) : /\.(ts|tsx)$/.test(name) ? [path] : [];
  });
}

test("web holds no research credential and the form keeps nothing in the browser (AC-17)", () => {
  for (const path of sources(app)) {
    const text = readFileSync(path, "utf8");
    assert.doesNotMatch(text, /RESEARCH_/, path);
    if (path.includes("research")) {
      assert.doesNotMatch(text, /localStorage|sessionStorage|indexedDB|document\.cookie/, path);
    }
  }
});

test("the proxy forwards no cookie for research routes and drops Set-Cookie", () => {
  const route = readFileSync(join(app, "api", "v1", "[...segments]", "route.ts"), "utf8");
  assert.match(route, /research \? \["content-type", "origin"\]/);
  assert.match(route, /if \(!research\) for \(const cookie of api\.headers\.getSetCookie\(\)\)/);
});

// V-06 (024-E.3): dos activaciones síncronas de «Enviar respuestas» no deben producir dos envíos.
test("submission gate fixes one K02 and lets a single submission through", async () => {
  let keys = 0;
  const gate = createSubmissionGate(() => { keys += 1; return newSubmissionKey(); });
  const build = (key) => ({ K02: key });
  const first = gate.fix(build);
  const second = gate.fix(build);
  assert.equal(first, second);
  assert.equal(keys, 1);
  assert.equal(gate.begin(), true);
  assert.equal(gate.begin(), false);
  gate.end();
  assert.equal(gate.begin(), true, "retry after the outcome is allowed");
  assert.equal(gate.current().K02, first.K02, "the retry reuses the same K02");
  gate.reset();
  assert.equal(gate.current(), null);
  assert.notEqual(gate.fix(build).K02, first.K02);
});

test("two synchronous activations through the gate send one request with one K02", async () => {
  const { fetcher, calls } = fake([{ body: { result: "admitted" } }, { body: { result: "admitted" } }]);
  const service = createResearchService(fetcher);
  const gate = createSubmissionGate(newSubmissionKey);
  const pending = [];
  const activate = () => {
    const row = gate.fix((key) => ({ ...record(), K02: key }));
    if (!gate.begin()) return;
    pending.push(service.submit(row).then((outcome) => { gate.end(); return outcome; }));
  };
  activate();
  activate();
  const outcomes = await Promise.all(pending);
  assert.equal(calls.length, 1);
  assert.equal(outcomes.length, 1);
});