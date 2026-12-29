// 032: perfil público del piloto. Con THEMIS_PUBLIC_PROFILE=pilot (solo en deploy/pilot-s1), la
// web sirve únicamente la portada, el cuestionario, el retiro y sus recursos; los módulos internos
// (demostración, acceso y expedientes DIKE, directorio sintético, otras rutas de la API) responden
// 404 y la portada no los enlaza. Sin la variable (DEV, DEMO, pruebas desechables) no cambia nada.
// Caddy aplica además su propia lista de rutas públicas (defensa en profundidad).

type Env = Readonly<Record<string, string | undefined>>;

export function isPublicPilot(env: Env): boolean {
  return env.THEMIS_PUBLIC_PROFILE === "pilot";
}

/** Prefijos de los módulos internos, que el perfil público no expone. */
// 038: el explorador experimental de clasificación (/ranking-prototype) nunca se expone en público.
export const INTERNAL_PREFIXES = ["/access", "/directory", "/workspace", "/research-prototype", "/ranking-prototype", "/observatory", "/api/v1"] as const;

/** La API del formulario es pública; el resto de la API, no. */
const PUBLIC_API_PREFIX = "/api/v1/research/";

export function isInternalPath(pathname: string): boolean {
  if (pathname.startsWith(PUBLIC_API_PREFIX)) return false;
  return INTERNAL_PREFIXES.some((p) => pathname === p || pathname.startsWith(`${p}/`));
}
