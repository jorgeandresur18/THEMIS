"use client";

import { useCallback, useEffect, useRef, useState, type CSSProperties } from "react";
import { LOGO_BALANCE, LOGO_COLUMNS, LOGO_ROWS, LOGO_TEXT, decodeCells } from "./logo-cells";
import { LOGO_SRC } from "./themis-header";
import styles from "./splash.module.css";

// Intro de THEMIS, dibujada en un único lienzo (sin cientos de animaciones CSS):
//   1) la balanza se construye por bloques de la base hacia arriba y después el texto de
//      izquierda a derecha (unos 2 s);
//   2) destello breve del logotipo completo;
//   3) el logotipo vuela hasta su lugar en la portada mientras el fondo se disuelve en pasos, y
//      el menú entra en escalera.
// La línea de tiempo empieza cuando JavaScript está listo, así que las fases nunca se solapan.
// Cualquier tecla o clic la salta. Una vez por carga de la aplicación; se omite con movimiento
// reducido. Sin JavaScript, la capa muestra el logotipo estático y se retira sola (solo CSS).

const BALANCE_MS = 1100;
const TEXT_START_MS = 950;
const TEXT_MS = 1100;
const BUILT_MS = 2150;
const GLOW_MS = 650;
const FLY_MS = 900;

let played = false;

function jitter(c: number, r: number): number {
  return ((c * 37 + r * 91) % 7) * 12;
}

const BLOCKS = [
  ...decodeCells(LOGO_BALANCE).map(([c, r]) => ({ c, r, d: ((LOGO_ROWS - 1 - r) / (LOGO_ROWS - 1)) * BALANCE_MS + jitter(c, r) })),
  ...decodeCells(LOGO_TEXT).map(([c, r]) => ({ c, r, d: TEXT_START_MS + ((c - 25) / (LOGO_COLUMNS - 26)) * TEXT_MS + jitter(c, r) / 2 })),
].sort((a, b) => a.d - b.d);

function setIntro(state: "play" | "done") {
  document.documentElement.dataset.intro = state;
}

export function Splash() {
  const [visible, setVisible] = useState(() => !played);
  const overlay = useRef<HTMLDivElement>(null);
  const logo = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);

  const finish = useCallback(() => {
    setIntro("done");
    setVisible(false);
  }, []);

  useEffect(() => {
    played = true;
    if (!visible) {
      setIntro("done");
      return;
    }
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      finish();
      return;
    }
    const root = overlay.current;
    const box = logo.current;
    const surface = canvas.current;
    const context = surface?.getContext("2d");
    if (!root || !box || !surface || !context) {
      finish();
      return;
    }
    setIntro("play");
    root.dataset.js = "";

    let frame = 0;
    const timers: number[] = [];
    const image = new Image();

    const fly = () => {
      const from = box.getBoundingClientRect();
      const target = document.querySelector("[data-logo-target]")?.getBoundingClientRect();
      root.dataset.leaving = "";
      if (target && target.width > 0 && target.bottom > 0 && target.top < window.innerHeight) {
        box.style.transform =
          `translate(${target.left - from.left}px, ${target.top - from.top}px) scale(${target.width / from.width})`;
      }
      timers.push(window.setTimeout(finish, FLY_MS + 40));
    };

    const start = () => {
      const ratio = window.devicePixelRatio || 1;
      const { width, height } = box.getBoundingClientRect();
      surface.width = Math.round(width * ratio);
      surface.height = Math.round(height * ratio);
      context.imageSmoothingEnabled = false;
      const sw = image.naturalWidth / LOGO_COLUMNS;
      const sh = image.naturalHeight / LOGO_ROWS;
      const dw = surface.width / LOGO_COLUMNS;
      const dh = surface.height / LOGO_ROWS;
      const began = performance.now();
      let drawn = 0;
      const step = (now: number) => {
        const t = now - began;
        // Bloques enteros, con bordes redondeados al píxel para que no queden juntas.
        while (drawn < BLOCKS.length && BLOCKS[drawn].d <= t) {
          const { c, r } = BLOCKS[drawn++];
          const x = Math.floor(c * dw);
          const y = Math.floor(r * dh);
          context.drawImage(image, c * sw, r * sh, sw, sh, x, y, Math.ceil((c + 1) * dw) - x, Math.ceil((r + 1) * dh) - y);
        }
        if (t < BUILT_MS) {
          frame = requestAnimationFrame(step);
          return;
        }
        context.clearRect(0, 0, surface.width, surface.height);
        context.drawImage(image, 0, 0, surface.width, surface.height);
        box.dataset.built = "";
        timers.push(window.setTimeout(fly, GLOW_MS));
      };
      frame = requestAnimationFrame(step);
    };

    image.onload = start;
    image.onerror = finish;
    image.src = LOGO_SRC;

    window.addEventListener("keydown", finish, { once: true });
    window.addEventListener("pointerdown", finish, { once: true });
    return () => {
      cancelAnimationFrame(frame);
      timers.forEach((t) => window.clearTimeout(t));
      image.onload = null;
      window.removeEventListener("keydown", finish);
      window.removeEventListener("pointerdown", finish);
    };
  }, [visible, finish]);

  if (!visible) return null;
  return (
    <div ref={overlay} className={styles.splash} aria-hidden="true"
      onAnimationEnd={(e) => { if (e.target === e.currentTarget) finish(); }}>
      <div ref={logo} className={styles.logo} style={{ "--logo": `url(${LOGO_SRC})` } as CSSProperties}>
        <canvas ref={canvas} className={styles.canvas} />
      </div>
      <p className={styles.hint}>Pulse una tecla o haga clic para continuar</p>
    </div>
  );
}
