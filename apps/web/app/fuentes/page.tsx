import type { Metadata } from "next";
import Link from "next/link";
import { ThemisHeader } from "../themis-header";
import theme from "../themis-theme.module.css";
import styles from "../research-prototype/prototype.module.css";

export const metadata: Metadata = {
  title: "THEMIS — Fuentes de datos",
  referrer: "no-referrer",
};

// 046 (C-03, PB-04): aviso de fuentes del acta H11-PUB-042 §5, aprobado por el responsable (P-3).
// Página estática, sin datos ni peticiones. Está fuera de los textos versionados del cuestionario:
// no cambia S1 v0.4 ni la huella P-v0.8. La atribución del INEC sigue pendiente (V-03).
const SRI_PREFIX = "https://www.datosabiertos.gob.ec/dataset/registro-unico-de-contribuyentes-ruc-";
const CC_BY = "https://creativecommons.org/licenses/by/4.0/deed.es";

export default function SourcesPage() {
  return (
    <div className={`${theme.surface} ${styles.page}`}>
      <a href="#contenido" className={styles.skip}>Saltar al contenido</a>
      <ThemisHeader context="Fuentes de datos" section="fuentes" />
      <main id="contenido" tabIndex={-1} className={styles.main}>
        <div className={styles.intro}>
          <h1 className={styles.title}>Fuentes de datos</h1>
        </div>
        <section aria-labelledby="sri">
          <h2 id="sri">Listado de organizaciones</h2>
          <p>
            Elaborado por THEMIS a partir del «Catastro del Registro Único de Contribuyentes (RUC)» del
            Servicio de Rentas Internas (SRI) del Ecuador, publicado como datos abiertos en el Portal de
            Datos Abiertos del Ecuador en 24 fichas, una por provincia (por ejemplo,{" "}
            <a href={`${SRI_PREFIX}azuay`} rel="noreferrer">{`${SRI_PREFIX}azuay`}</a>; las demás tienen
            el mismo prefijo seguido del nombre de la provincia).
          </p>
          <p>
            Fechas de actualización en la fuente: 4 de agosto de 2025 (Guayas y Pichincha) y 7 de agosto
            de 2026 (demás provincias). Descargado el 25 de diciembre de 2026.
          </p>
          <p>
            <strong>Licencia.</strong> Según el metadato oficial del conjunto (PM-08-2022-V01), Creative
            Commons Atribución 4.0 Internacional (CC BY 4.0),{" "}
            <a href={CC_BY} rel="noreferrer">{CC_BY}</a>. Las fichas del portal indican «Creative Commons
            Attribution», sin precisar la versión.
          </p>
          <p>
            <strong>Cambios hechos por THEMIS.</strong> Se conservaron solo los contribuyentes
            registrados como sociedades y se descartaron todos los registrados como personas naturales.
            Aun así, la razón social o el nombre comercial de una sociedad puede contener el nombre de
            una persona. Se reunió una entrada por RUC, con su razón social, su nombre comercial, sus
            nombres anteriores, su provincia y su estado, y los estados se agruparon en cuatro
            categorías. Si un RUC tenía actividades distintas, su actividad figura como «no determinada»;
            si tenía nombres comerciales distintos, no se muestra ninguno. A partir de los datos
            registrados, THEMIS derivó un tipo de organización y un grupo de actividad, y añadió formas
            del nombre que facilitan la búsqueda. Esas categorías son de THEMIS y no del SRI.
          </p>
        </section>
        <section aria-labelledby="inec">
          <h2 id="inec">Territorio, actividades y ocupaciones</h2>
          <p>
            Las provincias y los cantones, las actividades económicas y las ocupaciones proceden de
            clasificaciones publicadas por el Instituto Nacional de Estadística y Censos (INEC): la
            División Político-Administrativa 2026, la CIIU 4.1 y la CIUO 08. Su atribución definitiva y
            sus condiciones de reutilización están pendientes de confirmación con el INEC.
          </p>
        </section>
        <section aria-labelledby="observatorio">
          <h2 id="observatorio">Observatorio y directorio</h2>
          <p>
            El <Link href="/observatorio" prefetch={false}>observatorio</Link> y el{" "}
            <Link href="/directorio" prefetch={false}>directorio</Link> solo publican conjuntos de datos
            abiertos con licencia de reutilización comprobada:
          </p>
          <ul>
            <li>ENEMDU mensual y anual, del INEC: mercado laboral nacional, urbano, rural y provincial.</li>
            <li>Registro Estadístico de Empleo en la Seguridad Social (REESS), del INEC: empleo y salario registrados.</li>
            <li>Afiliados activos del Seguro General Obligatorio y del Régimen Especial Voluntario, del Instituto
              Ecuatoriano de Seguridad Social (IESS), en el Portal de Datos Abiertos del Ecuador.</li>
            <li>El Catastro del RUC del SRI descrito arriba, solo con sociedades.</li>
          </ul>
          <p>
            <strong>Licencias.</strong> Las publicaciones del INEC, Creative Commons Atribución 4.0 según el pie
            de página de ecuadorencifras.gob.ec; el conjunto del IESS, Creative Commons Attribution según su
            metadato en el portal. La versión, la fecha de descarga y las comprobaciones de cada archivo están
            en la pestaña «Fuentes y actualizaciones» del observatorio. Otros registros oficiales con licencia no
            declarada o con datos de personas no se publican.
          </p>
        </section>
        <section aria-labelledby="respaldo">
          <h2 id="respaldo">Sin respaldo institucional</h2>
          <p>
            El SRI, el INEC y el IESS no participan en THEMIS y no respaldan este estudio, sus métodos ni sus
            resultados. Los listados se ofrecen tal como están, sin garantía de que estén completos o
            actualizados, y pueden contener errores de la fuente o de su transformación.
          </p>
        </section>
      </main>
      <footer className={styles.footer}>
        <p>THEMIS es un observatorio independiente de inteligencia y transparencia laboral del Ing. Jorge Andrés Urgilés. No es
          un sistema oficial del IESS ni de ninguna institución.</p>
        <p><Link href="/" prefetch={false}>Inicio de THEMIS</Link> · <Link href="/research" prefetch={false}>Cuestionario</Link> ·{" "}
          <a href="mailto:themis@jorgeandres.dev">themis@jorgeandres.dev</a></p>
      </footer>
    </div>
  );
}
