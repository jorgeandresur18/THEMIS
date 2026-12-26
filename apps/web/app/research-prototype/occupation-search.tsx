"use client";

import { useCallback, useEffect, useState } from "react";
import { Combobox } from "./combobox";
import { loadOccupations } from "./custody";
import { OCCUPATION_SAVED, OCCUPATION_SEARCH, OCCUPATION_UNAVAILABLE } from "./instrument";
import {
  activateOccupations, occupationGroupName, searchOccupations, type OccupationCatalog,
} from "./occupation";
import type { SearchOption } from "./search";
import styles from "./prototype.module.css";

/**
 * Q4b (030, S1 v0.3): busca un título oficial de la CIUO 08 y entrega solo `ciuo_XX`, el subgrupo
 * principal del título. La consulta y el título elegido viven en este componente y se descartan
 * al salir de la pregunta; nunca se envían. Sin catálogo, quedan «No sé», «Prefiero no responder»
 * y dejar la pregunta en blanco.
 */
export function OccupationSearch({ labelledBy, value, onSelect, placeholder }: {
  labelledBy: string;
  value: string | undefined;
  onSelect: (code: string) => void;
  placeholder: string;
}) {
  const [catalog, setCatalog] = useState<OccupationCatalog | "loading" | "failed">("loading");
  const [chosen, setChosen] = useState<SearchOption | null>(null);

  useEffect(() => {
    let current = true;
    void loadOccupations().then((loaded) => {
      activateOccupations(loaded);
      if (current) setCatalog(loaded ?? "failed");
    });
    return () => { current = false; };
  }, []);

  const groupName = useCallback((group: string) => occupationGroupName(`ciuo_${group}`) ?? "", []);
  const search = useCallback((query: string) => {
    if (typeof catalog !== "object") return { options: [], more: false };
    const { hits, more } = searchOccupations(catalog, query);
    return {
      options: hits.map((h) => ({ code: `t${h.index}:ciuo_${h.group}`, label: h.title, detail: groupName(h.group) })),
      more,
    };
  }, [catalog, groupName]);

  if (catalog === "loading") return <p className={styles.help}>{OCCUPATION_SEARCH.loading}</p>;
  if (catalog === "failed") return <p className={styles.help}>{OCCUPATION_UNAVAILABLE}</p>;

  // Solo se conserva el título si sigue correspondiendo a la respuesta (p. ej., tras «No sé»).
  const shown = chosen && value && chosen.code.endsWith(`:${value}`) ? chosen : null;
  return (
    <>
      <Combobox labelledBy={labelledBy} options={shown ? [shown] : []} value={shown?.code}
        search={search} placeholder={placeholder}
        instructions={OCCUPATION_SEARCH.instructions}
        emptyText={OCCUPATION_SEARCH.empty}
        moreText={OCCUPATION_SEARCH.more}
        onSelect={(code) => {
          const group = code.slice(code.indexOf(":") + 1);
          setChosen({ code, label: titleOf(catalog, code), detail: occupationGroupName(group) });
          onSelect(group);
        }} />
      {value?.startsWith("ciuo_") && (
        <p className={styles.savedGroup}>
          {OCCUPATION_SAVED} <strong>{occupationGroupName(value) ?? value}</strong>
        </p>
      )}
      <p className={styles.attribution}>{catalog.attribution}</p>
    </>
  );
}

function titleOf(catalog: OccupationCatalog, code: string): string {
  const index = Number(code.slice(1, code.indexOf(":")));
  return catalog.titles[index]?.title ?? "";
}
