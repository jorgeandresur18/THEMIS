// 056: sección pública de seguimiento de la recopilación R1 (componente de servidor, sin
// JavaScript en el navegador). Lee el archivo diario del panel privado (THEMIS_R1_PROGRESS_FILE,
// carpeta montada en solo lectura y fuera del repositorio) y nunca muestra una cifra exacta por
// debajo del umbral. Se distingue de los datos oficiales: es el cuestionario voluntario de THEMIS.
import { readFile } from "node:fs/promises";
import { isAbsolute } from "node:path";
import Link from "next/link";
import ob from "./observatory.module.css";
import {
  RESULT_LEVELS,
  goalPercent,
  longDate,
  parseR1Progress,
  participationText,
  statusText,
  type R1Progress,
} from "./r1-progress";

const MAX_BYTES = 4096;

async function readProgress(): Promise<R1Progress | null> {
  const file = process.env.THEMIS_R1_PROGRESS_FILE;
  if (!file || !isAbsolute(file)) return null;
  try {
    const raw = await readFile(file);
    return raw.length <= MAX_BYTES ? parseR1Progress(raw.toString("utf8")) : null;
  } catch {
    return null;
  }
}

export async function R1FollowUp() {
  const p = await readProgress();
  return (
    <section className={ob.r1} aria-labelledby="r1-title">
      <div className={ob.r1Head}>
        <h2 id="r1-title">Estudio sobre condiciones de trabajo en Ecuador</h2>
        <span className={ob.sourceTag}>Fuente: cuestionario voluntario de THEMIS, no es un dato oficial</span>
      </div>
      {p === null ? (
        <p className={ob.muted}>El seguimiento de la recopilación no está disponible en este momento.</p>
      ) : (
        <>
          <dl className={ob.r1Grid}>
            <div><dt>Estado</dt><dd>{statusText(p)}</dd></div>
            <div><dt>Apertura</dt><dd>{longDate(p.opensOn)}</dd></div>
            <div><dt>Cierre previsto</dt><dd>{longDate(p.deadline)}</dd></div>
            <div><dt>Meta</dt><dd>{p.goal.toLocaleString("es-EC")} respuestas válidas</dd></div>
            <div><dt>Participación</dt><dd>{participationText(p)}</dd></div>
          </dl>
          <div className={ob.r1Meter}>
            <progress max={100} value={goalPercent(p)} aria-label="Avance hacia la meta, con la cifra redondeada">
              {goalPercent(p)} %
            </progress>
            <span className={ob.hint}>
              Avance aproximado hacia la meta: {goalPercent(p)} %. Se actualiza una vez al día
              ({longDate(p.updatedOn)}) y se redondea hacia abajo a la decena para no revelar envíos
              individuales.
            </span>
          </div>
          {p.status === "open" ? (
            <p>
              <Link href="/research" prefetch={false} className={ob.r1Action}>Participar en el estudio</Link>{" "}
              <span className={ob.muted}>Es voluntario: lea la información antes de aceptar.</span>
            </p>
          ) : null}
          <h3 className={ob.r1Sub}>Resultados</h3>
          <ul className={ob.pending}>
            {RESULT_LEVELS.map((level) => (
              <li key={level.key}><span>{level.title}</span><span className={ob.pendingTag}>Aún no publicados</span></li>
            ))}
          </ul>
          <p className={ob.source}>
            Los resultados del cuestionario se publicarán solo después del cierre y de superar los
            criterios científicos y de protección de datos del estudio (mínimo de {p.threshold} respuestas
            por celda, supresión complementaria y control de reidentificación). Son declaraciones de
            participantes, no infracciones comprobadas, y la muestra es voluntaria: no representa a toda
            la población.
          </p>
        </>
      )}
    </section>
  );
}
