"use client";

import { useEffect, useId, useMemo, useState, type KeyboardEvent } from "react";
import { PixelIcon } from "../pixel";
import { enterAction, filterOptions, type SearchOption } from "./search";
import styles from "./prototype.module.css";

/** Resultado de una búsqueda propia: las opciones mostradas y si quedan más sin mostrar. */
export interface SearchResult {
  readonly options: readonly SearchOption[];
  readonly more: boolean;
}

/**
 * Combobox con lista (patrón WAI-ARIA «combobox» con «listbox»). La consulta vive solo en el
 * estado del componente: nunca se guarda ni se envía, y elegir una opción solo entrega su código.
 */
export function Combobox({ labelledBy, options, value, onSelect, placeholder, search, emptyText, instructions, moreText }: {
  labelledBy: string;
  options: readonly SearchOption[];
  value: string | undefined;
  onSelect: (code: string) => void;
  placeholder: string;
  /** Búsqueda propia (selector de organización, HER-10b); también local y solo en memoria. */
  search?: (query: string) => SearchResult;
  emptyText?: string;
  instructions?: string;
  /** Aviso cuando la búsqueda propia corta los resultados (024-F.19). */
  moreText?: string;
}) {
  const base = useId();
  const inputId = `${base}-input`;
  const listId = `${base}-list`;
  const hintId = `${base}-hint`;
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);

  const selected = options.find((o) => o.code === value);
  const { options: results, more } = useMemo(
    () => (search ? search(query) : { options: filterOptions(options, query), more: false }),
    [options, query, search],
  );
  const optionId = (i: number) => `${base}-opt-${i}`;

  useEffect(() => {
    if (open && active >= 0) document.getElementById(optionId(active))?.scrollIntoView({ block: "nearest" });
  });

  function show(index?: number) {
    setOpen(true);
    const current = results.findIndex((o) => o.code === value);
    setActive(index ?? (current >= 0 ? current : 0));
  }

  function close() {
    setOpen(false);
    setActive(-1);
    setQuery("");
  }

  function choose(option: SearchOption) {
    onSelect(option.code);
    close();
  }

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    const last = results.length - 1;
    switch (event.key) {
      case "ArrowDown":
        event.preventDefault();
        if (!open) show();
        else setActive((i) => (i >= last ? 0 : i + 1));
        break;
      case "ArrowUp":
        event.preventDefault();
        if (!open) show(last);
        else setActive((i) => (i <= 0 ? last : i - 1));
        break;
      case "Home":
        if (open && results.length) { event.preventDefault(); setActive(0); }
        break;
      case "End":
        if (open && results.length) { event.preventDefault(); setActive(last); }
        break;
      case "Enter": {
        const action = enterAction(open, active, results.length, search !== undefined);
        if (action !== "pass") event.preventDefault();
        if (action === "choose") choose(results[active]);
        break;
      }
      case "Escape":
        if (open || query) { event.preventDefault(); close(); }
        break;
      case "Tab":
        if (open) close();
        break;
    }
  }

  const shown = open ? query : query || selected?.label || "";
  const count = results.length;

  return (
    <div className={styles.combo}>
      <label id={`${base}-label`} htmlFor={inputId} className={styles.comboLabel}>
        {instructions ?? "Escriba para buscar o use las flechas para ver la lista"}
      </label>
      <div className={styles.comboAnchor}>
      <div className={styles.comboField} data-open={(open && count > 0) || undefined}>
        <span aria-hidden="true" className={styles.comboIcon}><PixelIcon name="search" /></span>
        <input
          id={inputId}
          type="text"
          role="combobox"
          aria-autocomplete="list"
          aria-expanded={open && count > 0}
          aria-controls={listId}
          aria-labelledby={`${labelledBy} ${base}-label`}
          aria-describedby={hintId}
          aria-activedescendant={open && active >= 0 ? optionId(active) : undefined}
          autoComplete="off"
          spellCheck={false}
          placeholder={placeholder}
          value={shown}
          onChange={(e) => { setQuery(e.target.value); setOpen(true); setActive(0); }}
          onClick={() => (open ? close() : show())}
          onKeyDown={onKeyDown}
          onBlur={close}
        />
        <button
          type="button"
          tabIndex={-1}
          aria-hidden="true"
          className={styles.comboToggle}
          onMouseDown={(e) => e.preventDefault()}
          onClick={() => (open ? close() : show())}
        >
          <PixelIcon name="caret" />
        </button>
      </div>
      <ul id={listId} role="listbox" aria-labelledby={labelledBy} className={styles.listbox} hidden={!open || !count}>
        {results.map((o, i) => (
          <li
            key={o.code}
            id={optionId(i)}
            role="option"
            aria-selected={o.code === value}
            data-active={i === active || undefined}
            className={styles.listOption}
            onMouseDown={(e) => e.preventDefault()}
            onMouseMove={() => setActive(i)}
            onClick={() => choose(o)}
          >
            <span className={styles.listCheck} aria-hidden="true">{o.code === value && <PixelIcon name="check" />}</span>
            {o.detail ? <span className={styles.listText}>{o.label}<span className={styles.listDetail}>{o.detail}</span></span> : o.label}
          </li>
        ))}
      </ul>
      </div>
      <p id={hintId} className={styles.comboHint}>
        {selected ? <>Elegida: <strong>{selected.label}</strong>. </> : "Sin respuesta elegida. "}
        La búsqueda no se envía.
      </p>
      {open && count > 0 && more && moreText && <p className={styles.comboHint}>{moreText}</p>}
      {open && !count && (
        <p className={styles.comboEmpty}>{emptyText ?? "Sin resultados. Pruebe otra palabra o elija una de las otras opciones."}</p>
      )}
      <p className={styles.sr} role="status" aria-live="polite">
        {open ? `${count} ${count === 1 ? "opción" : "opciones"} disponibles${more && moreText ? `. ${moreText}` : ""}` : ""}
      </p>
    </div>
  );
}
