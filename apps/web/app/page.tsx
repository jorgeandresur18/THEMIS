import type { CSSProperties } from "react";
import Link from "next/link";
import { isPublicPilot } from "../lib/public-profile";
import { PixelIcon, PixelText, type PixelIconName } from "./pixel";
import { ThemisHeader } from "./themis-header";
import { ThemisMark } from "./themis-mark";
import theme from "./themis-theme.module.css";
import styles from "./home.module.css";

// 032: portada pública del piloto. Se lee el perfil en cada petición (THEMIS_PUBLIC_PROFILE).
export const dynamic = "force-dynamic";

// Módulos internos: solo se enlazan fuera del perfil público (DEV, DEMO y pruebas locales).
const INTERNAL: readonly { href: string; title: string; text: string; icon: PixelIconName }[] = [
  { href: "/research-prototype", title: "Demostración técnica del cuestionario", text: "Recorrido sin guardar nada, con servicio simulado.", icon: "play" },
  { href: "/access", title: "Acceso a THEMIS", text: "Cuentas y expedientes DIKE sintéticos.", icon: "lock" },
  { href: "/directory", title: "Directorio sintético", text: "Organizaciones empleadoras ficticias.", icon: "building" },
  { href: "/ranking-prototype", title: "Ranking Explorer (experimental)", text: "Indicadores por organización con datos simulados.", icon: "search" },
  { href: "/api/v1/health", title: "Estado de la API", text: "Comprobación local del servicio.", icon: "pulse" },
];

// 051: datos abiertos publicados (INEC, IESS y catastro RUC del SRI), también en el perfil público.
const EXPLORE: readonly { href: string; title: string; text: string; icon: PixelIconName }[] = [
  { href: "/directorio", title: "Directorio de organizaciones", text: "Sociedades del catastro RUC del SRI, con su ficha registral.", icon: "building" },
  { href: "/observatorio", title: "Observatorio laboral", text: "Empleo, salarios y afiliación por territorio, con fuentes oficiales.", icon: "pulse" },
];

// 050: portada pública. Una presentación breve, una acción principal y tres puntos esenciales; los
// fines y las fuentes, plegados. Sin terminología interna de desarrollo.
const ESSENTIALS: readonly { title: string; text: string }[] = [
  { title: "Qué es", text: "Una iniciativa independiente de investigación, inteligencia y transparencia laboral del Ing. Jorge Andrés Urgilés. No es un sistema oficial del IESS ni de otra institución, ni un trámite, una inspección o una denuncia." },
  { title: "Qué se pregunta", text: "Sobre un trabajo de los últimos 12 meses: contrato, horario, afiliación al IESS, pagos y beneficios. Todo es opcional y se responde con categorías, no con montos exactos." },
  { title: "Su privacidad", text: "No pedimos su nombre, cédula ni datos de contacto, y las búsquedas se hacen en su dispositivo. Al enviar recibe un código para borrar sus respuestas." },
];

const MORE: readonly string[] = [
  "Para qué: describir en conjunto lo que cuentan las personas sobre su trabajo y, más adelante, elaborar indicadores sobre las condiciones de trabajo en las organizaciones. No se evalúan casos individuales, y nada se publicará por organización sin una validación metodológica, ética, jurídica y de privacidad.",
  "Listas oficiales: organizaciones del Catastro RUC del Servicio de Rentas Internas (SRI), datos abiertos con licencia CC BY 4.0; provincias y cantones, actividades (CIIU 4.1) y ocupaciones (CIUO 08) del INEC.",
  "Antes de empezar verá las condiciones de participación y podrá decidir si participa.",
];
export default function Home() {
  const pilot = isPublicPilot(process.env);
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al contenido</a>
      <ThemisHeader context={pilot ? "Piloto de prueba" : "Entorno local de pruebas"} brand={false} section="inicio" />
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <section className={styles.hero} aria-labelledby="home-title">
          <div className={styles.heroInner}>
            <h1 id="home-title" className={styles.title}>
              <ThemisMark className={styles.logo} />
              <span className={styles.subtitle}>Labor Intelligence System para Ecuador</span>
            </h1>
            <p className={styles.lead}>
              Investigación independiente sobre las condiciones de trabajo en Ecuador, a partir de lo que cuentan
              las propias personas trabajadoras.
            </p>
            {pilot && (
              <p className={styles.status} role="note">
                <strong>Piloto de prueba.</strong> Responda con datos inventados: por ahora, las respuestas solo
                sirven para probar el cuestionario.
              </p>
            )}
            <div className={styles.actions}>
              <Link href="/research" prefetch={false} className={styles.cta}>
                <PixelIcon name="form" className={styles.ctaIcon} />{pilot ? "Probar cuestionario" : "Participar en el estudio"}
              </Link>
              <Link href="/research/retiro" prefetch={false} className={styles.secondary}>
                Retirar mis respuestas
              </Link>
            </div>
          </div>
        </section>
        <div className={styles.sections}>
          <section aria-labelledby="essentials-title" className={styles.block}>
            <h2 id="essentials-title" className={styles.blockTitle}><PixelText text="Lo esencial" /></h2>
            <dl className={styles.facts}>
              {ESSENTIALS.map((a) => (
                <div key={a.title}><dt>{a.title}</dt><dd>{a.text}</dd></div>
              ))}
            </dl>
            <details className={styles.more}>
              <summary>Para qué sirve y de dónde salen los datos</summary>
              <ul className={styles.list}>
                {MORE.map((m) => <li key={m}>{m}</li>)}
              </ul>
            </details>
          </section>
          <nav aria-labelledby="explore-title" className={styles.block}>
            <h2 id="explore-title" className={styles.blockTitle}><PixelText text="Datos abiertos" /></h2>
            <p className={styles.lede}>Información pública de fuentes oficiales. No evalúa a ninguna organización.</p>
            <ul className={styles.internal}>
              {EXPLORE.map((m, i) => (
                <li key={m.href} style={{ "--i": i } as CSSProperties}>
                  <Link href={m.href} prefetch={false} className={styles.internalLink}>
                    <PixelIcon name={m.icon} className={styles.internalIcon} />
                    <span><span className={styles.internalTitle}>{m.title}</span>{m.text}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
          {!pilot && (
            <nav aria-labelledby="internal-title" className={styles.block}>
              <h2 id="internal-title" className={styles.blockTitle}><PixelText text="Módulos internos" /></h2>
              <p className={styles.lede}>Solo en el entorno local; el perfil público del piloto no los expone.</p>
              <ul className={styles.internal}>
                {INTERNAL.map((m, i) => (
                  <li key={m.href} style={{ "--i": i } as CSSProperties}>
                    <Link href={m.href} prefetch={false} className={styles.internalLink}>
                      <PixelIcon name={m.icon} className={styles.internalIcon} />
                      <span><span className={styles.internalTitle}>{m.title}</span>{m.text}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          )}
        </div>
      </main>
      <footer className={styles.footer}>
        THEMIS · Ing. Jorge Andrés Urgilés · Ecuador ·{" "}
        <Link href="/fuentes" prefetch={false}>Fuentes de datos</Link> ·{" "}
        <a href="mailto:themis@jorgeandres.dev">themis@jorgeandres.dev</a>
      </footer>
    </div>
  );
}
