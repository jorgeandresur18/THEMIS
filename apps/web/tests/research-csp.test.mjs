// 024-F.1 E0.3 (R0/S0, solo sintético): CSP de las páginas científicas y región viva persistente.
// Ejecutar desde apps/web: node --test tests/research-csp.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { isResearchPage, newNonce, researchCsp } from "../lib/research-csp.ts";
import { announcement } from "../app/research-prototype/announcement.ts";

const web = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const read = (...parts) => readFileSync(join(web, ...parts), "utf8");

function directives(policy) {
  return new Map(policy.split("; ").map((d) => {
    const [name, ...values] = d.split(" ");
    return [name, values];
  }));
}

test("the policy applies to the channel A pages and the public prototype only", () => {
  for (const path of ["/research", "/research/retiro", "/research-prototype"]) assert.equal(isResearchPage(path), true, path);
  for (const path of ["/", "/researcher", "/research-prototype-x", "/research-selector/SYN-UED-SEL-1.0.0.json", "/workspace", "/api/v1/research/s0/opening"]) {
    assert.equal(isResearchPage(path), false, path);
  }
});

test("nonces are fresh 128-bit base64 values", () => {
  const nonces = new Set(Array.from({ length: 200 }, newNonce));
  assert.equal(nonces.size, 200);
  for (const nonce of nonces) assert.match(nonce, /^[A-Za-z0-9+/]{22}==$/);
  assert.throws(() => researchCsp("x' 'unsafe-inline"));
});

test("only own resources: no third parties, frames, plugins or inline scripts", () => {
  const nonce = newNonce();
  const csp = directives(researchCsp(nonce));
  assert.deepEqual(csp.get("default-src"), ["'self'"]);
  assert.deepEqual(csp.get("script-src"), ["'self'", `'nonce-${nonce}'`, "'strict-dynamic'"]);
  assert.deepEqual(csp.get("style-src"), ["'self'", `'nonce-${nonce}'`]);
  assert.deepEqual(csp.get("connect-src"), ["'self'"]);
  for (const name of ["object-src", "base-uri", "frame-ancestors", "frame-src", "worker-src"]) {
    assert.deepEqual(csp.get(name), ["'none'"], name);
  }
  const policy = researchCsp(nonce);
  assert.doesNotMatch(policy, /https?:|\*|'unsafe-eval'|script-src[^;]*'unsafe-inline'/);
  // Inline style attributes only (pixel text, progress bar); they cannot run code.
  assert.deepEqual(csp.get("style-src-attr"), ["'unsafe-inline'"]);
});

test("development adds only eval and the local reload socket", () => {
  const csp = directives(researchCsp(newNonce(), true));
  assert.ok(csp.get("script-src").includes("'unsafe-eval'"));
  assert.deepEqual(csp.get("connect-src"), ["'self'", "ws:"]);
});

test("the proxy sends the policy on the request (for the nonce) and on the response", () => {
  const proxy = read("proxy.ts");
  assert.match(proxy, /isResearchPage\(request\.nextUrl\.pathname\)/);
  assert.match(proxy, /headers\.set\("Content-Security-Policy", csp\)/);
  assert.match(proxy, /response\.headers\.set\("Content-Security-Policy", csp\)/);
  // The origin check still runs first.
  assert.ok(proxy.indexOf("Origen no autorizado") < proxy.indexOf("isResearchPage(request"));
  for (const page of [["app", "research", "page.tsx"], ["app", "research", "retiro", "page.tsx"]]) {
    assert.match(read(...page), /export const dynamic = "force-dynamic"/, page.join("/"));
  }
});

test("the live region is persistent and never reads the withdrawal code aloud", () => {
  const phases = ["opening", "unavailable", "answering", "sending", "admitted", "rejected", "uncertain"];
  for (const phase of phases) {
    for (const code of [false, true]) {
      const text = announcement(phase, { code });
      assert.doesNotMatch(text, /SYN-RET|\[/);
    }
  }
  assert.equal(announcement("answering"), "");
  assert.match(announcement("admitted", { code: true }), /código de retiro se muestra en pantalla/);
  assert.match(announcement("admitted", { duplicate: true }), /mismo envío/);
  assert.match(announcement("uncertain"), /reintentar el mismo envío/);
  const form = read("app", "research-prototype", "form.tsx");
  assert.match(form, /<div className=\{styles\.layout\}>\s*\{\/\*[^]*?\*\/\}\s*<p className=\{styles\.sr\} role="status" aria-live="polite" aria-atomic="true">/);
  assert.equal((form.match(/role="status"/g) ?? []).length, 1);
  const withdrawal = read("app", "research-prototype", "withdrawal-form.tsx");
  assert.match(withdrawal, /<p id="withdrawal-result" role="status" aria-live="polite" aria-atomic="true"/);
  assert.doesNotMatch(withdrawal, /\{outcome && \(/);
});

test("the submission lock is released in finally (O-R3-1)", () => {
  const form = read("app", "research-prototype", "form.tsx");
  assert.match(form, /finally \{\s*gate\.end\(\);\s*\}/);
  assert.doesNotMatch(form, /\.then\(\(outcome\) => \{\s*gate\.end\(\)/);
  const withdrawal = read("app", "research-prototype", "withdrawal-form.tsx");
  assert.match(withdrawal, /finally \{[^}]*inFlight\.current = false;/);
});
