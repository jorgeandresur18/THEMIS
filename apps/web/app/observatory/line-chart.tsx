// 039: serie temporal en escalones de píxel, sin bibliotecas externas. Es una ayuda visual: la
// tabla de la misma serie (details) da las cifras exactas de forma accesible.
import styles from "./observatory.module.css";

export interface Series {
  readonly label: string;
  /** Pares [periodo, valor]; los valores ausentes se omiten (no se dibujan como cero). */
  readonly points: readonly (readonly [string, number | null])[];
  readonly tone: 0 | 1 | 2;
}

export function LineChart({ series, title, format }: {
  series: readonly Series[]; title: string; format: (v: number) => string;
}) {
  const all = series.flatMap((s) => s.points.filter((p) => p[1] !== null).map((p) => p[1] as number));
  const periods = [...new Set(series.flatMap((s) => s.points.map((p) => p[0])))].sort();
  if (all.length === 0 || periods.length < 2) return <p className={styles.muted}>Sin datos suficientes para la serie.</p>;
  const lo = Math.min(...all);
  const hi = Math.max(...all);
  const pad = (hi - lo) * 0.08 || Math.abs(hi) * 0.05 || 1;
  const min = lo - pad;
  const max = hi + pad;
  const W = 240;
  const H = 72;
  const x = (p: string) => Math.round((periods.indexOf(p) / (periods.length - 1)) * (W - 1));
  const y = (v: number) => Math.round(H - 1 - ((v - min) / (max - min)) * (H - 1));
  return (
    <figure className={styles.chart}>
      <svg viewBox={`0 0 ${W} ${H}`} className={styles.chartSvg} shapeRendering="crispEdges" aria-hidden="true" focusable="false">
        {[0.25, 0.5, 0.75].map((f) => <rect key={f} x={0} y={Math.round(H * f)} width={W} height={0.5} className={styles.chartRule} />)}
        {series.map((s) => {
          let d = "";
          let prev: [number, number] | null = null;
          for (const [p, v] of s.points) {
            if (v === null) { prev = null; continue; }
            const px = x(p);
            const py = y(v);
            d += prev ? `H${px}V${py}` : `M${px} ${py}`;
            prev = [px, py];
          }
          return <path key={s.label} d={d} className={styles.chartLine} data-tone={s.tone} fill="none" strokeWidth={2} />;
        })}
      </svg>
      <figcaption className={styles.chartCaption}>
        <span>{periods[0]}</span>
        <ul className={styles.chartKey}>
          {series.map((s) => {
            const last = [...s.points].reverse().find((p) => p[1] !== null);
            return (
              <li key={s.label} data-tone={s.tone}>
                <span className={styles.chartSwatch} />{s.label}: <strong>{last ? format(last[1] as number) : "Sin dato"}</strong>
              </li>
            );
          })}
        </ul>
        <span>{periods[periods.length - 1]}</span>
      </figcaption>
      <span className={styles.sr}>{title}</span>
    </figure>
  );
}
