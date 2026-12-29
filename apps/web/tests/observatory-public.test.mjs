// 051: observatorio y directorio públicos. Ejecutar desde apps/web: node --test tests/observatory-public.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { sourceStates, evidenceOf } from "../app/observatory/model.ts";
import { acceptsObservatoryBuild as acceptsProfile, isInternalPath } from "../lib/public-profile.ts";
import { usesNonceCsp } from "../lib/research-csp.ts";

const read = (...parts) => readFileSync(new URL(`../${parts.join("/")}`, import.meta.url), "utf8");
const PILOT = { THEMIS_PUBLIC_PROFILE: "pilot" };

test("el perfil público solo acepta la construcción pública; el local acepta cualquiera", () => {
  assert.equal(acceptsProfile("public", PILOT), true);
  for (const p of [undefined, "", "local", "PUBLIC"]) assert.equal(acceptsProfile(p, PILOT), false, String(p));
  assert.equal(acceptsProfile(undefined, {}), true);
});

test("la página interna /observatory sigue oculta; las páginas y datos públicos, no", () => {
  for (const p of ["/observatory", "/ranking-prototype", "/directory"]) assert.equal(isInternalPath(p), true, p);
  for (const p of ["/observatorio", "/directorio", "/observatory/data/panorama.json", "/observatory/companies",
    "/observatory/companies/R0990000004001", "/observatory/territory/SYN-MAP-DPA2026.json"]) {
    assert.equal(isInternalPath(p), false, p);
  }
});

test("la portada, el observatorio y el directorio llevan la CSP con nonce; /fuentes no", () => {
  for (const p of ["/", "/observatorio", "/directorio", "/research", "/research/retiro"]) assert.equal(usesNonceCsp(p), true, p);
  for (const p of ["/fuentes", "/observatory/data/panorama.json", "/observatorio-x"]) assert.equal(usesNonceCsp(p), false, p);
});

test("con solo el SRI, la ficha no nombra fuentes no publicadas", () => {
  // RUC con dígito verificador inválido y nombre SYN «SINTÉTICA» (RB-14): no existe.
  const d = { id: "R0990000004001", sri: { ruc: "0990000004001", name: "SYN DELTA SOCIEDAD SINTÉTICA", province: "09", canton: "0901", status: "active", ciiu: "G4711", establishments: 1, open_establishments: 1 } };
  const avail = new Set(["SRI", "REESS", "IESS"]);
  assert.deepEqual(sourceStates(d, avail).map((x) => x.source), ["SRI"]);
  assert.deepEqual(sourceStates(d).map((x) => x.source), ["SRI", "SCVS", "SUIOS"]);
  const ev = evidenceOf(d, { scvsYear: null, sriVersion: "2026-11", employeesWarning: null, validation: {}, available: avail });
  assert.doesNotMatch(ev.map((e) => e.detail).join(" "), /SCVS|SUIOS/);
});

test("las páginas públicas usan el componente con publicSite y el directorio no se indexa", () => {
  const obs = read("app", "observatorio", "page.tsx");
  const dir = read("app", "directorio", "page.tsx");
  for (const page of [obs, dir]) assert.match(page, /publicSite/);
  assert.match(dir, /index: false/);
  const home = read("app", "page.tsx");
  const explore = home.slice(home.indexOf("const EXPLORE"), home.indexOf("const ESSENTIALS"));
  for (const href of ["/directorio", "/observatorio"]) assert.match(explore, new RegExp(`href: "${href}"`));
  assert.ok(home.indexOf("EXPLORE.map") < home.indexOf("{!pilot && ("), "los datos abiertos se enlazan también en el piloto");
});

test("el despliegue monta la construcción pública en solo lectura y Caddy enruta sus datos", () => {
  const compose = read("..", "..", "deploy", "pilot-s1", "compose.caddy.yaml");
  assert.match(compose, /THEMIS_OBSERVATORY_DATA_DIR: \/observatory/);
  assert.match(compose, /:\/observatory:ro/);
  const caddy = read("..", "..", "deploy", "pilot-s1", "Caddyfile");
  assert.match(caddy, /path \/observatorio \/directorio \/observatory\/companies \/observatory\/companies\/\* \/observatory\/data\/\* \/observatory\/territory\/\*/);
  assert.doesNotMatch(caddy, /path [^\n]*\/observatory(\s|$)/);
  const up = read("..", "..", "deploy", "pilot-s1", "up.sh");
  assert.match(up, /"profile": \*"public"/);
});

test("los nombres territoriales conservan el artículo inicial", async () => {
  const { titleCase } = await import("../app/observatory/model.ts");
  assert.equal(titleCase("EL ORO"), "El Oro");
  assert.equal(titleCase("LOS RÍOS"), "Los Ríos");
  assert.equal(titleCase("LA LIBERTAD"), "La Libertad");
  assert.equal(titleCase("SANTO DOMINGO DE LOS TSÁCHILAS"), "Santo Domingo de los Tsáchilas");
  assert.equal(titleCase("DISTRITO METROPOLITANO DE QUITO"), "Distrito Metropolitano de Quito");
  assert.equal(titleCase("SAN JACINTO DE YAGUACHI"), "San Jacinto de Yaguachi");
  assert.equal(titleCase("PUEBLO VIEJO (EL ORO)"), "Pueblo Viejo (El Oro)");
});
