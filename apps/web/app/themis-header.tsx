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

export function ThemisHeader({ context, brand = true }: { context: string; brand?: boolean }) {
  return (
    <header className={styles.header}>
      <div className={styles.headerInner}>
        {brand
          ? <Link href="/" prefetch={false} className={styles.brand}><ThemisLogo className={styles.logo} /></Link>
          : <span />}
        <span className={styles.context}>{context}</span>
      </div>
    </header>
  );
}
