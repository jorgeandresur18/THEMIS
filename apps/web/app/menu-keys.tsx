"use client";

import type { KeyboardEvent, ReactNode } from "react";

/** Navegación de menú con ↑ ↓ (y Inicio/Fin) entre los enlaces marcados con data-menu-item. */
export function MenuKeys({ className, children }: { className?: string; children: ReactNode }) {
  function onKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    const keys = ["ArrowDown", "ArrowUp", "Home", "End"];
    if (!keys.includes(event.key)) return;
    const items = [...event.currentTarget.querySelectorAll<HTMLElement>("[data-menu-item]")];
    const current = items.indexOf(document.activeElement as HTMLElement);
    if (!items.length) return;
    event.preventDefault();
    const next = event.key === "Home" ? 0
      : event.key === "End" ? items.length - 1
        : event.key === "ArrowDown" ? (current + 1) % items.length
          : (current - 1 + items.length) % items.length;
    items[next]?.focus();
  }
  return <div className={className} onKeyDown={onKeyDown}>{children}</div>;
}
