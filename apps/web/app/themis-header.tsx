import Image from "next/image";
import Link from "next/link";
import styles from "./themis-theme.module.css";

/** Logotipo 8-bit aportado por el responsable (balanza azul y texto pixelado blanco). */
export const LOGO_SRC = "/brand/themis-logo-8bit.png";
export const LOGO_WIDTH = 1200;
export const LOGO_HEIGHT = 207;

export function ThemisLogo({ className, priority }: { className?: string; priority?: boolean }) {
  return (
    <Image src={LOGO_SRC} width={LOGO_WIDTH} height={LOGO_HEIGHT} alt="THEMIS" unoptimized
      priority={priority} className={className} />
  );
}

/** 051/052: navegación pública común a las cinco secciones del sitio. */
export type Section = "inicio" | "investigacion" | "directorio" | "observatorio" | "fuentes";
export const SECTIONS: readonly { id: Section; href: string; label: string }[] = [
  { id: "inicio", href: "/", label: "Inicio" },
  { id: "investigacion", href: "/research", label: "Investigación" },
  { id: "directorio", href: "/directorio", label: "Directorio" },
  { id: "observatorio", href: "/observatorio", label: "Observatorio" },
  { id: "fuentes", href: "/fuentes", label: "Fuentes" },
];

/**
 * Cabecera común. Con `section`, muestra la navegación pública y marca la sección actual (`null`:
 * ninguna, como en /fuentes); sin ella
 * (módulos internos locales), solo el logotipo y el contexto.
 */
export function ThemisHeader({ context, brand = true, section }: { context: string; brand?: boolean; section?: Section | null }) {
  return (
    <header className={styles.header}>
      <div className={styles.headerInner}>
        {brand
          ? <Link href="/" prefetch={false} className={styles.brand}><ThemisLogo className={styles.logo} /></Link>
          : <span />}
        {section !== undefined ? (
          <nav aria-label="Secciones de THEMIS" className={styles.siteNav}>
            {SECTIONS.map((s) => (
              <Link key={s.id} href={s.href} prefetch={false} className={styles.siteLink}
                aria-current={s.id === section ? "page" : undefined}>{s.label}</Link>
            ))}
          </nav>
        ) : <span className={styles.context}>{context}</span>}
      </div>
    </header>
  );
}
