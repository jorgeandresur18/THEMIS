"use client";

import Image from "next/image";
import { useEffect, useRef } from "react";
import { LOGO_HEIGHT, LOGO_SRC, LOGO_WIDTH } from "./themis-header";
import styles from "./themis-mark.module.css";

// Logotipo de la portada con balanceo ocasional de la balanza. Son cuatro capas recortadas de la
// misma imagen (retícula de 93 × 16 celdas de logo-cells.ts): la parte fija (pilar, base y texto),
// el brazo, que gira sobre el pilar, y los dos platillos, que suben y bajan con él. El balanceo es
// breve y sutil, ocurre a intervalos aleatorios de 7 a 15 s y al pasar el puntero; nunca de forma
// continua. Con movimiento reducido no se anima.

const MIN_WAIT = 7000;
const MAX_WAIT = 15000;

export function ThemisMark({ className }: { className?: string }) {
  const root = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const element = root.current;
    if (!element || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let timer = 0;
    const sway = () => {
      if (element.dataset.sway) return;
      element.dataset.sway = "on";
    };
    const schedule = (wait: number) => {
      timer = window.setTimeout(() => { sway(); schedule(MIN_WAIT + Math.random() * (MAX_WAIT - MIN_WAIT)); }, wait);
    };
    const done = (event: AnimationEvent) => {
      if (event.animationName.includes("beam")) delete element.dataset.sway;
    };
    element.addEventListener("animationend", done);
    element.addEventListener("pointerenter", sway);
    // Primer balanceo poco después de que el logotipo aterriza.
    schedule(2200);
    return () => {
      window.clearTimeout(timer);
      element.removeEventListener("animationend", done);
      element.removeEventListener("pointerenter", sway);
    };
  }, []);

  const layer = (name: string) => (
    <Image key={name} src={LOGO_SRC} width={LOGO_WIDTH} height={LOGO_HEIGHT} alt="" aria-hidden="true"
      unoptimized priority className={`${styles.layer} ${styles[name]}`} />
  );

  return (
    <span ref={root} className={`${styles.mark} ${className ?? ""}`} role="img" aria-label="THEMIS" data-logo-target="">
      {["still", "beam", "left", "right"].map(layer)}
    </span>
  );
}
