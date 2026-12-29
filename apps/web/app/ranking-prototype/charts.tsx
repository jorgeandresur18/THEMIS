// 038: gráficos del explorador, solo con HTML y CSS (sin bibliotecas). Escala fija de 0 a 100 %
// para no exagerar las diferencias. Cada gráfico tiene su texto equivalente.

import type { CSSProperties } from "react";
import { Glyph, TIER_GLYPH } from "./glyphs";
import { TIER_LABEL, TIER_ORDER, pct, type Estimate, type TierOrMissing } from "./model";
import styles from "./ranking.module.css";

const at = (v: number) => `${Math.max(0, Math.min(1, v)) * 100}%`;

export function TierBadge({ tier, compact }: { tier: TierOrMissing; compact?: boolean }) {
  return (
    <span className={styles.badge} data-tier={tier} title={compact ? TIER_LABEL[tier] : undefined}>
      <Glyph name={TIER_GLYPH[tier]} className={styles.badgeGlyph} />
      {compact ? <span className={styles.sr}>{TIER_LABEL[tier]}</span> : TIER_LABEL[tier]}
    </span>
  );
}

/** Barra apilada con el número de organizaciones de cada grupo. */
export function TierBar({ counts }: { counts: Readonly<Record<TierOrMissing, number>> }) {
  const total = TIER_ORDER.reduce((s, t) => s + counts[t], 0) || 1;
  const text = TIER_ORDER.map((t) => `${TIER_LABEL[t]}: ${counts[t]}`).join("; ");
  return (
    <div className={styles.tierBar} role="img" aria-label={text}>
      {TIER_ORDER.map((t) => counts[t] > 0 && (
        <span key={t} data-tier={t} style={{ "--w": counts[t] / total } as CSSProperties} title={`${TIER_LABEL[t]}: ${counts[t]}`}>
          <span className={styles.tierBarNum} aria-hidden="true">{counts[t]}</span>
        </span>
      ))}
    </div>
  );
}

/**
 * Intervalo de confianza sobre una escala de 0 a 100 %: tramo del intervalo, punto de la
 * estimación ajustada y marca de la referencia.
 */
export function IntervalBar({ estimate, label }: { estimate: Estimate | null; label?: string }) {
  if (!estimate) {
    return <div className={styles.interval} data-empty="true" role="img" aria-label={`${label ? `${label}: ` : ""}datos insuficientes`}><span className={styles.intervalEmpty}>Datos insuficientes</span></div>;
  }
  const text = `${label ? `${label}: ` : ""}intervalo de ${pct(estimate.low)} a ${pct(estimate.high)}, estimación ajustada ${pct(estimate.adjusted)}, referencia ${pct(estimate.reference)}`;
  return (
    <div className={styles.interval} role="img" aria-label={text} data-tier={estimate.tier}>
      <span className={styles.intervalTrack} aria-hidden="true" />
      <span className={styles.intervalRange} aria-hidden="true"
        style={{ left: at(estimate.low), width: `calc(${at(estimate.high)} - ${at(estimate.low)})` }} />
      <span className={styles.intervalPoint} aria-hidden="true" style={{ left: at(estimate.adjusted) }} />
      <span className={styles.intervalRef} aria-hidden="true" style={{ left: at(estimate.reference) }} />
    </div>
  );
}

export function IntervalLegend() {
  return (
    <ul className={styles.intervalLegend}>
      <li><span className={styles.legendRange} aria-hidden="true" />Intervalo de confianza al 95 %</li>
      <li><span className={styles.legendPoint} aria-hidden="true" />Estimación ajustada</li>
      <li><span className={styles.legendRef} aria-hidden="true" />Referencia</li>
      <li>Escala de 0 a 100 %, con marcas cada 25 %</li>
    </ul>
  );
}

export function Stat({ value, label, glyph }: { value: string; label: string; glyph?: Parameters<typeof Glyph>[0]["name"] }) {
  return (
    <div className={styles.stat}>
      {glyph && <Glyph name={glyph} className={styles.statGlyph} />}
      <span className={styles.statValue}>{value}</span>
      <span className={styles.statLabel}>{label}</span>
    </div>
  );
}
