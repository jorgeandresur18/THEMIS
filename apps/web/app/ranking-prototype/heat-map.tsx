"use client";

// 038: mapa de calor de píxeles. Reutiliza el formato y los tramos del mapa del cuestionario
// (research-prototype/pixel-map.ts, THEMIS-PIXMAP v1) sin tocar su selector. Igual que allí, el
// mapa es una ayuda para el puntero y está oculto a los lectores de pantalla: el buscador
// territorial y la tabla de la misma vista ofrecen la información de forma accesible.

import { useId, useMemo, useState } from "react";
import { runsOf, type PixelGrid } from "../research-prototype/pixel-map";
import type { HeatBin } from "./model";
import styles from "./ranking.module.css";

export interface HeatLayer {
  readonly grid: PixelGrid;
  readonly x: number;
  readonly y: number;
  readonly caption?: string;
}

export function HeatMap({ layers, binOf, selected, nameOf, onSelect, label }: {
  layers: readonly HeatLayer[];
  binOf: (code: string) => HeatBin;
  selected: string | undefined;
  nameOf: (code: string) => string;
  onSelect: (code: string) => void;
  label: (code: string) => string;
}) {
  const id = useId().replace(/:/g, "");
  const [hover, setHover] = useState<string | null>(null);
  const width = Math.max(...layers.map((l) => l.x + l.grid.width));
  const height = Math.max(...layers.map((l) => l.y + l.grid.height));
  const groups = useMemo(() => layers.map((layer) => {
    const byCode = new Map<string, { x: number; y: number; length: number }[]>();
    for (const run of runsOf(layer.grid)) {
      const list = byCode.get(run.code) ?? [];
      list.push({ x: run.x + layer.x, y: run.y + layer.y, length: run.length });
      byCode.set(run.code, list);
    }
    return byCode;
  }), [layers]);
  const shown = hover ?? selected;

  return (
    <div className={styles.mapBox}>
      <svg viewBox={`-0.5 -0.5 ${width + 1} ${height + 1}`} className={styles.mapSvg} aria-hidden="true"
        focusable="false" shapeRendering="crispEdges" data-selection={selected ? "on" : undefined}
        onMouseLeave={() => setHover(null)}>
        <defs>
          <pattern id={`${id}-grid`} width="1" height="1" patternUnits="userSpaceOnUse">
            <path d="M 1 0 L 0 0 0 1" fill="none" className={styles.mapGridLine} strokeWidth="0.12" />
          </pattern>
          <pattern id={`${id}-hatch`} width="2" height="2" patternUnits="userSpaceOnUse">
            <rect width="2" height="2" className={styles.hatchBase} />
            <rect width="1" height="1" className={styles.hatchDot} />
            <rect x="1" y="1" width="1" height="1" className={styles.hatchDot} />
          </pattern>
        </defs>
        {layers.map((layer, i) => layer.caption && (
          <g key={`frame-${i}`}>
            <rect x={layer.x - 0.5} y={layer.y - 0.5} width={layer.grid.width + 1} height={layer.grid.height + 1}
              className={styles.mapFrame} strokeWidth="0.2" />
            <text x={layer.x + 0.5} y={layer.y + layer.grid.height - 0.5} className={styles.mapCaption}>{layer.caption}</text>
          </g>
        ))}
        {groups.map((byCode, i) => [...byCode].map(([code, runs]) => {
          const bin = binOf(code);
          return (
            <g key={`${i}-${code}`} data-code={code} data-bin={bin}
              data-state={code === selected ? "selected" : code === hover ? "hover" : undefined}
              className={styles.heatRegion}
              fill={bin === "insufficient" ? `url(#${id}-hatch)` : undefined}
              onMouseEnter={() => setHover(code)}
              onClick={() => onSelect(code)}>
              {runs.map((r, j) => <rect key={j} x={r.x} y={r.y} width={r.length} height={1} />)}
            </g>
          );
        }))}
        <rect x={0} y={0} width={width} height={height} fill={`url(#${id}-grid)`} pointerEvents="none" />
      </svg>
      <p className={styles.mapName} aria-hidden="true">
        {shown ? <><strong>{nameOf(shown)}</strong> <span>{label(shown)}</span></> : "Señale o toque un territorio"}
      </p>
    </div>
  );
}
