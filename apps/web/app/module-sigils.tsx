"use client";

import { useEffect, useId, useRef } from "react";
import { SIGILS, type Sigil } from "./module-sigils-data";
import styles from "./module-sigils.module.css";

// Iconos de los diez módulos sobre la retícula de la portada, muy tenues. Tras la intro se
// dibujan en orden de fase (00 ATHENA a 09 ZEUS), fila a fila como un barrido de pantalla, y al
// completarse cada uno hace una animación breve propia. Después, de vez en cuando, uno al azar la
// repite. Todo lo controla un único bucle de requestAnimationFrame. Decorativo (aria-hidden); con
// movimiento reducido se muestran ya dibujados y quietos.

const ROW_MS = 32;
const NEXT_GAP_MS = 260;
const ANIM_MS = 1400;
const START_DELAY_MS = 500;

function rowPath(spans: readonly (readonly [number, number])[], y: number): string {
  return spans.map(([x, w]) => `M${x} ${y}h${w}v1h-${w}z`).join("");
}

function firstRow(sigil: Sigil): number {
  return sigil.rows.findIndex((r) => r.length > 0);
}

function Extras({ sigil }: { sigil: Sigil }) {
  const top = firstRow(sigil);
  if (sigil.name === "ATHENA") {
    // Párpados sobre los huecos de los ojos: el búho parpadea.
    return (
      <g className={styles.lids} fill={sigil.color}>
        <rect x={7} y={top + 5} width={6} height={5} />
        <rect x={15} y={top + 5} width={6} height={5} />
      </g>
    );
  }
  if (sigil.name === "ATLAS") {
    // Luces de actividad de los tres servidores, en secuencia.
    return (
      <g className={styles.leds} fill="#f2f2f2">
        {[0, 5, 10].map((dy, i) => (
          <rect key={dy} x={19} y={top + 1 + dy} width={4} height={3} style={{ animationDelay: `${i * 160}ms` }} />
        ))}
      </g>
    );
  }
  return null;
}

export function ModuleSigils() {
  const base = useId().replace(/:/g, "");
  const items = useRef<(SVGSVGElement | null)[]>([]);
  const clips = useRef<(SVGRectElement | null)[]>([]);
  const scans = useRef<(SVGRectElement | null)[]>([]);

  useEffect(() => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const reveal = (i: number, rows: number) => {
      clips.current[i]?.setAttribute("height", String(rows));
      const scan = scans.current[i];
      if (scan) {
        scan.setAttribute("y", String(Math.max(0, rows - 1)));
        scan.style.visibility = rows > 0 && rows < 28 ? "visible" : "hidden";
      }
    };
    if (reduced) {
      SIGILS.forEach((_, i) => reveal(i, 28));
      return;
    }

    let frame = 0;
    const timers: number[] = [];
    const play = (i: number) => {
      const svg = items.current[i];
      if (!svg || svg.dataset.anim) return;
      svg.dataset.anim = "";
      timers.push(window.setTimeout(() => { delete svg.dataset.anim; }, ANIM_MS));
    };
    const idle = () => {
      timers.push(window.setTimeout(() => { play(Math.floor(Math.random() * SIGILS.length)); idle(); }, 8000 + Math.random() * 4000));
    };

    // Plan: cada icono empieza cuando termina el anterior, más una pausa corta.
    const plan: { start: number; end: number; top: number }[] = [];
    let at = 0;
    for (const sigil of SIGILS) {
      const top = firstRow(sigil);
      const last = sigil.rows.length - [...sigil.rows].reverse().findIndex((r) => r.length > 0);
      const duration = (last - top) * ROW_MS;
      plan.push({ start: at, end: at + duration, top });
      at += duration + NEXT_GAP_MS;
    }

    const run = () => {
      const began = performance.now();
      const done = new Set<number>();
      const step = (now: number) => {
        const t = now - began;
        plan.forEach(({ start, end, top }, i) => {
          if (done.has(i) || t < start) return;
          if (t >= end) {
            reveal(i, 28);
            done.add(i);
            play(i);
          } else {
            reveal(i, top + Math.floor((t - start) / ROW_MS) + 1);
          }
        });
        if (done.size < SIGILS.length) frame = requestAnimationFrame(step);
        else idle();
      };
      frame = requestAnimationFrame(step);
    };

    // Empieza después de la intro (data-intro="done"), o enseguida si no hubo intro.
    const html = document.documentElement;
    let observer: MutationObserver | null = null;
    const ready = () => html.dataset.intro !== "play";
    const begin = () => { timers.push(window.setTimeout(run, START_DELAY_MS)); };
    if (ready()) begin();
    else {
      observer = new MutationObserver(() => { if (ready()) { observer?.disconnect(); observer = null; begin(); } });
      observer.observe(html, { attributes: true, attributeFilter: ["data-intro"] });
    }
    return () => {
      observer?.disconnect();
      cancelAnimationFrame(frame);
      timers.forEach((t) => window.clearTimeout(t));
    };
  }, []);

  return (
    <div className={styles.sigils} aria-hidden="true">
      {SIGILS.map((sigil, i) => {
        const clip = `${base}-clip-${i}`;
        return (
          <svg key={sigil.name} ref={(el) => { items.current[i] = el; }} viewBox="0 0 28 28"
            className={`${styles.sigil} ${styles[sigil.name.toLowerCase()] ?? ""}`}
            shapeRendering="crispEdges" focusable="false" style={{ color: sigil.color }}>
            <clipPath id={clip}>
              <rect ref={(el) => { clips.current[i] = el; }} x={0} y={0} width={28} height={0} />
            </clipPath>
            <g clipPath={`url(#${clip})`}>
              <g className={styles.body}>
                <path fill={sigil.color} d={sigil.rows.map((spans, y) => rowPath(spans, y)).join("")} />
                <Extras sigil={sigil} />
              </g>
            </g>
            <rect ref={(el) => { scans.current[i] = el; }} className={styles.scan} x={0} y={0} width={28} height={1}
              fill={sigil.color} style={{ visibility: "hidden" }} />
          </svg>
        );
      })}
    </div>
  );
}
