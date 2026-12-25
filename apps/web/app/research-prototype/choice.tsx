"use client";

import { PixelIcon } from "../pixel";
import type { Option } from "./instrument";
import styles from "./prototype.module.css";

/** Tarjeta de opción (radio o casilla) común a los ítems del formulario y al selector. */
export function Choice({ type, name, option, checked, onChange, describedBy }: {
  type: "radio" | "checkbox";
  name: string;
  option: Option;
  checked: boolean;
  onChange: (checked: boolean) => void;
  describedBy?: string;
}) {
  return (
    <label className={styles.choice} data-kind={type}>
      <input type={type} name={name} value={option.code} checked={checked} className={styles.choiceInput}
        onChange={(e) => onChange(e.target.checked)} aria-describedby={describedBy} />
      <span className={styles.choiceMark} aria-hidden="true">
        {type === "checkbox" && <PixelIcon name="check" />}
      </span>
      <span className={styles.choiceText}>{option.label}</span>
    </label>
  );
}
