// Ejecutar desde apps/web: node --test tests/research-proxy.test.mjs
// E2-H01 (024-F.22): el proxy debe reenviar cada ruta que usa el cliente del formulario, y ninguna
// otra ruta de investigación. Prueba de comportamiento sobre el manejador real, con `fetch` sustituido.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { DELETE, GET, PATCH, POST, PUT } from "../app/api/v1/[...segments]/route.ts";

const app = join(dirname(fileURLToPath(import.meta.url)), "..", "app");

/** Llama al manejador como lo haría Next y devuelve el estado y lo que llegó a la API. */
async function call(handler, method, path, headers = {}) {
  const forwarded = [];
  const original = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    forwarded.push({ url, method: init.method, headers: Object.fromEntries(init.headers) });
    return new Response("{}", { status: 200, headers: { "content-type": "application/json", "set-cookie": "s=1" } });
  };
  try {
    const request = new Request(`http://127.0.0.1:13250/api/v1/${path}`, {
      method, headers: { "content-type": "application/json", origin: "http://127.0.0.1:13250", ...headers },
      body: method === "GET" || method === "DELETE" ? undefined : "{}",
    });
    const response = await handler(request, { params: Promise.resolve({ segments: path.split("/") }) });
    return { status: response.status, forwarded, setCookie: response.headers.get("set-cookie") };
  } finally {
    globalThis.fetch = original;
  }
}

/** Rutas que usa el cliente del formulario, leídas de su código. */
function clientPaths() {
  const source = readFileSync(join(app, "research-prototype", "research-service.ts"), "utf8");
  const base = /const BASE = "\/api\/v1\/(research\/s0)";/.exec(source)?.[1];
  assert.ok(base, "el cliente declara su prefijo");
  const paths = [...source.matchAll(/send\("([a-z/]+)"/g)].map((m) => `${base}/${m[1]}`);
  assert.ok(paths.length >= 5);
  return [...new Set(paths)];
}

test("E2-H01: el proxy reenvía por POST cada ruta del cliente del formulario, también el estado", async () => {
  const paths = clientPaths();
  assert.ok(paths.includes("research/s0/submissions/status"), "el cliente usa la consulta de estado");
  for (const path of paths) {
    const { status, forwarded, setCookie } = await call(POST, "POST", path, { cookie: "sesion=x", "x-csrf-token": "t" });
    assert.equal(status, 200, path);
    assert.equal(forwarded.length, 1, path);
    assert.equal(forwarded[0].url, `http://api:8000/v1/${path}`);
    // Canal anónimo: sin cookie ni token en ningún sentido.
    assert.deepEqual(Object.keys(forwarded[0].headers).sort(), ["content-type", "origin"], path);
    assert.equal(setCookie, null, path);
  }
});

test("E2-H01: la corrección no abre otras rutas ni otros métodos de investigación", async () => {
  const handlers = { GET, PATCH, PUT, DELETE };
  for (const path of clientPaths()) {
    for (const [method, handler] of Object.entries(handlers)) {
      const { status, forwarded } = await call(handler, method, path);
      assert.equal(status, 404, `${method} ${path}`);
      assert.equal(forwarded.length, 0, `${method} ${path}`);
    }
  }
  for (const path of [
    "research/s0/withdrawals/status", "research/s0/submissions/status/x", "research/s0/status",
    "research/s0/submissions/x", "research/s1/submissions/status", "research/s0/opening/status",
  ]) {
    const { status, forwarded } = await call(POST, "POST", path);
    assert.equal(status, 404, path);
    assert.equal(forwarded.length, 0, path);
  }
});
