// Tipografía e iconos pixelados de la identidad 8-bit. Solo para la marca, encabezados cortos,
// contadores e iconos: los textos, instrucciones y preguntas usan Outfit. Se dibujan como SVG de
// bloques, sin fuentes ni recursos externos; el texto real queda disponible para tecnologías de
// asistencia.

import type { CSSProperties } from "react";
import styles from "./pixel.module.css";

const GLYPHS: Record<string, readonly string[]> = {
  A: [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
  B: ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
  C: [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
  D: ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
  E: ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
  F: ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
  G: [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
  H: ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
  I: ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
  J: ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
  K: ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
  L: ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
  M: ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
  N: ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
  O: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
  P: ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
  Q: [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
  R: ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
  S: [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
  T: ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
  U: ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
  V: ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
  W: ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
  X: ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
  Y: ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
  Z: ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
  "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
  "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
  "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
  "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
  "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
  "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
  "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
  "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
  "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
  "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
  "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
  "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
  ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
  ",": [".....", ".....", ".....", ".....", ".....", "..#..", ".#..."],
  ":": [".....", "..#..", ".....", ".....", ".....", "..#..", "....."],
};

const MARKS: Record<string, readonly string[]> = {
  acute: ["...#.", "..#.."],
  tilde: [".##.#", "#..#."],
  diaeresis: [".....", ".#.#."],
};
const ACCENTED: Record<string, [string, string]> = {
  Á: ["A", "acute"], É: ["E", "acute"], Í: ["I", "acute"], Ó: ["O", "acute"], Ú: ["U", "acute"],
  Ñ: ["N", "tilde"], Ü: ["U", "diaeresis"],
};

const ADVANCE = 7; // 5 columnas de dibujo + 1 de engrosamiento + 1 de separación
const SPACE = 4;

/** Bloques de una matriz. Con `bold`, cada bloque se extiende una columna a la derecha. */
function cells(rows: readonly string[], x: number, y: number, bold = false): string {
  let d = "";
  rows.forEach((row, r) => [...row].forEach((c, i) => {
    if (c === "#") d += `M${x + i} ${y + r}h${bold ? 2 : 1}v1h-${bold ? 2 : 1}z`;
  }));
  return d;
}

function word(text: string, cap: number) {
  let x = 0;
  let d = "";
  for (const ch of text) {
    const [base, mark] = ACCENTED[ch] ?? [ch, undefined];
    const glyph = GLYPHS[base];
    if (!glyph) continue;
    d += cells(glyph, x, cap, true);
    if (mark) d += cells(MARKS[mark], x, 0, true);
    x += ADVANCE;
  }
  return { d, width: Math.max(x - 1, 1) };
}

/**
 * Texto corto en bloques, en mayúsculas, con trazo doble. Cada palabra es un bloque propio para
 * que el texto pueda pasar a la línea siguiente. El tamaño del bloque se fija con `--px`.
 */
export function PixelText({ text, className }: { text: string; className?: string }) {
  const upper = text.toLocaleUpperCase("es");
  const cap = [...upper].some((ch) => ch in ACCENTED) ? 2 : 0;
  const height = cap + 7;
  return (
    <span className={`${styles.text} ${className ?? ""}`} style={{ "--rows": height, "--space": SPACE } as CSSProperties}>
      {upper.split(/\s+/).filter(Boolean).map((w, i) => {
        const { d, width } = word(w, cap);
        return (
          <svg key={i} viewBox={`0 0 ${width} ${height}`} style={{ "--cols": width } as CSSProperties}
            aria-hidden="true" focusable="false" shapeRendering="crispEdges">
            <path d={d} fill="currentColor" />
          </svg>
        );
      })}
      <span className={styles.sr}>{text}</span>
    </span>
  );
}
const ICONS = {
  search: [".###...", "#...#..", "#...#..", "#...#..", ".###...", "....##.", ".....##"],
  caret: ["#####", ".###.", "..#.."],
  check: ["......#", ".....##", "#...##.", "##.##..", ".###...", "..#...."],
  alert: ["#", "#", "#", "#", ".", "#"],
  cursor: ["#..", "##.", "###", "##.", "#.."],
  form: ["..###..", "#######", "#.....#", "#.###.#", "#.....#", "#.###.#", "#.....#", "#######"],
  play: ["#......", "###....", "#####..", "#######", "#####..", "###....", "#......"],
  lock: ["..###..", ".#...#.", ".#...#.", "#######", "###.###", "###.###", "#######"],
  building: [".#####.", ".#.#.#.", ".#####.", ".#.#.#.", ".#####.", ".#.#.#.", "#######"],
  pulse: ["..#......", ".#.#.....", "#...#...#", ".....#.#.", "......#.."],
} as const;

export type PixelIconName = keyof typeof ICONS;

export function PixelIcon({ name, className }: { name: PixelIconName; className?: string }) {
  const rows = ICONS[name];
  const width = rows[0].length;
  return (
    <svg className={`${styles.icon} ${className ?? ""}`} viewBox={`0 0 ${width} ${rows.length}`}
      style={{ aspectRatio: `${width} / ${rows.length}` }}
      aria-hidden="true" focusable="false" shapeRendering="crispEdges">
      <path d={cells(rows, 0, 0)} fill="currentColor" />
    </svg>
  );
}
