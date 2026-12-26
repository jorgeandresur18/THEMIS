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
  { href: "/api/v1/health", title: "Estado de la API", text: "Comprobación local del servicio.", icon: "pulse" },
];

const ABOUT: readonly { title: string; text: string }[] = [
  { title: "Qué es", text: "Un proyecto independiente de investigación laboral del Ing. Jorge Andrés Urgilés sobre las condiciones de trabajo en Ecuador. No es un trámite, una inspección ni una denuncia, y no es un sistema oficial del IESS ni de ninguna institución." },
  { title: "Qué se pregunta", text: "Sobre un solo trabajo de los últimos 12 meses: lugar, ocupación, contrato, horario, afiliación al IESS, pagos y beneficios laborales. Las respuestas son categorías, no montos exactos." },
  { title: "Para qué", text: "Para describir en conjunto lo que cuentan las personas y, más adelante, elaborar indicadores sobre las condiciones de trabajo en las organizaciones. No evalúa casos individuales, y nada se publicará por organización sin una validación metodológica, ética, jurídica y de privacidad." },
];

const PRIVACY: readonly string[] = [
  "No le pedimos su nombre, cédula, dirección, teléfono ni correo.",
  "Todas las preguntas son opcionales y solo se guarda lo que usted decida enviar.",
  "Las búsquedas de lugares, ocupaciones y organizaciones se hacen en su dispositivo: lo que escribe no se envía.",
  "Al enviar recibe un código para pedir que se borren sus respuestas.",
  "Al combinar respuestas, alguien que conozca su situación podría reconocerla: no podemos garantizar el anonimato.",
];

const SOURCES: readonly { title: string; text: string }[] = [
  { title: "Organizaciones", text: "Catastro RUC del Servicio de Rentas Internas (SRI), datos abiertos con licencia CC BY 4.0. Es un listado real y público." },
  { title: "Provincias y cantones", text: "División Político-Administrativa 2026 del INEC, con sus códigos oficiales." },
  { title: "Actividades y ocupaciones", text: "Clasificaciones del INEC: CIIU 4.1 para la actividad del lugar de trabajo y CIUO 08 para la ocupación." },
  { title: "Respuestas", text: "Durante las pruebas solo se guardan respuestas sintéticas, inventadas para probar el sistema. Ninguna describe a una persona real." },
];

export default function Home() {
  const pilot = isPublicPilot(process.env);
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al contenido</a>
      <ThemisHeader context={pilot ? "Piloto en pruebas" : "Entorno local de pruebas"} brand={false} />
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <section className={styles.hero} aria-labelledby="home-title">
          <div className={styles.heroInner}>
            <h1 id="home-title" className={styles.title}>
              <ThemisMark className={styles.logo} />
              <span className={styles.subtitle}>Labor Intelligence System para Ecuador</span>
            </h1>
            <p className={styles.lead}>
              Un estudio sobre las condiciones de trabajo en Ecuador. Si en los últimos 12 meses
              trabajó para otra persona, empresa o institución, puede contarnos cómo ha sido, en unos minutos
              y sin dar su nombre.
            </p>
            <div className={styles.actions}>
              <Link href="/research" prefetch={false} className={styles.cta}>
                <PixelIcon name="form" className={styles.ctaIcon} />Participar en el estudio
              </Link>
              <Link href="/research/retiro" prefetch={false} className={styles.secondary}>
                Retirar mis respuestas
              </Link>
            </div>
            <p className={styles.status} role="note">
              <strong>Estado:</strong> piloto en pruebas. Los catálogos de organizaciones, territorio, actividades
              y ocupaciones son oficiales; las respuestas que se admiten por ahora son sintéticas, de prueba. El
              estudio todavía no recoge respuestas reales.
            </p>
          </div>
        </section>

        <div className={styles.sections}>
          <section aria-labelledby="about-title" className={styles.block}>
            <h2 id="about-title" className={styles.blockTitle}><PixelText text="El estudio" /></h2>
            <dl className={styles.facts}>
              {ABOUT.map((a) => (
                <div key={a.title}><dt>{a.title}</dt><dd>{a.text}</dd></div>
              ))}
            </dl>
          </section>

          <section aria-labelledby="privacy-title" className={styles.block}>
            <h2 id="privacy-title" className={styles.blockTitle}><PixelText text="Privacidad" /></h2>
            <ul className={styles.list}>
              {PRIVACY.map((p) => <li key={p}>{p}</li>)}
            </ul>
            <p className={styles.note}>
              Antes de empezar verá la información completa del estudio y podrá decidir si participa.
            </p>
          </section>

          <section aria-labelledby="sources-title" className={styles.block}>
            <h2 id="sources-title" className={styles.blockTitle}><PixelText text="Datos" /></h2>
            <dl className={styles.facts}>
              {SOURCES.map((s) => (
                <div key={s.title}><dt>{s.title}</dt><dd>{s.text}</dd></div>
              ))}
            </dl>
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
        THEMIS es un proyecto independiente de investigación laboral del Ing. Jorge Andrés Urgilés.
        No es un sistema oficial del IESS ni de ninguna institución.
      </footer>
    </div>
  );
}
