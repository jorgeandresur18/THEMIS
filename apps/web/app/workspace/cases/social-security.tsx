"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import type { components } from "../../../lib/api-types";
import { coverage } from "./coverage";
import styles from "./cases.module.css";

type WorkPeriod = components["schemas"]["WorkPeriod"];
type AffiliationPeriod = components["schemas"]["AffiliationPeriod"];
type Collection = "work-periods" | "affiliation-periods";
const statuses = {
  declared: "Cobertura declarada",
  no_evidence: "Sin evidencia de cobertura declarada",
  indeterminate: "Cobertura indeterminada por fechas desconocidas",
};

// Common synthetic daily domain with inclusive civil days (America/Guayaquil), as published by the API.
export function SocialSecurity({ caseId, csrfCookie, work, affiliation, dateMin, dateMax }: {
  caseId: string;
  csrfCookie: string;
  work: WorkPeriod[];
  affiliation: AffiliationPeriod[];
  dateMin: string;
  dateMax: string;
}) {
  const [asOf, setAsOf] = useState("");
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");
  const [failed, setFailed] = useState(false);
  const router = useRouter();
  const preview = asOf ? coverage(work, affiliation, asOf) : null;

  async function save(collection: Collection, method: string, id?: string, body?: object) {
    if (pending) return false;
    setPending(true);
    setMessage("");
    const prefix = `${csrfCookie}=`;
    const csrf = document.cookie.split("; ").find((cookie) => cookie.startsWith(prefix))?.slice(prefix.length);
    try {
      const path = id ? `${collection}/${id}` : collection;
      const response = await fetch(`/api/v1/cases/${caseId}/${path}`, {
        method,
        cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf ?? "" },
        body: body ? JSON.stringify(body) : undefined,
      });
      setFailed(!response.ok);
      if (response.ok) {
        setMessage("Período actualizado.");
        router.refresh();
        return true;
      }
      if (response.status === 401) router.replace("/access");
      setMessage(response.status === 422
        ? `Revisa el orden de las fechas y que estén entre ${dateMin} y ${dateMax}.`
        : "No se pudo guardar el período. Verifica la sesión y vuelve a intentarlo.");
      return false;
    } catch {
      setFailed(true);
      setMessage("No se pudo contactar con la API.");
      return false;
    } finally {
      setPending(false);
    }
  }

  function form(collection: Collection, item?: WorkPeriod | AffiliationPeriod) {
    async function submit(event: FormEvent<HTMLFormElement>) {
      event.preventDefault();
      const element = event.currentTarget;
      const fields = new FormData(element);
      const payload = {
        start_date: String(fields.get("start_date") ?? "") || null,
        end_date: String(fields.get("end_date") ?? "") || null,
      };
      const body = collection === "affiliation-periods"
        ? { ...payload, declared_origin: fields.get("declared_origin") || null }
        : payload;
      if (await save(collection, item ? "PATCH" : "POST", item?.id, body) && !item) element.reset();
    }
    return <form onSubmit={submit} className={styles.form}>
      <fieldset disabled={pending}>
        <legend>{item ? "Rectificar período" : "Agregar período sintético"}</legend>
        {(["start_date", "end_date"] as const).map((name) => <label key={name}>
          {name === "start_date" ? "Inicio" : "Fin"}
          <input type="date" name={name} min={dateMin} max={dateMax} defaultValue={item?.[name] ?? ""} />
        </label>)}
        <p>Deja una fecha vacía si es desconocida. Los extremos son días incluidos: un período que termina el 31 de marzo y otro que empieza el 1 de abril no comparten días.</p>
        {collection === "affiliation-periods" && <label>Origen declarado
          <select name="declared_origin" defaultValue={item && "declared_origin" in item ? item.declared_origin ?? "" : ""}>
            <option value="">Desconocido</option>
            <option value="SYN-SELF-REPORT">Declaración sintética del trabajador</option>
          </select>
        </label>}
        <button type="submit">Guardar período</button>
      </fieldset>
    </form>;
  }

  function history(collection: Collection, title: string, items: (WorkPeriod | AffiliationPeriod)[]) {
    return <>
      <h3>{title}</h3>
      {form(collection)}
      {items.length === 0 ? <p>No hay períodos declarados.</p> : <ol className={styles.list}>
        {items.map((item) => <li key={`${item.id}:${item.revision}`}>
          <p>{item.start_date ?? "Inicio desconocido"} — {item.end_date ?? "Fin desconocido"} · Declarado</p>
          {"declared_origin" in item && <p>Origen: {item.declared_origin ?? "desconocido"}</p>}
          <p>{item.catalog_code} · v{item.catalog_version} · Revisión {item.revision} · Registro (UTC):{" "}
            <time dateTime={item.updated_at}>{item.updated_at}</time></p>
          <details><summary>Rectificar período</summary>{form(collection, item)}</details>
          <details><summary>Retirar período</summary>
            <button type="button" disabled={pending} onClick={() => save(collection, "DELETE", item.id)}>
              Confirmar retiro
            </button>
          </details>
        </li>)}
      </ol>}
    </>;
  }

  return <section aria-labelledby="social-security-heading">
    <h2 id="social-security-heading">Seguridad social</h2>
    <p>Los registros son simulados y declarados. La falta de evidencia no acredita falta de afiliación.</p>
    {message && <p role={failed ? "alert" : "status"}>{message}</p>}
    {history("work-periods", "Línea temporal laboral", work)}
    {history("affiliation-periods", "Historial de afiliación declarada", affiliation)}
    <h3>Cobertura declarada al corte</h3>
    <label>Fecha de corte inclusiva{" "}
      <input type="date" value={asOf} min={dateMin} max={dateMax} onChange={(event) => setAsOf(event.target.value)} />
    </label>
    <p>Compara las revisiones vigentes de los períodos. No reconstruye la información conocida en la fecha de corte.</p>
    {preview && <>
      {preview.incompleteWork && <p>Hay períodos laborales con fechas desconocidas que no se pueden delimitar.</p>}
      {preview.incompleteAffiliation && <p>Hay afiliaciones con fechas desconocidas; su alcance es indeterminado.</p>}
      {preview.segments.length === 0 ? <p>No hay tramos laborales delimitados para este corte.</p> : <ol>
        {preview.segments.map((segment) => <li key={segment.start}>
          {segment.start} — {segment.end} · {statuses[segment.status]}
        </li>)}
      </ol>}
    </>}
  </section>;
}
