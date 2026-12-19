"use client";

import { useEffect, useRef, useState, type CSSProperties, type KeyboardEvent } from "react";
import { SIGILS, type Sigil } from "./module-sigils-data";
import { PixelText } from "./pixel";
import styles from "./module-sigils.module.css";

// Constelación 8-bit de los diez módulos de THEMIS, con forma de balanza, sobre la retícula de la
// portada. Tras la intro se traza en orden de fase (00 ATHENA a 09 ZEUS): los tramos punteados
// hacia cada estrella y después la estrella, fila a fila. En reposo queda tenue, quieta y sin nombres. Al pasar el puntero, tocar
// o enfocar con el teclado (flechas entre estrellas) se ilumina esa estrella y sus tramos, hace
// su gesto breve y aparece su nombre con la responsabilidad de la fase. Todo el trazado lo
// controla un único bucle de requestAnimationFrame; con movimiento reducido aparece ya trazada.

const UNIT = 12; // retícula de la portada
const SIZE = 56; // 28 celdas × 2 px
const WIDTH = 34 * UNIT;
const HEIGHT = 28 * UNIT;
const ROW_MS = 30;
const DOT_MS = 28;
const ANIM_MS = 1300;
const START_DELAY_MS = 500;

/**
 * La constelación forma una balanza, como Libra: ATHENA remata la columna, ATLAS es el fiel,
 * DIKE y HERMES los extremos del brazo, dos estrellas por platillo, MNEMOSYNE la columna y ZEUS
 * la base. Posición en unidades de la retícula y responsabilidad de cada fase (AGENTS §5).
 */
const STARS: readonly { x: number; y: number; phase: string; role: string }[] = [
  { x: 17, y: 1, phase: "00", role: "Arquitectura y planificación" },
  { x: 17, y: 8, phase: "01", role: "Infraestructura" },
  { x: 7, y: 8, phase: "02", role: "Núcleo funcional" },
  { x: 27, y: 8, phase: "03", role: "Ingeniería de datos" },
  { x: 3, y: 19, phase: "04", role: "Computación neutrosófica" },
  { x: 11, y: 19, phase: "05", role: "Inteligencia documental" },
  { x: 23, y: 19, phase: "06", role: "Explicaciones y contenido" },
  { x: 31, y: 19, phase: "07", role: "Ingeniería y calidad" },
  { x: 17, y: 17, phase: "08", role: "Investigación científica" },
  { x: 17, y: 25, phase: "09", role: "Integración y lanzamiento" },
];

/** Aristas [anterior, posterior] por fase: remate, brazo, cuerdas y fondo de platillos, columna y base. */
const EDGES: readonly (readonly [number, number])[] = [
  [0, 1], [1, 2], [1, 3], [2, 4], [2, 5], [4, 5], [3, 6], [3, 7], [6, 7], [1, 8], [8, 9],
];

/** Puntos de 3 px cada 9 px entre dos estrellas, sin entrar en ellas; alineados a 3 px. */
const SEGMENTS = EDGES.map(([a, b]) => {
  const from = STARS[a];
  const to = STARS[b];
  const ax = from.x * UNIT, ay = from.y * UNIT, bx = to.x * UNIT, by = to.y * UNIT;
  const length = Math.hypot(bx - ax, by - ay);
  const dots: [number, number][] = [];
  for (let d = SIZE / 2 + 8; d <= length - SIZE / 2 - 8; d += 9) {
    const t = d / length;
    dots.push([Math.round((ax + (bx - ax) * t) / 3) * 3 - 1, Math.round((ay + (by - ay) * t) / 3) * 3 - 1]);
  }
  return dots;
});

function rowPath(spans: readonly (readonly [number, number])[], y: number): string {
  return spans.map(([x, w]) => `M${x} ${y}h${w}v1h-${w}z`).join("");
}

function rowsOf(sigil: Sigil): [number, number] {
  const top = sigil.rows.findIndex((r) => r.length > 0);
  const bottom = sigil.rows.length - [...sigil.rows].reverse().findIndex((r) => r.length > 0);
  return [top, bottom];
}

function Extras({ sigil }: { sigil: Sigil }) {
  const [top] = rowsOf(sigil);
  if (sigil.name === "ATHENA") {
    return (
      <g className={styles.lids} fill={sigil.color}>
        <rect x={7} y={top + 5} width={6} height={5} />
        <rect x={15} y={top + 5} width={6} height={5} />
      </g>
    );
  }
  if (sigil.name === "ATLAS") {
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
  const [active, setActive] = useState<number | null>(null);
  const [focusable, setFocusable] = useState(0);
  const stars = useRef<(SVGSVGElement | null)[]>([]);
  const clips = useRef<(SVGRectElement | null)[]>([]);
  const scans = useRef<(SVGRectElement | null)[]>([]);
  const dots = useRef<(SVGRectElement | null)[][]>(SEGMENTS.map(() => []));
  const items = useRef<(HTMLSpanElement | null)[]>([]);
  const timers = useRef<number[]>([]);

  function play(i: number) {
    const svg = stars.current[i];
    if (!svg || svg.dataset.anim || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    svg.dataset.anim = "";
    timers.current.push(window.setTimeout(() => { delete svg.dataset.anim; }, ANIM_MS));
  }

  useEffect(() => {
    const pending = timers.current;
    const reveal = (i: number, rows: number) => {
      clips.current[i]?.setAttribute("height", String(rows));
      const scan = scans.current[i];
      if (scan) {
        scan.setAttribute("y", String(Math.max(0, rows - 1)));
        scan.style.visibility = rows > 0 && rows < 28 ? "visible" : "hidden";
      }
    };
    const dot = (s: number, n: number) => { const el = dots.current[s][n]; if (el) el.style.visibility = "visible"; };
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      SIGILS.forEach((_, i) => reveal(i, 28));
      SEGMENTS.forEach((seg, s) => seg.forEach((_, n) => dot(s, n)));
      return;
    }

    // Plan: los tramos que llegan a la estrella desde estrellas ya trazadas y después la estrella,
    // fila a fila.
    type Step = { kind: "dots"; index: number; start: number; count: number } | { kind: "star"; index: number; start: number; top: number; bottom: number };
    const plan: Step[] = [];
    let at = 0;
    SIGILS.forEach((sigil, i) => {
      EDGES.forEach(([, b], s) => {
        if (b !== i) return;
        const count = SEGMENTS[s].length;
        plan.push({ kind: "dots", index: s, start: at, count });
        at += count * DOT_MS;
      });
      const [top, bottom] = rowsOf(sigil);
      plan.push({ kind: "star", index: i, start: at, top, bottom });
      at += (bottom - top) * ROW_MS + 120;
    });

    let frame = 0;
    const run = () => {
      const began = performance.now();
      const shown = SEGMENTS.map(() => 0);
      const done = new Set<number>();
      const step = (now: number) => {
        const t = now - began;
        for (const s of plan) {
          if (t < s.start) continue;
          if (s.kind === "dots") {
            const n = Math.min(s.count, Math.floor((t - s.start) / DOT_MS) + 1);
            while (shown[s.index] < n) dot(s.index, shown[s.index]++);
          } else if (!done.has(s.index)) {
            const end = s.start + (s.bottom - s.top) * ROW_MS;
            if (t >= end) { reveal(s.index, 28); done.add(s.index); play(s.index); }
            else reveal(s.index, s.top + Math.floor((t - s.start) / ROW_MS) + 1);
          }
        }
        if (done.size < SIGILS.length) frame = requestAnimationFrame(step);
      };
      frame = requestAnimationFrame(step);
    };

    const html = document.documentElement;
    let observer: MutationObserver | null = null;
    const ready = () => html.dataset.intro !== "play";
    const begin = () => { pending.push(window.setTimeout(run, START_DELAY_MS)); };
    if (ready()) begin();
    else {
      observer = new MutationObserver(() => { if (ready()) { observer?.disconnect(); observer = null; begin(); } });
      observer.observe(html, { attributes: true, attributeFilter: ["data-intro"] });
    }
    return () => {
      observer?.disconnect();
      cancelAnimationFrame(frame);
      pending.forEach((t) => window.clearTimeout(t));
    };
  }, []);

  function enter(i: number) {
    setActive(i);
    play(i);
  }

  function onKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    const moves: Record<string, number> = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    let next: number | undefined;
    if (event.key in moves) next = ((active ?? focusable) + moves[event.key] + STARS.length) % STARS.length;
    if (event.key === "Home") next = 0;
    if (event.key === "End") next = STARS.length - 1;
    if (next === undefined) return;
    event.preventDefault();
    setFocusable(next);
    items.current[next]?.focus();
  }

  const lit = (s: number) => active !== null && EDGES[s].includes(active);

  return (
    <div className={styles.constellation} style={{ width: WIDTH, height: HEIGHT }} data-active={active ?? undefined}>
      <svg className={styles.sky} width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        aria-hidden="true" focusable="false" shapeRendering="crispEdges">
        {SEGMENTS.map((seg, s) => (
          <g key={s} className={styles.segment} data-lit={lit(s) || undefined}>
            {seg.map(([x, y], n) => (
              <rect key={n} ref={(el) => { dots.current[s][n] = el; }} x={x} y={y} width={3} height={3}
                style={{ visibility: "hidden" }} />
            ))}
          </g>
        ))}
        {SIGILS.map((sigil, i) => (
          <svg key={sigil.name} ref={(el) => { stars.current[i] = el; }}
            x={STARS[i].x * UNIT - SIZE / 2} y={STARS[i].y * UNIT - SIZE / 2} width={SIZE} height={SIZE}
            viewBox="0 0 28 28" overflow="visible"
            className={`${styles.star} ${styles[sigil.name.toLowerCase()] ?? ""}`}
            data-lit={active === i || undefined} style={{ color: sigil.color }}>
            <clipPath id={`sigil-clip-${i}`}>
              <rect ref={(el) => { clips.current[i] = el; }} x={-4} y={0} width={36} height={0} />
            </clipPath>
            <g clipPath={`url(#sigil-clip-${i})`}>
              <g className={styles.body}>
                <path fill={sigil.color} d={sigil.rows.map((spans, y) => rowPath(spans, y)).join("")} />
                <Extras sigil={sigil} />
              </g>
            </g>
            <rect ref={(el) => { scans.current[i] = el; }} className={styles.scan} x={0} y={0} width={28} height={1}
              fill={sigil.color} style={{ visibility: "hidden" }} />
          </svg>
        ))}
      </svg>
      <div role="list" aria-label="Módulos de THEMIS" className={styles.items} onKeyDown={onKeyDown}>
        {SIGILS.map((sigil, i) => (
          <span key={sigil.name} role="listitem" ref={(el) => { items.current[i] = el; }}
            tabIndex={i === focusable ? 0 : -1} aria-label={`${sigil.name}, fase ${STARS[i].phase}: ${STARS[i].role}`}
            className={styles.hit} data-lit={active === i || undefined}
            style={{ left: STARS[i].x * UNIT - SIZE / 2, top: STARS[i].y * UNIT - SIZE / 2, "--star": sigil.color } as CSSProperties}
            onPointerEnter={() => enter(i)} onPointerLeave={() => setActive((a) => (a === i ? null : a))}
            onFocus={() => { setFocusable(i); enter(i); }} onBlur={() => setActive((a) => (a === i ? null : a))}>
            <span className={styles.label} aria-hidden="true">
              <PixelText text={sigil.name} className={styles.name} />
              <span className={styles.role}>{STARS[i].phase} · {STARS[i].role}</span>
            </span>
          </span>
        ))}
      </div>
    </div>
  );
}
