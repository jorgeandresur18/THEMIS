"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Choice } from "./choice";
import { Combobox } from "./combobox";
import {
  V18_DECLARABLE, V18_LABELS, describeAnswer, fromRoute, fromSelection, hitLabel, loadSnapshot,
  searchEntries, type EmployerAnswer, type EmployerRoute, type Hit, type Pin, type Snapshot,
} from "./employer";
import { PNR } from "./instrument";
import styles from "./prototype.module.css";

const ROUTES: readonly { code: Exclude<EmployerRoute, "selected">; label: string }[] = [
  { code: "particular", label: "Trabajo o trabajé para una persona particular" },
  { code: "not_found", label: "No encuentro la organización" },
  { code: "dont_know", label: "No sé quién es mi empleador" },
  { code: "not_identified", label: "Prefiero no identificar a mi empleador" },
  { code: "refused", label: "Prefiero no responder" },
];
const DECLARED_OPTIONS = [
  ...V18_DECLARABLE.map((code) => ({ code, label: V18_LABELS[code] })),
  { code: PNR, label: "Prefiero no responder" },
];

// Una descarga por página y por instantánea; solo en memoria (sin service worker ni almacenamiento).
const loads = new Map<string, Promise<Snapshot | null>>();
function cachedLoad(pin: Pin): Promise<Snapshot | null> {
  const key = `${pin.code}|${pin.fingerprint}`;
  if (!loads.has(key)) loads.set(key, loadSnapshot(pin));
  return loads.get(key)!;
}

/**
 * Ítem Q16 de la variante S1. La instantánea se pide al mostrar el ítem, elija o no la persona
 * buscar (AC28-19). La consulta vive en el combobox y la entrada candidata en este componente;
 * al confirmar o al salir del ítem se descartan, y hacia el formulario solo pasan los cuatro
 * códigos (AC28-21). Ante cualquier fallo de la instantánea quedan todas las demás rutas (AC28-25).
 */
export function EmployerSelector({ pin, labelledBy, answer, onAnswer }: {
  pin: Pin;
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
  const refocusSearch = useRef(false);
  useEffect(() => {
    if (candidate) confirmRef.current?.focus();
    else if (refocusSearch.current) {
      refocusSearch.current = false;
      searchRef.current?.querySelector("input")?.focus();
    }
  }, [candidate]);

  useEffect(() => {
    let current = true;
    void cachedLoad(pin).then((loaded) => { if (current) setSnapshot(loaded ?? "failed"); });
    return () => { current = false; };
  }, [pin]);

  const search = useCallback((query: string) => {
    if (typeof snapshot !== "object") return [];
    const found = searchEntries(snapshot, query);
    hits.current = new Map(found.map((hit) => [hit.entry.id, hit]));
    return found.map((hit) => ({ code: hit.entry.id, label: hitLabel(hit) }));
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
          <Combobox labelledBy={labelledBy} options={[]} value={undefined} onSelect={choose}
            placeholder="Nombre o identificador de la organización" search={search}
            instructions="Escriba al menos 3 letras o números y use las flechas para recorrer los resultados"
            emptyText="Sin resultados. Escriba al menos 3 letras o números del nombre, o el identificador completo. Si no la encuentra, elija «No encuentro la organización»." />
        </div>
      )}
      {candidate && (
        <div ref={confirmRef} tabIndex={-1} className={styles.callout} role="group" aria-label="Confirmar la organización">
          <p><strong>¿Es esta organización?</strong> {hitLabel(candidate)}</p>
          <p>Si la confirma, se enviará solo esto: {describeAnswer(fromSelection(candidate.entry))} El
            nombre y el identificador no se envían. Son los datos del listado sintético, no una comprobación.</p>
          <div className={styles.actions}>
            <button type="button" className={styles.btnPrimary} onClick={() => settle(fromSelection(candidate.entry))}>
              Sí, es esta
            </button>
            <button type="button" className={styles.btnSecondary} onClick={() => { refocusSearch.current = true; setCandidate(null); }}>
              No es esta
            </button>
          </div>
        </div>
      )}
      {answer?.route === "selected" && !candidate && (
        <p className={styles.help}>Organización confirmada. {describeAnswer(answer)}</p>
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
          <legend className={styles.prompt}>Si desea indicarlo, ¿qué tipo de organización es?</legend>
          <p className={styles.help}>Es opcional. Si no lo sabe, puede dejarlo sin marcar.</p>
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
