// 032: perfil público del piloto. Ejecutar desde apps/web: node --test tests/public-profile.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { isInternalPath, isPublicPilot } from "../lib/public-profile.ts";

const read = (...parts) => readFileSync(new URL(`../${parts.join("/")}`, import.meta.url), "utf8");

test("el perfil público solo se activa con THEMIS_PUBLIC_PROFILE=pilot", () => {
  assert.equal(isPublicPilot({ THEMIS_PUBLIC_PROFILE: "pilot" }), true);
  for (const value of [undefined, "", "PILOT", "dev", "demo"]) assert.equal(isPublicPilot({ THEMIS_PUBLIC_PROFILE: value }), false);
});

test("los módulos internos quedan fuera; la portada, el cuestionario, el retiro y su API, no", () => {
  for (const path of ["/access", "/directory", "/directory/SYN-ORG-1", "/workspace", "/workspace/cases/1",
    "/research-prototype", "/api/v1/health", "/api/v1/auth/login", "/api/v1"]) {
    assert.equal(isInternalPath(path), true, path);
  }
  for (const path of ["/", "/research", "/research/retiro", "/api/v1/research/s0/submissions",
    "/research-catalog/SYN-MAP-DPA2026.json", "/research-selector-h11/x.json", "/_next/static/x.js",
    "/brand/themis-logo-8bit.png", "/accessibility", "/directory-x"]) {
    assert.equal(isInternalPath(path), false, path);
  }
});

test("la web aplica el perfil antes de la CSP, y la portada solo enlaza módulos internos fuera de él", () => {
  const proxy = read("proxy.ts");
  assert.ok(proxy.indexOf("isPublicPilot(process.env) && isInternalPath") < proxy.indexOf("isResearchPage(request"));
  const home = read("app", "page.tsx");
  assert.match(home, /export const dynamic = "force-dynamic"/);
  assert.match(home, /\{!pilot && \(/);
  for (const href of ["/research-prototype", "/access", "/directory"]) {
    assert.ok(home.indexOf(`href: "${href}"`) > -1 && home.indexOf("const INTERNAL") < home.indexOf(`href: "${href}"`), href);
  }
  assert.doesNotMatch(home, /S0|R1 activ|eslogan/i);
});

test("el despliegue del piloto activa el perfil y Caddy sirve la portada exacta", () => {
  // 033: con el perfil, /api/v1/health da 404; la salud de la web se comprueba con la portada.
  for (const file of [["..", "..", "deploy", "pilot-s1", "compose.caddy.yaml"], ["..", "..", "scripts", "research", "compose.public-local.yaml"]]) {
    const text = read(...file);
    assert.match(text, /THEMIS_PUBLIC_PROFILE: pilot/, file.join("/"));
    assert.match(text, /get\('http:\/\/127\.0\.0\.1:3000\/',/, file.join("/"));
  }
  const caddy = read("..", "..", "deploy", "pilot-s1", "Caddyfile").split("\n").filter((l) => !l.trim().startsWith("#")).join("\n");
  assert.match(caddy, /^\s*path \/(\s|$)/m);
  assert.match(caddy, /\/icon\.svg/);
  assert.doesNotMatch(caddy, /redir \//);
  assert.doesNotMatch(caddy, /\/access|\/directory|\/workspace|\/research-prototype/);
});

test("046: el aviso de fuentes es público y enlazado, y Caddy reescribe solo el origen exacto", () => {
  assert.equal(isInternalPath("/fuentes"), false);
  const caddy = read("..", "..", "deploy", "pilot-s1", "Caddyfile").split("\n").filter((l) => !l.trim().startsWith("#")).join("\n");
  assert.match(caddy, /^\s*path \/fuentes$/m);
  // PB-08: an exact header matcher, never a regular expression built from the domain.
  assert.match(caddy, /@same_origin header Origin https:\/\/\{\$THEMIS_DEMO_DOMAIN\}\n/);
  assert.match(caddy, /request_header @same_origin Origin http:\/\/127\.0\.0\.1:\{\$THEMIS_WEB_PORT\}/);
  assert.doesNotMatch(caddy, /header_up Origin/);
  for (const page of [["app", "page.tsx"], ["app", "research", "page.tsx"], ["app", "research", "retiro", "page.tsx"]]) {
    assert.match(read(...page), /href="\/fuentes"/, page.join("/"));
  }
  const sources = read("app", "fuentes", "page.tsx");
  for (const text of ["Servicio de Rentas Internas", "PM-08-2022-V01", "CC BY 4.0", "puede contener el nombre", "pendientes de confirmación con el INEC", "no respaldan", "Ing. Jorge Andrés Urgilés", "Descargado el 25 de diciembre de 2026"]) {
    assert.ok(sources.includes(text), text);
  }
});
