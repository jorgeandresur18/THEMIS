// 038: iconos 8-bit del explorador, con el mismo dibujo por bloques que app/pixel.tsx. Los grupos
// llevan además un símbolo propio para no depender solo del color.

import type { TierOrMissing } from "./model";

const GLYPHS = {
  up: ["...#...", "..###..", ".#####.", "#######", "..###..", "..###..", "..###.."],
  down: ["..###..", "..###..", "..###..", "#######", ".#####.", "..###..", "...#..."],
  equal: [".......", "#######", "#######", ".......", "#######", "#######", "......."],
  dash: [".......", ".......", ".......", "#.#.#.#", ".......", ".......", "......."],
  chart: ["#......", "#....##", "#....##", "#.##.##", "#.##.##", "#.##.##", "#######"],
  map: ["##..##.", "#.##.##", "#..#..#", "#..#..#", "#..#..#", "##.##.#", ".##..##"],
  list: ["#.#####", ".......", "#.#####", ".......", "#.#####", ".......", "#.#####"],
  compare: ["#..#..#", "#..#..#", "#..#.##", "##.#.##", "##.####", "#######", "#######"],
  close: ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"],
  plus: ["...#...", "...#...", "...#...", "#######", "...#...", "...#...", "...#..."],
  pin: [".###.", "#####", "##.##", "#####", ".###.", "..#..", "..#.."],
  back: ["..#....", ".##....", "#######", ".##....", "..#...."],
} as const;

export type GlyphName = keyof typeof GLYPHS;

function path(rows: readonly string[]): string {
  let d = "";
  rows.forEach((row, y) => [...row].forEach((c, x) => {
    if (c === "#") d += `M${x} ${y}h1v1h-1z`;
  }));
  return d;
}

export function Glyph({ name, className }: { name: GlyphName; className?: string }) {
  const rows = GLYPHS[name];
  return (
    <svg className={className} viewBox={`0 0 ${rows[0].length} ${rows.length}`} width="1em" height="1em"
      aria-hidden="true" focusable="false" shapeRendering="crispEdges">
      <path d={path(rows)} fill="currentColor" />
    </svg>
  );
}

export const TIER_GLYPH: Readonly<Record<TierOrMissing, GlyphName>> = {
  more: "up",
  indistinct: "equal",
  less: "down",
  insufficient: "dash",
};
