"use client";

import { useEffect, useState, type CSSProperties } from "react";
import { LOGO_BALANCE, LOGO_COLUMNS, LOGO_ROWS, LOGO_TEXT, decodeCells } from "./logo-cells";
import { LOGO_SRC } from "./themis-header";
import styles from "./splash.module.css";

// Construcción del logotipo por bloques al iniciar THEMIS: primero la balanza (de la base hacia
// arriba), después el texto (de izquierda a derecha) y, por último, la capa se retira con un
// fundido breve. Unos 1050 ms en total. Es solo CSS: termina aunque JavaScript no cargue, no
// bloquea la interacción (la capa no recibe puntero), se omite con movimiento reducido, se cierra
// con cualquier tecla o clic y se muestra una vez por carga de la aplicación.

const BALANCE_MS = 420;
const TEXT_START_MS = 380;
const TEXT_MS = 420;

let played = false;

function jitter(c: number, r: number): number {
  return ((c * 37 + r * 91) % 7) * 6;
}

const BLOCKS = [
  ...decodeCells(LOGO_BALANCE).map(([c, r]) => ({ c, r, d: ((LOGO_ROWS - 1 - r) / (LOGO_ROWS - 1)) * BALANCE_MS + jitter(c, r) })),
  ...decodeCells(LOGO_TEXT).map(([c, r]) => ({ c, r, d: TEXT_START_MS + ((c - 25) / (LOGO_COLUMNS - 26)) * TEXT_MS })),
];

export function Splash() {
  const [visible, setVisible] = useState(() => !played);

  useEffect(() => {
    played = true;
    if (!visible) return;
    const hide = () => setVisible(false);
    window.addEventListener("keydown", hide, { once: true });
    window.addEventListener("pointerdown", hide, { once: true });
    return () => {
      window.removeEventListener("keydown", hide);
      window.removeEventListener("pointerdown", hide);
    };
  }, [visible]);

  if (!visible) return null;
  return (
    <div className={styles.splash} aria-hidden="true"
      onAnimationEnd={(e) => { if (e.target === e.currentTarget) setVisible(false); }}>
      <div className={styles.logo} style={{ "--logo": `url(${LOGO_SRC})` } as CSSProperties}>
        {BLOCKS.map(({ c, r, d }) => (
          <span key={`${c}-${r}`} className={styles.block}
            style={{ "--c": c, "--r": r, "--d": `${Math.round(d)}ms` } as CSSProperties} />
        ))}
      </div>
    </div>
  );
}
