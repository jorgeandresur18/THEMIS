import type { CSSProperties } from "react";
import Link from "next/link";
import { isPublicPilot } from "../lib/public-profile";
import { researchDataset, type Dataset } from "./research-prototype/campaign-notice";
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

// 053: la entrada del cuestionario depende del conjunto de datos del despliegue; el estado de la
// campaña (abierta o no) lo muestra la propia página del cuestionario, según la base.
const STUDY_ENTRY = {
  synthetic: { href: "/research", title: "Investigación", text: "Cuestionario sobre un trabajo de los últimos 12 meses. Por ahora está en fase de prueba: las respuestas aún no se usan en el estudio.", icon: "form" },
  real: { href: "/research", title: "Investigación", text: "Estudio sobre un trabajo de los últimos 12 meses. La página del cuestionario indica si la recopilación está abierta.", icon: "form" },
} as const satisfies Record<Dataset, { href: string; title: string; text: string; icon: PixelIconName }>;

// 051/052: las secciones públicas. El aviso de pruebas solo acompaña al cuestionario mientras la
// recopilación real siga cerrada; el observatorio y el directorio son datos oficiales vigentes.
const EXPLORE: readonly { href: string; title: string; text: string; icon: PixelIconName }[] = [
  { href: "/observatorio", title: "Observatorio laboral", text: "Empleo, salarios, afiliación al IESS y tejido empresarial por provincia y cantón, con fuentes oficiales.", icon: "pulse" },
  { href: "/directorio", title: "Directorio de organizaciones", text: "Sociedades del catastro RUC del SRI: búsqueda, ficha registral y comparación.", icon: "building" },
  STUDY_ENTRY.synthetic,
  { href: "/fuentes", title: "Fuentes", text: "Origen, licencia y fecha de cada conjunto de datos oficiales que usa THEMIS.", icon: "search" },
];

// 050: portada pública. Una presentación breve, una acción principal y tres puntos esenciales; los
// fines y las fuentes, plegados. Sin terminología interna de desarrollo.
const ESSENTIALS: readonly { title: string; text: string }[] = [
  { title: "Qué es", text: "Un observatorio independiente de inteligencia y transparencia laboral del Ecuador, creado por el Ing. Jorge Andrés Urgilés. No es un sistema oficial del IESS ni de otra institución, ni un trámite, una inspección o una denuncia." },
  { title: "Qué ofrece", text: "Indicadores oficiales del mercado laboral, un directorio de organizaciones con su información registral y una investigación sobre las condiciones de trabajo a partir de lo que cuentan las propias personas." },
  { title: "Su privacidad", text: "El cuestionario no pide nombre, cédula ni datos de contacto, y las búsquedas se hacen en su dispositivo. Al enviar recibe un código para borrar sus respuestas." },
];

const MORE: readonly string[] = [
  "Para qué: describir en conjunto lo que cuentan las personas sobre su trabajo y, más adelante, elaborar indicadores sobre las condiciones de trabajo en las organizaciones. No se evalúan casos individuales, y nada se publicará por organización sin una validación metodológica, ética, jurídica y de privacidad.",
  "Datos oficiales: Catastro RUC del Servicio de Rentas Internas (SRI); ENEMDU y Registro de Empleo en la Seguridad Social del INEC; afiliados activos del IESS; provincias y cantones, actividades (CIIU 4.1) y ocupaciones (CIUO 08) del INEC. El detalle está en Fuentes.",
  "Las instituciones citadas no participan en THEMIS ni respaldan sus análisis.",
];
export default function Home() {
  const pilot = isPublicPilot(process.env);
  const dataset = researchDataset(process.env);
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al contenido</a>
      <ThemisHeader context={pilot ? "THEMIS" : "Entorno local de pruebas"} brand={false} section="inicio" />
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <section className={styles.hero} aria-labelledby="home-title">
          <div className={styles.heroInner}>
            <h1 id="home-title" className={styles.title}>
              <ThemisMark className={styles.logo} />
              <span className={styles.subtitle}>Labor Intelligence System para Ecuador</span>
            </h1>
            <p className={styles.lead}>
              Observatorio independiente de inteligencia y transparencia laboral del Ecuador: datos oficiales
              sobre empleo, salarios y organizaciones, y la experiencia de las propias personas trabajadoras.
            </p>
            <div className={styles.actions}>
              <Link href="/observatorio" prefetch={false} className={styles.cta}>
                <PixelIcon name="pulse" className={styles.ctaIcon} />Explorar el observatorio
              </Link>
              <Link href="/directorio" prefetch={false} className={styles.secondary}>
                Buscar una organización
              </Link>
            </div>
          </div>
        </section>
        <div className={styles.sections}>
          <nav aria-labelledby="explore-title" className={styles.block}>
            <h2 id="explore-title" className={styles.blockTitle}><PixelText text="Secciones" /></h2>
            <p className={styles.lede}>La información registral y estadística no evalúa a ninguna organización.</p>
            <ul className={styles.internal}>
              {EXPLORE.map((entry) => (entry === STUDY_ENTRY.synthetic ? STUDY_ENTRY[dataset] : entry)).map((m, i) => (
                <li key={m.href} style={{ "--i": i } as CSSProperties}>
                  <Link href={m.href} prefetch={false} className={styles.internalLink}>
                    <PixelIcon name={m.icon} className={styles.internalIcon} />
                    <span><span className={styles.internalTitle}>{m.title}</span>{m.text}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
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
