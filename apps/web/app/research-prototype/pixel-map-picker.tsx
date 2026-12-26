"use client";

import { useId, useMemo, useState } from "react";
import { runsOf, type PixelGrid } from "./pixel-map";
import styles from "./prototype.module.css";

interface Layer {
  readonly grid: PixelGrid;
  readonly x: number;
  readonly y: number;
  /** Rótulo del recuadro (Galápagos). */
  readonly caption?: string;
}

/**
 * Mapa de píxeles para señalar una provincia o un cantón. Es solo una ayuda para el puntero: está
 * oculto a los lectores de pantalla porque la búsqueda por nombre, justo debajo, ofrece las mismas
 * opciones de forma accesible. Al pasar o tocar se muestra el nombre; al hacer clic se elige.
 */
export function PixelMapPicker({ layers, selectable, selected, nameOf, onSelect, hint }: {
  layers: readonly Layer[];
  /** Códigos que se pueden elegir en esta pregunta. */
  selectable: ReadonlySet<string>;
  selected: string | undefined;
  nameOf: (code: string) => string | undefined;
  onSelect: (code: string) => void;
  hint: string;
}) {
  const pattern = `${useId().replace(/:/g, "")}-grid`;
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
  const shownName = shown ? nameOf(shown) : undefined;

  return (
    <div className={styles.map}>
      <p className={styles.mapHint} aria-hidden="true">{hint}</p>
      <svg viewBox={`-0.5 -0.5 ${width + 1} ${height + 1}`} className={styles.mapSvg} aria-hidden="true"
        focusable="false" shapeRendering="crispEdges" onMouseLeave={() => setHover(null)}>
        <defs>
          <pattern id={pattern} width="1" height="1" patternUnits="userSpaceOnUse">
            <path d="M 1 0 L 0 0 0 1" fill="none" className={styles.mapGridLine} strokeWidth="0.12" />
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
          const can = selectable.has(code);
          // Cuatro tonos alternos para distinguir regiones vecinas (no codifican ningún valor).
          const tone = layers[i].grid.legend.indexOf(code) % 4;
          return (
            <g key={`${i}-${code}`} data-code={code} data-tone={tone}
              data-state={code === selected ? "selected" : code === hover ? "hover" : can ? undefined : "off"}
              className={styles.mapRegion}
              onMouseEnter={() => setHover(code)}
              onClick={() => { if (can) onSelect(code); }}>
              {runs.map((r, j) => <rect key={j} x={r.x} y={r.y} width={r.length} height={1} />)}
            </g>
          );
        }))}
        <rect x={0} y={0} width={width} height={height} fill={`url(#${pattern})`} pointerEvents="none" />
      </svg>
      <p className={styles.mapName} aria-hidden="true">
        {shownName ? <><span>{shown === selected && !hover ? "Elegida:" : "Señalada:"}</span> <strong>{shownName}</strong></> : " "}
      </p>
    </div>
  );
}
