"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { dateOptions, modalities, type Case, type CaseFields, type CompanyPage } from "./model";
import styles from "./cases.module.css";

export function CaseForm({ companies, csrfCookie, current }: {
  companies: CompanyPage["items"] | null;
  csrfCookie: string;
  current?: Case;
}) {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const values: CaseFields = {
      company_id: String(data.get("company_id") ?? "") || null,
      declared_modality: data.get("declared_modality") as CaseFields["declared_modality"],
      start_date: String(data.get("start_date") ?? "") || null,
      end_date: String(data.get("end_date") ?? "") || null,
    };
    if (!companies) delete values.company_id;
    if (current) {
      for (const field of ["company_id", "declared_modality", "start_date", "end_date"] as const) {
        if (values[field] === current[field]) delete values[field];
      }
      if (!Object.keys(values).length) {
        setError("No hay cambios por guardar.");
        return;
      }
    }
    const prefix = `${csrfCookie}=`;
    const csrf = document.cookie.split("; ").find((part) => part.startsWith(prefix))?.slice(prefix.length);
    setPending(true);
    setError("");
    try {
      const response = await fetch(`/api/v1/cases${current ? `/${current.id}` : ""}`, {
        method: current ? "PATCH" : "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf ?? "" },
        body: JSON.stringify(values),
        cache: "no-store",
      });
      if (response.status === 401) router.replace("/access");
      else if (response.status === 403) setError("La solicitud no está autorizada. Revisa tu sesión.");
      else if (response.status === 404) setError("El expediente ya no está disponible.");
      else if (response.status === 422) setError("Selecciona opciones del catálogo y revisa el orden de las fechas.");
      else if (!response.ok) setError("No se pudo guardar el expediente. Intenta de nuevo.");
      else if (current) router.refresh();
      else {
        const created: Case = await response.json();
        router.push(`/workspace/cases/${created.id}`);
      }
    } catch {
      setError("No se pudo contactar con la API.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form onSubmit={save} className={styles.form}>
      <fieldset disabled={pending}>
        <legend>{current ? "Rectificar datos simulados" : "Nuevo expediente sintético"}</legend>
        <label>Sociedad sintética (opcional)
          <select name="company_id" defaultValue={current?.company_id ?? ""} disabled={!companies}>
            <option value="">Sin sociedad asociada</option>
            {companies?.map((company) => <option key={company.id} value={company.id}>
              {company.legal_name} · {company.tax_id}
            </option>)}
          </select>
        </label>
        {!companies && <p role="status">El directorio no está disponible para cambiar la sociedad.</p>}
        <label>Modalidad declarada
          <select name="declared_modality" defaultValue={current?.declared_modality ?? "unknown"}>
            {Object.entries(modalities).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select>
        </label>
        {(["start_date", "end_date"] as const).map((field) => (
          <label key={field}>{field === "start_date" ? "Inicio simulado" : "Fin simulado"}
            <select name={field} defaultValue={current?.[field] ?? ""}>
              <option value="">Sin fecha declarada</option>
              {dateOptions.map((day) => <option key={day} value={day}>{day}</option>)}
            </select>
          </label>
        ))}
        <button type="submit">{pending ? "Guardando…" : current ? "Guardar cambios" : "Crear expediente"}</button>
      </fieldset>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
