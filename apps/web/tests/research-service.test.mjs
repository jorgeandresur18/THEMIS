// Pruebas del servicio real del canal A (HER-06) con un fetch simulado. Solo datos sintéticos.
// Ejecutar desde apps/web: node --test tests/research-service.test.mjs
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { answerConsent, answerF1, answerF2, buildRecord, exit, requestSubmit } from "../app/research-prototype/flow.ts";
import { initialState } from "../app/research-prototype/flow.ts";
import {
  CONSENT_VERSION, INSTRUMENT_VERSION, ITEMS, REAL_CHECK_CONSENT_VERSION, REAL_CHECK_INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION,
  S1_V04_INSTRUMENT_VERSION,
} from "../app/research-prototype/instrument.ts";
import { newSubmissionKey } from "../app/research-prototype/mock-service.ts";
import { createResearchService, envelope, retryDelay } from "../app/research-prototype/research-service.ts";
import { createSubmissionGate } from "../app/research-prototype/submission-gate.ts";
import {
  PENDING_ENTRY, PENDING_TTL_MS, claimKey, clearPending, loadPending, openingPhase, releaseOnEnding, revalidate,
  savePending, untilExpiry,
} from "../app/research-prototype/pending-submission.ts";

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
      status: next.status ?? 200, headers: { "Content-Type": "application/json", ...(next.headers ?? {}) },
    });
  };
  return { fetcher, calls, pending: () => queue.length };
}

const noWait = async () => {};
const busy = { status: 429, body: {}, headers: { "Retry-After": "2" } };
// F29-M03: an opening states the versions it serves.
const OPEN_S0 = { status: "open", instrument_version: INSTRUMENT_VERSION, consent_version: CONSENT_VERSION };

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
  const { fetcher, calls } = fake([{ body: OPEN_S0 }, { body: { recorded: true } }]);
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
    // ADR-0027 D27-03: a duplicate carries the same code while it is registered, else none.
    [{ body: { result: "duplicate", withdrawal_code: CODE } },
      { status: "admitted", duplicate: true, code: CODE }],
    [{ body: { result: "duplicate", withdrawal_code: null } },
      { status: "admitted", duplicate: true, code: null }],
    ...["invalid", "consent_missing", "not_open"].map((r) => [{ body: { result: r } }, { status: "rejected" }]),
    // F29-A01 (024-F.32): a campaign-state refusal is never definitive; with not_stored the
    // outcome stays uncertain and the same K02 is kept (ADR-0027, RV-02).
    ...["paused", "limit", "deadline", "closed_limit", "closed_deadline", "closed_early"].map((r) => [
      [{ body: { result: r } }, { body: { result: "not_stored" } }], { status: "uncertain" }]),
    [{ status: 422, body: {} }, { status: "rejected" }],
    [{ status: 413, body: {} }, { status: "rejected" }],
    // 429 on every automatic attempt (R-H6-2): still uncertain, the same K02 may be retried.
    [[busy, busy, busy], { status: "uncertain" }],
    [{ status: 503, body: {} }, { status: "uncertain" }],
    [{ body: "not json" }, { status: "uncertain" }],
    [{ body: { result: "unknown" } }, { status: "uncertain" }],
    [new Error("timeout"), { status: "uncertain" }],
  ];
  for (const [response, expected] of cases) {
    const { fetcher, pending } = fake(Array.isArray(response) ? response : [response]);
    assert.deepEqual(await createResearchService(fetcher, noWait).submit(record()), expected, JSON.stringify(response));
    assert.equal(pending(), 0, JSON.stringify(response));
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
    // ADR-0027 D27-02: no lockout any more; an inherited "throttled" is uncertain.
    [{ body: { result: "throttled" } }, "uncertain"],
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

// R-H6-2 (024-F.1 E0.3): 429 is issued before the database, so the same request is repeated
// after Retry-After, at most twice; other failures are never repeated automatically.
test("429 is retried after Retry-After with the same body, at most twice", async () => {
  const waits = [];
  const sleep = async (ms) => { waits.push(ms); };
  const { fetcher, calls } = fake([
    { status: 429, body: {}, headers: { "Retry-After": "3" } }, busy, { body: { result: "admitted", withdrawal_code: CODE } },
  ]);
  const row = record();
  assert.deepEqual(await createResearchService(fetcher, sleep).submit(row),
    { status: "admitted", duplicate: false, code: CODE });
  assert.deepEqual(waits, [3000, 2000]);
  assert.equal(calls.length, 3);
  assert.equal(new Set(calls.map((c) => JSON.stringify(c.body))).size, 1);
  assert.equal(calls[0].body.submission_key, row.K02);
});

test("opening, events and withdrawals also wait for capacity", async () => {
  const { fetcher: f1, calls: c1 } = fake([busy, { body: OPEN_S0 }]);
  assert.deepEqual(await createResearchService(f1, noWait).open(), { status: "open" });
  assert.equal(c1.length, 2);
  const { fetcher: f2, calls: c2 } = fake([busy, { body: { recorded: true } }]);
  await createResearchService(f2, noWait).record("consent_accepted");
  assert.equal(c2.length, 2);
  const { fetcher: f3, calls: c3 } = fake([busy, { body: { result: "received" } }]);
  assert.equal(await createResearchService(f3, noWait).withdraw(CODE), "received");
  assert.equal(c3.length, 2);
  // An exhausted opening stays "uncertain", as before.
  const { fetcher: f4, calls: c4 } = fake([busy, busy, busy]);
  assert.deepEqual(await createResearchService(f4, noWait).open(), { status: "uncertain" });
  assert.equal(c4.length, 3);
});

test("no automatic retry for 5xx, network errors or the database throttle", async () => {
  for (const response of [{ status: 503, body: {} }, new Error("offline")]) {
    const { fetcher, calls } = fake([response, { body: { result: "admitted" } }]);
    assert.deepEqual(await createResearchService(fetcher, noWait).submit(record()), { status: "uncertain" });
    assert.equal(calls.length, 1);
  }
  // An inherited 200 "throttled" (RR-M11-2, removed by ADR-0027) is uncertain and not repeated.
  const { fetcher, calls } = fake([{ body: { result: "throttled" } }, { body: { result: "received" } }]);
  assert.equal(await createResearchService(fetcher, noWait).withdraw(CODE), "uncertain");
  assert.equal(calls.length, 1);
});

test("Retry-After is bounded between 1 and 10 seconds", () => {
  assert.equal(retryDelay("2"), 2000);
  assert.equal(retryDelay("0"), 1000);
  assert.equal(retryDelay("3600"), 10000);
  assert.equal(retryDelay(null), 2000);
  assert.equal(retryDelay("Wed, 21 Oct 2026 07:28:00 GMT"), 2000);
  assert.equal(retryDelay("-5"), 2000);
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

// AC-17 as replaced by ADR-0027 AC27-10 (proposed): only pending-submission.ts may touch the
// browser storage, only sessionStorage, and never with answers or withdrawal codes.
test("web holds no research credential and only the pending key reaches the browser (AC-17, AC27-10)", () => {
  for (const path of sources(app)) {
    const text = readFileSync(path, "utf8");
    assert.doesNotMatch(text, /RESEARCH_/, path);
    if (!path.includes("research")) continue;
    assert.doesNotMatch(text, /localStorage|indexedDB|document\.cookie/, path);
    if (path.endsWith("pending-submission.ts")) {
      assert.equal((text.match(/globalThis\.sessionStorage/g) ?? []).length, 1, "a single access");
      assert.match(text, /const entry: Pending = \{ k02, version, expires: now \+ PENDING_TTL_MS \};/);
      assert.doesNotMatch(text, /answers|withdrawal_code|SYN-RET/);
    } else {
      assert.doesNotMatch(text, /sessionStorage/, path);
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

// ADR-0027 D27-04 (proposed): status of an earlier submission after a reload.
test("status sends only the K02 and maps stored, not stored and uncertain", async () => {
  const key = newSubmissionKey();
  const cases = [
    [{ body: { result: "stored", withdrawal_code: CODE } }, { status: "stored", code: CODE }],
    [{ body: { result: "stored", withdrawal_code: null } }, { status: "stored", code: null }],
    [{ body: { result: "not_stored" } }, { status: "not_stored" }],
    [{ status: 422, body: {} }, { status: "uncertain" }],
    [{ status: 503, body: {} }, { status: "uncertain" }],
    [[busy, busy, busy], { status: "uncertain" }],
    [{ body: "not json" }, { status: "uncertain" }],
    [{ body: { result: "admitted" } }, { status: "uncertain" }],
    [new Error("offline"), { status: "uncertain" }],
  ];
  for (const [response, expected] of cases) {
    const { fetcher, calls } = fake(Array.isArray(response) ? response : [response]);
    assert.deepEqual(await createResearchService(fetcher, noWait).status(key), expected, JSON.stringify(response));
    assert.equal(calls[0].url, "/api/v1/research/s0/submissions/status");
    assert.deepEqual(calls[0].body, { submission_key: key });
    assert.equal(calls[0].init.credentials, "omit");
  }
});

function memoryStore() {
  const data = new Map();
  return {
    data,
    getItem: (name) => (data.has(name) ? data.get(name) : null),
    setItem: (name, value) => { data.set(name, String(value)); },
    removeItem: (name) => { data.delete(name); },
  };
}

// AC27-10: only { k02, version, expires }, removed at a definitive outcome and on expiry.
test("the pending key keeps only the K02, the version and the expiry", () => {
  const store = memoryStore();
  const row = record();
  savePending(store, row.K02, INSTRUMENT_VERSION, 1000);
  assert.deepEqual([...store.data.keys()], [PENDING_ENTRY]);
  const stored = JSON.parse(store.data.get(PENDING_ENTRY));
  assert.deepEqual(Object.keys(stored).sort(), ["expires", "k02", "version"]);
  assert.deepEqual(stored, { k02: row.K02, version: INSTRUMENT_VERSION, expires: 1000 + PENDING_TTL_MS });
  for (const value of Object.values(row)) {
    if (value !== row.K02 && value !== INSTRUMENT_VERSION) {
      assert.ok(!store.data.get(PENDING_ENTRY).includes(JSON.stringify(value)), "no answer is stored");
    }
  }
  assert.deepEqual(loadPending(store, INSTRUMENT_VERSION, 2000), stored);
  assert.equal(loadPending(store, "SYN-INSTR-S0-v9.9", 2000), null, "another version is dropped");
  assert.equal(store.data.size, 0);
  savePending(store, row.K02, INSTRUMENT_VERSION, 1000);
  assert.equal(loadPending(store, INSTRUMENT_VERSION, 1000 + PENDING_TTL_MS), null, "expired");
  assert.equal(store.data.size, 0);
  savePending(store, row.K02, INSTRUMENT_VERSION, 1000);
  clearPending(store);
  assert.equal(store.data.size, 0);
});

test("the pending key refuses anything else and survives a blocked storage", () => {
  const store = memoryStore();
  savePending(store, "SYN-K02-short", INSTRUMENT_VERSION, 0);
  assert.equal(store.data.size, 0);
  const key = newSubmissionKey();
  for (const bad of [
    "not json",
    JSON.stringify({ k02: key, version: INSTRUMENT_VERSION, expires: 5000, answers: {} }),
    JSON.stringify({ k02: key, version: INSTRUMENT_VERSION, expires: 10 ** 12 }),
    JSON.stringify({ k02: "SYN-RET-x", version: INSTRUMENT_VERSION, expires: 5000 }),
  ]) {
    store.data.set(PENDING_ENTRY, bad);
    assert.equal(loadPending(store, INSTRUMENT_VERSION, 0), null, bad);
    assert.equal(store.data.size, 0, bad);
  }
  const blocked = { getItem() { throw new Error("blocked"); }, setItem() { throw new Error("full"); }, removeItem() { throw new Error("blocked"); } };
  assert.doesNotThrow(() => savePending(blocked, key, INSTRUMENT_VERSION));
  assert.equal(loadPending(blocked, INSTRUMENT_VERSION), null);
  assert.doesNotThrow(() => clearPending(blocked));
  assert.equal(loadPending(null, INSTRUMENT_VERSION), null);
});

test("the form claims the pending key at confirmation and clears it only at a definitive outcome", () => {
  const form = readFileSync(join(app, "research-prototype", "form.tsx"), "utf8");
  // RV-02 (024-F.24): the K02 comes from claimKey, which reuses a pending key or saves a new one.
  // SC-03 (024-F.28): with the version actually served (S0, or S1 once the opening pins it).
  assert.match(form, /createSubmissionGate<SubmissionRecord>\(\s*\(\) => claimKey\(store, sentVersion\.current, newSubmissionKey\),?\s*\)/);
  assert.match(form, /sentVersion\.current = instrument \?\? S1_INSTRUMENT_VERSION;/);
  assert.match(form, /const pending = loadPending\(store, KNOWN_VERSIONS\);/);
  assert.doesNotMatch(form, /savePending/);
  assert.match(form, /if \(outcome\.status !== "uncertain"\) clearPending\(store\);/);
  assert.match(form, /const store = useMemo\(\(\) => \(live \? tabStore\(\) : null\), \[live\]\);/);
  assert.match(form, /Comprobar mi envío anterior/);
  // The status check clears the key only with `stored`; `not_stored` and starting over keep it.
  const check = form.slice(form.indexOf("async function checkPrevious"), form.indexOf("function send("));
  assert.equal((check.match(/clearPending\(store\)/g) ?? []).length, 1);
  assert.match(check, /if \(outcome\.status === "stored"\) \{\s*clearPending\(store\);/);
  // RV-03: the opening decides through openingPhase, before and whatever the campaign status.
  assert.match(form, /setPhase\(openingPhase\(open, pending !== null\)\);/);
  assert.doesNotMatch(form, /if \(status !== "open"\) \{\s*setPhase\("unavailable"\)/);
  assert.match(form, /if \(canAnswer\) setPhase\("answering"\);/);
});

// RV-02 (024-F.24): a new attempt reuses the pending K02 within its validity, never extending it.
test("claimKey reuses the pending K02 until it expires and only then creates a new one", () => {
  const store = memoryStore();
  let made = 0;
  const fresh = () => { made += 1; return newSubmissionKey(); };
  const first = claimKey(store, INSTRUMENT_VERSION, fresh, 1000);
  assert.equal(made, 1);
  assert.deepEqual(JSON.parse(store.data.get(PENDING_ENTRY)), { k02: first, version: INSTRUMENT_VERSION, expires: 1000 + PENDING_TTL_MS });
  assert.equal(claimKey(store, INSTRUMENT_VERSION, fresh, 1000 + PENDING_TTL_MS - 1), first);
  assert.equal(made, 1, "no new key while the pending one is valid");
  assert.equal(JSON.parse(store.data.get(PENDING_ENTRY)).expires, 1000 + PENDING_TTL_MS, "validity not extended");
  const second = claimKey(store, INSTRUMENT_VERSION, fresh, 1000 + PENDING_TTL_MS);
  assert.notEqual(second, first, "expired: a new key");
  clearPending(store);
  assert.notEqual(claimKey(store, INSTRUMENT_VERSION, fresh, 5000), second, "cleared: a new key");
  assert.equal(claimKey(null, INSTRUMENT_VERSION, () => "SYN-K02-" + "c3".repeat(16)), "SYN-K02-" + "c3".repeat(16));
});

// RV-02: not_stored while the first attempt is still in flight; that attempt is stored later, and
// the new attempt with the same K02 gets the same code instead of a second response.
test("after not_stored, answering again reuses the K02 and a late admission is not duplicated", async () => {
  const store = memoryStore();
  const key = claimKey(store, INSTRUMENT_VERSION, newSubmissionKey);
  const { fetcher, calls } = fake([
    { body: { result: "not_stored" } },
    { body: { result: "duplicate", withdrawal_code: CODE } },
  ]);
  const service = createResearchService(fetcher, noWait);
  assert.deepEqual(await service.status(key), { status: "not_stored" });
  assert.equal(loadPending(store, INSTRUMENT_VERSION)?.k02, key, "not_stored keeps the key");
  const again = { ...record(), K02: claimKey(store, INSTRUMENT_VERSION, newSubmissionKey) };
  assert.deepEqual(await service.submit(again), { status: "admitted", duplicate: true, code: CODE });
  assert.equal(calls[1].body.submission_key, key);
});

// SC-03 (024-F.28): a paused S1 campaign does not say its variant at the opening; the pending S1
// key must survive the opening so that it can still be checked (RV-03 in S1).
test("a pending S1 key survives the opening of a paused campaign", () => {
  const store = memoryStore();
  const key = claimKey(store, S1_INSTRUMENT_VERSION, newSubmissionKey, 1000);
  const known = [INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION];
  const pending = loadPending(store, known, 2000);
  assert.deepEqual(pending, { k02: key, version: S1_INSTRUMENT_VERSION, expires: 1000 + PENDING_TTL_MS });
  assert.equal(openingPhase(false, pending !== null), "pending");
  assert.equal(claimKey(store, S1_INSTRUMENT_VERSION, newSubmissionKey, 3000), key, "same K02 when answering again");
  assert.equal(loadPending(store, ["SYN-INSTR-S0-v9.9"], 2000), null, "an unknown version is still dropped");
  assert.equal(store.data.size, 0);
});

// RV-03 (024-F.24): a pending key is checked even if the campaign is paused or closed.
test("the opening offers the pending check whatever the campaign status", () => {
  assert.equal(openingPhase(true, true), "pending");
  assert.equal(openingPhase(false, true), "pending");
  assert.equal(openingPhase(true, false), "answering");
  assert.equal(openingPhase(false, false), "unavailable");
});
// ---- 024-F.30: remediation of the integral audit 024-F.29 (synthetic data only) ----

const KNOWN = [INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION];

// T-F29-01 (F29-A01): the 500th admission closes the campaign; its confirmation is lost and the
// retry with the same K02 gets closed_limit. The status of that K02 recovers the response.
test("T-F29-01: a lost confirmation of the 500th admission is recovered with its code", async () => {
  const store = memoryStore();
  const row = { ...record(), K02: claimKey(store, INSTRUMENT_VERSION, newSubmissionKey) };
  const { fetcher, calls } = fake([
    { status: 503, body: {} },
    { body: { result: "closed_limit" } },
    { body: { result: "stored", withdrawal_code: CODE } },
  ]);
  const service = createResearchService(fetcher, noWait);
  assert.deepEqual(await service.submit(row), { status: "uncertain" });
  assert.equal(loadPending(store, KNOWN)?.k02, row.K02, "uncertain keeps the key");
  assert.deepEqual(await service.submit(row), { status: "admitted", duplicate: true, code: CODE });
  assert.equal(calls[2].url, "/api/v1/research/s0/submissions/status");
  assert.deepEqual(calls[2].body, { submission_key: row.K02 });
});

// T-F29-02 (F29-A01, 024-F.32): the same after a pause or a deadline; only stored resolves the
// outcome. not_stored, a failed check or no connection stay uncertain (the form keeps the K02).
test("T-F29-02: a lost confirmation followed by a pause or a deadline is not reported as rejected", async () => {
  for (const refusal of ["paused", "deadline", "closed_deadline", "closed_early", "limit"]) {
    const row = record();
    const cases = [
      [{ body: { result: "stored", withdrawal_code: null } }, { status: "admitted", duplicate: true, code: null }],
      [{ body: { result: "not_stored" } }, { status: "uncertain" }],
      [{ status: 503, body: {} }, { status: "uncertain" }],
      [new Error("offline"), { status: "uncertain" }],
    ];
    for (const [status, expected] of cases) {
      const { fetcher, calls, pending } = fake([{ body: { result: refusal } }, status]);
      assert.deepEqual(await createResearchService(fetcher, noWait).submit(row), expected, refusal);
      assert.equal(pending(), 0);
      assert.equal(calls[1].body.submission_key, row.K02);
    }
  }
  // Refusals decided before any K02 check are still rejections without a status query.
  for (const refusal of ["invalid", "consent_missing", "not_open"]) {
    const { fetcher, calls } = fake([{ body: { result: refusal } }]);
    assert.deepEqual(await createResearchService(fetcher, noWait).submit(record()), { status: "rejected" });
    assert.equal(calls.length, 1);
  }
});

// T-F29-03 (F29-A02): the K02 held by an open tab expires at 30 minutes without a reload; the
// check right before use drops the stored entry and the copy in memory.
test("T-F29-03: the pending K02 expires without reloading the tab", () => {
  const store = memoryStore();
  const key = claimKey(store, INSTRUMENT_VERSION, newSubmissionKey, 1000);
  const end = 1000 + PENDING_TTL_MS;
  assert.equal(untilExpiry(store, KNOWN, end - 1), 1, "the timer is set to the expiry");
  assert.equal(revalidate(store, key, KNOWN, true, end - 1), "keep");
  assert.equal(revalidate(store, key, KNOWN, true, end), "expired", "awaiting its result: discarded");
  assert.equal(store.data.size, 0, "the stored entry is deleted");
  assert.equal(untilExpiry(store, KNOWN, end), null);
  assert.equal(revalidate(store, key, KNOWN, false, end), "forget", "while answering: only forgotten");
  // Another key in the tab (after a restart) is not the one in memory.
  const other = claimKey(store, INSTRUMENT_VERSION, newSubmissionKey, end);
  assert.notEqual(other, key);
  assert.equal(revalidate(store, key, KNOWN, true, end + 1), "expired");
  assert.equal(revalidate(store, null, KNOWN, true, end + 1), "keep", "no key in use");
  assert.equal(revalidate(null, key, KNOWN, true, end + 1), "keep", "no storage: RL-07 retry only");
});

// T-F29-04 (F29-A02): after recovering a pending submission and starting over, a voluntary
// ending deletes the pending K02.
test("T-F29-04: a voluntary exit after recovering a pending submission deletes the K02", () => {
  for (const end of [(s) => exit(s), (s) => answerConsent(s, "decline")]) {
    const store = memoryStore();
    const key = claimKey(store, INSTRUMENT_VERSION, newSubmissionKey);
    const pending = loadPending(store, KNOWN);
    assert.equal(openingPhase(true, pending !== null), "pending");
    // «Empezar de nuevo» keeps the key (RV-02); the participant then leaves without sending.
    assert.equal(claimKey(store, INSTRUMENT_VERSION, newSubmissionKey), key);
    const next = end(initialState);
    assert.notEqual(next.ending, null);
    assert.equal(releaseOnEnding(store, next.ending), true);
    assert.equal(store.data.size, 0);
    assert.equal(loadPending(store, KNOWN), null);
  }
  const store = memoryStore();
  claimKey(store, INSTRUMENT_VERSION, newSubmissionKey);
  assert.equal(releaseOnEnding(store, answerConsent(initialState, "accept").ending), false);
  assert.equal(store.data.size, 1, "answering keeps it");
});

// T-F29-06 (F29-M03): an opening with an unknown instrument or consent fails closed.
test("T-F29-06: an opening with an unknown instrument or consent is unavailable", async () => {
  const cases = [
    [OPEN_S0, { status: "open" }],
    [{ ...OPEN_S0, instrument_version: "SYN-INSTR-S0-v9.9" }, { status: "unavailable" }],
    [{ ...OPEN_S0, instrument_version: undefined }, { status: "unavailable" }],
    [{ ...OPEN_S0, consent_version: "SYN-CONSENT-S0-v9.9" }, { status: "unavailable" }],
    [{ ...OPEN_S0, consent_version: undefined }, { status: "unavailable" }],
    [{ ...OPEN_S0, instrument_version: S1_INSTRUMENT_VERSION, consent_version: "SYN-CONSENT-x",
      selector: { code: "SYN-UED-SEL-1.0.0", fingerprint: "0".repeat(64) } }, { status: "unavailable" }],
  ];
  for (const [body, expected] of cases) {
    const { fetcher } = fake([{ body }]);
    assert.deepEqual(await createResearchService(fetcher).open(), expected, JSON.stringify(body));
  }
});

// 024-F.32 (F29-A01): pause, negative check, resumption and late admission. The first attempt is
// still in flight when the campaign pauses; the retry gets paused and the check not_stored. The
// K02 must survive (same key, same expiry) so that, once the campaign resumes and the first
// attempt is stored, the next retry gets duplicate with its code instead of a second response.
test("024-F.32: pause, not_stored, resumption and late admission keep a single response", async () => {
  const store = memoryStore();
  const key = claimKey(store, INSTRUMENT_VERSION, newSubmissionKey, 1000);
  const saved = store.data.get(PENDING_ENTRY);
  const row = { ...record(), K02: key };
  const { fetcher, calls, pending } = fake([
    { status: 503, body: {} }, // first attempt: confirmation lost, admission still in flight
    { body: { result: "paused" } }, // retry while the campaign is paused
    { body: { result: "not_stored" } }, // the first attempt has not been stored yet
    { body: { result: "duplicate", withdrawal_code: CODE } }, // resumed; first attempt stored
  ]);
  const service = createResearchService(fetcher, noWait);
  assert.deepEqual(await service.submit(row), { status: "uncertain" });
  assert.deepEqual(await service.submit(row), { status: "uncertain" }, "not_stored is not a rejection");
  assert.equal(store.data.get(PENDING_ENTRY), saved, "same K02, expiry not extended");
  assert.equal(revalidate(store, key, KNOWN, true, 2000), "keep");
  const again = { ...row, K02: claimKey(store, INSTRUMENT_VERSION, newSubmissionKey, 2000) };
  assert.equal(again.K02, key);
  assert.equal(store.data.get(PENDING_ENTRY), saved);
  assert.deepEqual(await service.submit(again), { status: "admitted", duplicate: true, code: CODE });
  assert.equal(pending(), 0);
  assert.deepEqual(calls.map((c) => c.url.split("/s0/")[1]), ["submissions", "submissions", "submissions/status", "submissions"]);
  assert.equal(new Set(calls.map((c) => c.body.submission_key)).size, 1, "a single K02 throughout");
});
// 041 (ADR-0033, propuesto): el gemelo de verificación del perfil real solo se presenta con su propio
// consentimiento, sigue el recorrido de S1 v0.4 y envía la versión y el consentimiento servidos.
test("a real twin opens only with its own consent and is sent with it", async () => {
  const selector = { code: "H11-UED-SEL-1.0.0", fingerprint: "a".repeat(64) };
  const twin = { status: "open", instrument_version: REAL_CHECK_INSTRUMENT_VERSION, selector };
  const cases = [
    [{ ...twin, consent_version: REAL_CHECK_CONSENT_VERSION },
     { status: "open", selector, instrument: REAL_CHECK_INSTRUMENT_VERSION }],
    [{ ...twin, consent_version: CONSENT_VERSION }, { status: "unavailable" }],
    [{ ...twin, instrument_version: S1_V04_INSTRUMENT_VERSION, consent_version: REAL_CHECK_CONSENT_VERSION }, { status: "unavailable" }],
    [{ ...OPEN_S0, consent_version: REAL_CHECK_CONSENT_VERSION }, { status: "unavailable" }],
    [{ ...twin, instrument_version: "THM-CHECK-INSTR-S1-v9.9", consent_version: REAL_CHECK_CONSENT_VERSION }, { status: "unavailable" }],
  ];
  for (const [body, expected] of cases) {
    const { fetcher } = fake([{ body }]);
    assert.deepEqual(await createResearchService(fetcher).open(), expected, JSON.stringify(body));
  }
  let s = answerConsent(initialState, "accept");
  s = answerF1(s, "yes");
  s = answerF2(s, "yes");
  const row = buildRecord(requestSubmit(s), newSubmissionKey(),
    { version: REAL_CHECK_INSTRUMENT_VERSION, consent: REAL_CHECK_CONSENT_VERSION });
  const sent = envelope(row);
  assert.equal(sent.instrument_version, REAL_CHECK_INSTRUMENT_VERSION);
  assert.equal(sent.consent_version, REAL_CHECK_CONSENT_VERSION);
});