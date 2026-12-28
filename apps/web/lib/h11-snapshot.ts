// Modo H11 (ADR-0029, Propuesto; HER-11): ubicación de la instantánea local del buscador.
//
// Deshabilitado por omisión. Solo responde si el servidor se arrancó con THEMIS_H11_ACT y
// THEMIS_H11_SNAPSHOT_DIR, la petición llega por la interfaz de bucle local y el código es el de
// una instantánea H11. La carpeta debe estar fuera del repositorio: la instantánea nunca se copia
// en `public/` ni se versiona. Sin E/S aquí: la ruta lee el archivo.

import { dirname, isAbsolute, join, relative, resolve } from "node:path";

export const H11_SNAPSHOT_CODE = /^H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$/;
const ACT = /^[A-Z0-9][A-Z0-9.-]{1,31}$/;
const LOOPBACK_HOST = /^(?:127\.0\.0\.1|localhost):[0-9]{2,5}$/;

/** Variables: THEMIS_H11_ACT, THEMIS_H11_SNAPSHOT_DIR, THEMIS_H11_SELECTOR_PIN y THEMIS_H11_PUBLICATION_ACT. */
export type H11Environment = Readonly<Record<string, string | undefined>>;

/**
 * Copia de trabajo: el primer ascendiente de `cwd` con AGENTS.md; si no hay (imagen de
 * contenedor), el propio `cwd`, de modo que la instantánea tampoco pueda estar en el código.
 */
export function repositoryRoot(cwd: string, hasAgents: (dir: string) => boolean): string {
  for (let dir = resolve(cwd); ; dir = dirname(dir)) {
    if (hasAgents(dir)) return dir;
    if (dirname(dir) === dir) return resolve(cwd);
  }
}

/**
 * Ruta absoluta del archivo, o `null` si el modo H11 no está habilitado para esta petición.
 *
 * ADR-0030 (028): detrás del proxy público el `Host` llega reescrito a `127.0.0.1`, así que el
 * bucle local no basta. El proxy marca cada petición pública (`X-Themis-Public: 1`; un cliente no
 * puede quitarla) y entonces solo se sirve con el acta de publicación `THEMIS_H11_PUBLICATION_ACT`,
 * que no se define mientras la publicación del catálogo no esté autorizada.
 */
export function h11SnapshotFile(
  env: H11Environment, code: string, host: string | null, repository: string, viaPublicProxy = false,
): string | null {
  const act = env.THEMIS_H11_ACT;
  const dir = env.THEMIS_H11_SNAPSHOT_DIR;
  if (!act || !ACT.test(act) || !dir || !isAbsolute(dir)) return null;
  if (!host || !LOOPBACK_HOST.test(host) || !H11_SNAPSHOT_CODE.test(code)) return null;
  if (viaPublicProxy && !ACT.test(env.THEMIS_H11_PUBLICATION_ACT ?? "")) return null;
  const folder = resolve(dir);
  const fromRepository = relative(resolve(repository), folder);
  if (!fromRepository.startsWith("..") && !isAbsolute(fromRepository)) return null;
  return join(folder, `${code}.json`);
}

/**
 * 050: la página indica al navegador que el catálogo H11 puede descargarse desde el dominio público
 * solo si el servidor tiene el acta de publicación. Es una indicación, no un permiso: la ruta del
 * catálogo vuelve a exigir el acta a cada petición pública (h11SnapshotFile).
 */
export function h11Published(env: H11Environment): boolean {
  return ACT.test(env.THEMIS_H11_ACT ?? "") && ACT.test(env.THEMIS_H11_PUBLICATION_ACT ?? "");
}

/** Pin H11 de la página: «CÓDIGO:HUELLA» en THEMIS_H11_SELECTOR_PIN, solo con el acta. */
export function h11Pin(env: H11Environment): { code: string; fingerprint: string } | null {
  if (!env.THEMIS_H11_ACT || !ACT.test(env.THEMIS_H11_ACT)) return null;
  const [code, fingerprint, ...rest] = (env.THEMIS_H11_SELECTOR_PIN ?? "").split(":");
  if (rest.length || !code || !H11_SNAPSHOT_CODE.test(code) || !/^[0-9a-f]{64}$/.test(fingerprint ?? "")) {
    return null;
  }
  return { code, fingerprint: fingerprint as string };
}

/**
 * 029 (ADR-0031): el catálogo DPA 2026 de S1 v0.2 está en la misma carpeta de custodia que la
 * instantánea H11 (las condiciones de reutilización del INEC no están confirmadas, así que nunca se
 * versiona). Ruta absoluta del archivo, o `null` sin el acta, sin la carpeta o si estuviera en el
 * repositorio. Lo lee el servidor y lo comprueba por su huella antes de entregarlo al formulario.
 * 030: también el catálogo CIUO 08 (SYN-CAT-CIUO08) y el mapa de píxeles (SYN-MAP-DPA2026).
 */
export function dpaCatalogFile(env: H11Environment, file: string, repository: string): string | null {
  const act = env.THEMIS_H11_ACT;
  const dir = env.THEMIS_H11_SNAPSHOT_DIR;
  if (!act || !ACT.test(act) || !dir || !isAbsolute(dir) || !/^SYN-(?:CAT|MAP)-[A-Za-z0-9.-]+\.json$/.test(file)) return null;
  const folder = resolve(dir);
  const fromRepository = relative(resolve(repository), folder);
  if (!fromRepository.startsWith("..") && !isAbsolute(fromRepository)) return null;
  return join(folder, file);
}
