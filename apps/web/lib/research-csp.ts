// Política de seguridad de contenidos de las páginas científicas (024-F.1 E0.3; R-H6-4, CP-17).
// Solo recursos propios: sin scripts, estilos, fuentes, imágenes ni conexiones de terceros, y
// sin marcos. Los scripts de Next.js llevan un nonce por petición ('strict-dynamic'). Los
// atributos `style` siguen permitidos (`style-src-attr`) porque el texto pixelado y la barra de
// progreso usan propiedades CSS en línea; no pueden ejecutar código. R0/S0, solo sintético.
// `upgrade-insecure-requests` y HSTS se dejan para el despliegue con HTTPS (D-29), porque el
// perfil local funciona con http://127.0.0.1.

/**
 * Páginas del canal A (/research y /research/retiro) y, desde 027, el prototipo /research-prototype,
 * que se despliega en público como demostración. Las tres son dinámicas, así que Next.js aplica el
 * nonce.
 */
export function isResearchPage(pathname: string): boolean {
  return pathname === "/research" || pathname.startsWith("/research/") || pathname === "/research-prototype";
}

/**
 * 051: la misma política se aplica a las demás páginas públicas dinámicas: la portada, el
 * observatorio y el directorio. /fuentes es estática (sin nonce) y no la necesita.
 */
export function usesNonceCsp(pathname: string): boolean {
  return isResearchPage(pathname) || pathname === "/" || pathname === "/observatorio" || pathname === "/directorio";
}

/** Nonce de 128 bits en base64, nuevo en cada petición. */
export function newNonce(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  return btoa(String.fromCharCode(...bytes));
}

export function researchCsp(nonce: string, development = false): string {
  if (!/^[A-Za-z0-9+/]{22}==$/.test(nonce)) throw new Error("nonce inválido");
  const script = ["'self'", `'nonce-${nonce}'`, "'strict-dynamic'"];
  const connect = ["'self'"];
  // Solo `next dev`: React necesita eval para depurar y el recargador usa un WebSocket propio.
  if (development) {
    script.push("'unsafe-eval'");
    connect.push("ws:");
  }
  return [
    "default-src 'self'",
    `script-src ${script.join(" ")}`,
    `style-src 'self' 'nonce-${nonce}'`,
    "style-src-attr 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self'",
    `connect-src ${connect.join(" ")}`,
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'none'",
    "frame-src 'none'",
    "worker-src 'none'",
    "manifest-src 'self'",
  ].join("; ");
}
