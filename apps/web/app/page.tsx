import type { CSSProperties } from "react";
import Link from "next/link";
import { MenuKeys } from "./menu-keys";
import { ModuleSigils } from "./module-sigils";
import { PixelIcon, PixelText, type PixelIconName } from "./pixel";
import { Splash } from "./splash";
import { ThemisHeader } from "./themis-header";
import { ThemisMark } from "./themis-mark";
import theme from "./themis-theme.module.css";
import styles from "./home.module.css";

const ENTRIES: readonly { href: string; title: string; text: string; icon: PixelIconName; primary?: boolean }[] = [
  {
    href: "/research",
    title: "Cuestionario científico",
    text: "Responda el formulario S0. Solo datos sintéticos, en el entorno de pruebas.",
    icon: "form",
    primary: true,
  },
  {
    href: "/research-prototype",
    title: "Demostración del cuestionario",
    text: "Recorra el formulario sin guardar nada.",
    icon: "play",
  },
  {
    href: "/access",
    title: "Acceder a THEMIS",
    text: "Espacio de trabajo con expedientes sintéticos.",
    icon: "lock",
  },
  {
    href: "/directory",
    title: "Directorio sintético",
    text: "Organizaciones empleadoras ficticias.",
    icon: "building",
  },
];

// Celdas de la retícula que destellan de vez en cuando (columna, fila, retardo en s).
const SPARKS = [[3, 2, 0], [41, 1, 2.6], [12, 9, 4.1], [33, 7, 1.3], [47, 10, 5.4], [22, 3, 3.3], [7, 12, 6.2], [38, 13, 7.5]];

export default function Home() {
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <Splash />
      <ThemisHeader context="Entorno local. Solo datos sintéticos." brand={false} />
      <main className={styles.main}>
        <section className={styles.hero} aria-labelledby="home-title">
          <div className={styles.sparks} aria-hidden="true">
            {SPARKS.map(([c, r, d]) => (
              <span key={`${c}-${r}`} style={{ "--c": c, "--r": r, "--d": `${d}s` } as CSSProperties} />
            ))}
          </div>
          <ModuleSigils />
          <div className={styles.heroInner}>
            <h1 id="home-title" className={styles.title}>
              <ThemisMark className={styles.logo} />
              <span className={`${styles.subtitle} ${styles.enter}`} style={{ "--i": 1 } as CSSProperties}>
                Labor Intelligence System para Ecuador
              </span>
            </h1>
            <p className={`${styles.lead} ${styles.enter}`} style={{ "--i": 2 } as CSSProperties}>
              Proyecto independiente de investigación y desarrollo. No es un sistema oficial del IESS.
            </p>
          </div>
        </section>
        <nav aria-labelledby="menu-title" className={styles.menuWrap}>
          <div className={`${styles.menuHead} ${styles.enter}`} style={{ "--i": 3 } as CSSProperties}>
            <h2 id="menu-title" className={styles.menuTitle}><PixelText text="Menú principal" /></h2>
            <p className={styles.keysHint} aria-hidden="true">↑ ↓ para moverse · Enter para abrir</p>
          </div>
          <MenuKeys className={styles.menu}>
            {ENTRIES.map((entry, i) => (
              <Link key={entry.href} href={entry.href} prefetch={false} data-menu-item=""
                className={`${styles.item} ${entry.primary ? styles.primary : ""} ${styles.enter}`}
                style={{ "--i": i + 4 } as CSSProperties}>
                <PixelIcon name="cursor" className={styles.cursor} />
                <span className={styles.number} aria-hidden="true"><PixelText text={String(i + 1).padStart(2, "0")} /></span>
                <span className={styles.icon} aria-hidden="true"><PixelIcon name={entry.icon} /></span>
                <span className={styles.body}>
                  <span className={styles.itemTitle}>{entry.title}</span>
                  <span className={styles.itemText}>{entry.text}</span>
                </span>
              </Link>
            ))}
          </MenuKeys>
          <Link href="/api/v1/health" prefetch={false} className={`${styles.health} ${styles.enter}`}
            style={{ "--i": 8 } as CSSProperties}>
            <PixelIcon name="pulse" className={styles.healthIcon} />Consultar estado local de la API
          </Link>
        </nav>
      </main>
      <footer className={styles.footer}>
        Iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés.
      </footer>
    </div>
  );
}
