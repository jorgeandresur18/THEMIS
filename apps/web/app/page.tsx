import Link from "next/link";
import { PixelText } from "./pixel";
import { Splash } from "./splash";
import { ThemisHeader, ThemisLogo } from "./themis-header";
import theme from "./themis-theme.module.css";
import styles from "./home.module.css";

const ENTRIES = [
  {
    href: "/access",
    title: "Acceder a THEMIS",
    text: "Espacio de trabajo con expedientes sintéticos.",
  },
  {
    href: "/directory",
    title: "Directorio sintético",
    text: "Consulta de organizaciones empleadoras ficticias.",
  },
] as const;

export default function Home() {
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <Splash />
      <ThemisHeader context="Entorno local. Solo datos sintéticos." brand={false} />
      <main className={styles.main}>
        <section className={styles.hero} aria-labelledby="home-title">
          <div className={styles.heroInner}>
            <h1 id="home-title" className={styles.title}>
              <ThemisLogo className={styles.logo} priority />
              <span className={styles.subtitle}>Labor Intelligence System para Ecuador</span>
            </h1>
            <p className={styles.lead}>
              Proyecto independiente de investigación y desarrollo. No es un sistema oficial del IESS.
            </p>
          </div>
        </section>
        <div className={styles.access}>
          <section className={styles.research} aria-labelledby="research-title">
            <h2 id="research-title">Cuestionario sobre condiciones de trabajo</h2>
            <p>Demostración sintética del formulario científico S0, con envío simulado y sin persistencia.</p>
            <Link href="/research-prototype" className={styles.primary}>Abrir el cuestionario</Link>
          </section>
          <nav aria-labelledby="entries-title" className={styles.entries}>
            <h2 id="entries-title" className={styles.entriesTitle}><PixelText text="Otros accesos" /></h2>
            {ENTRIES.map((entry) => (
              <Link key={entry.href} href={entry.href} className={styles.entry}>
                <span className={styles.entryTitle}>{entry.title}</span>
                <span className={styles.entryText}>{entry.text}</span>
              </Link>
            ))}
            <Link href="/api/v1/health" prefetch={false} className={styles.health}>
              Consultar estado local de la API
            </Link>
          </nav>
        </div>
      </main>
      <footer className={styles.footer}>
        Iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés.
      </footer>
    </div>
  );
}
