import Link from "next/link";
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
  {
    href: "/research-prototype",
    title: "Prototipo del formulario científico (demostración sintética)",
    text: "Cuestionario S0 de MNEMOSYNE con envío simulado, sin persistencia.",
  },
] as const;

export default function Home() {
  return (
    <div className={styles.page}>
      <div className={styles.envStrip} role="note" aria-label="Entorno">
        <strong>ENTORNO LOCAL</strong>
        <span>Entorno local. Solo datos sintéticos.</span>
      </div>
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <span className={styles.brandMark} aria-hidden="true">Θ</span>
          <span className={styles.headerTag}>ATLAS · Infraestructura local</span>
        </div>
      </header>
      <main className={styles.main}>
        <section className={styles.hero} aria-labelledby="home-title">
          <h1 id="home-title" className={styles.title}>
            THEMIS
            <span className={styles.subtitle}>Labor Intelligence System para Ecuador</span>
          </h1>
          <p className={styles.lead}>
            Proyecto independiente de investigación y desarrollo. No es un sistema oficial del IESS.
          </p>
        </section>
        <nav aria-label="Accesos" className={styles.grid}>
          {ENTRIES.map((entry) => (
            <Link key={entry.href} href={entry.href} className={styles.entry}>
              <span className={styles.entryTitle}>{entry.title}</span>
              <span className={styles.entryText}>{entry.text}</span>
              <span className={styles.entryArrow} aria-hidden="true">→</span>
            </Link>
          ))}
        </nav>
        <p className={styles.health}>
          <Link href="/api/v1/health" prefetch={false}>Consultar estado local de la API</Link>
        </p>
      </main>
      <footer className={styles.footer}>
        Iniciativa independiente de investigación y desarrollo del Ing. Jorge Andrés Urgilés.
      </footer>
    </div>
  );
}
