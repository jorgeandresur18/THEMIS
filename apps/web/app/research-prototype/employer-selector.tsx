"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Choice } from "./choice";
import { Combobox } from "./combobox";
import {
  ROUTE_LABELS, V18_DECLARABLE, V18_LABELS, describeAnswer, fromRoute, fromSelection, hitDetail,
  isH11, loadSnapshot, MORE_RESULTS_TEXT, searchPage, sentSummary, syntheticSearchHint,
  type EmployerAnswer, type EmployerRoute, type Hit, type Pin, type Snapshot,
} from "./employer";
import { EMPLOYER_TYPE_PROMPT, NS, PNR } from "./instrument";
import styles from "./prototype.module.css";

const ROUTES = (["particular", "not_found", "dont_know", "not_identified", "refused"] as const)
  .map((code) => ({ code, label: ROUTE_LABELS[code] }));
// «No sé» y «Prefiero no responder» son respuestas declaradas (NS, PNR); dejar el tipo sin marcar
// es una omisión (OM), conforme al diccionario vigente (R10B-09).
const DECLARED_OPTIONS = [
  ...V18_DECLARABLE.map((code) => ({ code, label: V18_LABELS[code] })),
  { code: NS, label: "No sé" },
  { code: PNR, label: "Prefiero no responder" },
];

// Una descarga por página y por instantánea; solo en memoria (sin service worker ni almacenamiento).
const loads = new Map<string, Promise<Snapshot | null>>();
function cachedLoad(pin: Pin, published = false): Promise<Snapshot | null> {
  const key = `${pin.code}|${pin.fingerprint}|${published}`;
  if (!loads.has(key)) loads.set(key, loadSnapshot(pin, undefined, undefined, published));
  return loads.get(key)!;
}

/** 026: descarga anticipada en la misma caché; el ítem Q16 la reutiliza sin volver a pedirla. */
export function prefetchSnapshot(pin: Pin, published = false): void {
  void cachedLoad(pin, published);
}

/**
 * Ítem Q16 de la variante S1. La instantánea se pide al mostrar el ítem, elija o no la persona
 * buscar (AC28-19). La consulta vive en el combobox y la entrada candidata en este componente;
 * al confirmar o al salir del ítem se descartan, y hacia el formulario solo pasan los cuatro
 * códigos (AC28-21). Ante cualquier fallo de la instantánea quedan todas las demás rutas (AC28-25).
 */
export function EmployerSelector({ pin, labelledBy, answer, onAnswer, reference = false, published = false }: {
  pin: Pin;
  /** 050: la página declara el acta de publicación del catálogo H11 (THEMIS_H11_PUBLICATION_ACT). */
  published?: boolean;
  /** 029 (ADR-0031): la selección confirmada lleva el RUC para la referencia interna. */
  reference?: boolean;
  labelledBy: string;
  answer: EmployerAnswer | null;
  onAnswer: (answer: EmployerAnswer | null) => void;
}) {
  const [snapshot, setSnapshot] = useState<Snapshot | "loading" | "failed">("loading");
  const [candidate, setCandidate] = useState<Hit | null>(null);
  const hits = useRef(new Map<string, Hit>());
  // Teclado: la confirmación sustituye al buscador, así que el foco pasa a ella y vuelve al
  // buscador si la persona la rechaza.
  const confirmRef = useRef<HTMLDivElement>(null);
  const searchRef = useRef<HTMLDivElement>(null);
  const confirmedRef = useRef<HTMLParagraphElement>(null);
  const refocus = useRef<"search" | "confirmed" | null>(null);
  useEffect(() => {
    if (candidate) confirmRef.current?.focus();
    else if (refocus.current === "search") searchRef.current?.querySelector("input")?.focus();
    // R10B-05: tras confirmar, el foco pasa al aviso de la organización confirmada.
    else if (refocus.current === "confirmed") confirmedRef.current?.focus();
    refocus.current = null;
  }, [candidate]);

  useEffect(() => {
    let current = true;
    void cachedLoad(pin, published).then((loaded) => { if (current) setSnapshot(loaded ?? "failed"); });
    return () => { current = false; };
  }, [pin, published]);

  const search = useCallback((query: string) => {
    if (typeof snapshot !== "object") return { options: [], more: false };
    const { hits: found, more } = searchPage(snapshot, query);
    hits.current = new Map(found.map((hit) => [hit.entry.id, hit]));
    // 030: el nombre en la primera línea y el resto de datos en una segunda, más tenue.
    return { options: found.map((hit) => ({ code: hit.entry.id, label: hit.entry.name, detail: hitDetail(hit) || undefined })), more };
  }, [snapshot]);

  function choose(id: string) {
    setCandidate(hits.current.get(id) ?? null);
    hits.current = new Map();
  }

  function settle(next: EmployerAnswer | null) {
    setCandidate(null);
    onAnswer(next);
  }

  const declaring = answer?.route === "not_found" || answer?.route === "not_identified";
  const hint = syntheticSearchHint(pin);

  return (
    <>
      {snapshot === "loading" && <p role="status" className={styles.help}>Cargando el listado de organizaciones…</p>}
      {snapshot === "failed" && (
        <p role="status" className={styles.callout}>
          El listado de organizaciones no está disponible. Puede elegir una de las otras opciones.
        </p>
      )}
      {typeof snapshot === "object" && !candidate && (
        <div ref={searchRef}>
          {hint && <p className={styles.help}>{hint}</p>}
          <Combobox labelledBy={labelledBy} options={[]} value={undefined} onSelect={choose}
            placeholder="Nombre o identificador de la organización" search={search}
            instructions="Escriba al menos 3 letras o números y use las flechas para recorrer los resultados"
            emptyText="Sin resultados. Escriba al menos 3 letras o números del nombre, o el identificador completo. Si no la encuentra, elija «No encuentro la organización»."
            moreText={MORE_RESULTS_TEXT} />
        </div>
      )}
      {candidate && (
        <div ref={confirmRef} tabIndex={-1} className={styles.callout} role="group" aria-label="Confirmar la organización">
          {/* R10B-04: la confirmación solo muestra lo que se enviará, nunca el nombre. */}
          {/* 030: lo que se envía, en lista, para leerlo de un vistazo (mismo texto). */}
          <p><strong>Si confirma la organización que eligió, se enviará solo esto:</strong></p>
          <ul className={styles.sentList}>
            {sentSummary(fromSelection(candidate.entry), reference).split("; ").map((part) => <li key={part}>{part}</li>)}
          </ul>
          {/* 025-E (H-2): el catálogo H11 no es sintético. */}
          <p>{reference ? "El nombre no se envía, y THEMIS no guarda el RUC." : "El nombre y el identificador no se envían."} {isH11(pin)
            ? "Son datos del Catastro RUC del SRI, no una comprobación."
            : "Son datos del listado sintético, no una comprobación."} Mientras no confirme, no se
            registra ninguna organización.</p>
          <div className={styles.actions}>
            <button type="button" className={styles.btnPrimary}
              onClick={() => { refocus.current = "confirmed"; settle(fromSelection(candidate.entry)); }}>
              Sí, confirmar
            </button>
            <button type="button" className={styles.btnSecondary} onClick={() => { refocus.current = "search"; setCandidate(null); }}>
              No, volver a buscar
            </button>
          </div>
        </div>
      )}
      {answer?.route === "selected" && !candidate && (
        <p ref={confirmedRef} tabIndex={-1} className={styles.help}>{describeAnswer(answer, reference)}</p>
      )}
      {typeof snapshot === "object" && !candidate && <p className={styles.otherLabel} aria-hidden="true">O bien:</p>}
      <div className={styles.choices}>
        {ROUTES.map((route) => (
          <Choice key={route.code} type="radio" name="Q16-route" option={route}
            checked={answer?.route === route.code} onChange={() => settle(fromRoute(route.code))} />
        ))}
      </div>
      {declaring && (
        <fieldset className={styles.question}>
          <legend className={styles.prompt}>{EMPLOYER_TYPE_PROMPT}</legend>
          <p className={styles.help}>Es opcional. Si lo deja sin marcar, se registra como no indicado.</p>
          <div className={styles.choices}>
            {DECLARED_OPTIONS.map((option) => (
              <Choice key={option.code} type="radio" name="Q16-type" option={option}
                checked={answer.V18 === option.code}
                onChange={() => settle(fromRoute(answer.route as Exclude<EmployerRoute, "selected">, option.code))} />
            ))}
          </div>
        </fieldset>
      )}
    </>
  );
}
