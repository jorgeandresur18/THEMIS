"use client";

import { useState } from "react";
import type { components } from "../../../lib/api-types";

type Schemas = components["schemas"];
type Source = Schemas["Source"];
type Batch = Schemas["ImportSummary"];
const statuses = { previewed: "Previsualizada", committed: "Confirmada", rejected: "Rechazada" };

export function ImportPanel({ initialSources, csrfCookie }: {
  initialSources: Source[];
  csrfCookie: string;
}) {
  const [sources, setSources] = useState(initialSources);
  const [version, setVersion] = useState(initialSources[0]?.versions[0]?.version ?? "");
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<Batch | null>(null);
  const [selected, setSelected] = useState<Batch | null>(null);
  const [errors, setErrors] = useState<Schemas["ImportError"][]>([]);
  const [history, setHistory] = useState<Schemas["ImportPage"] | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const source = sources[0];

  async function request(path: string, options?: RequestInit) {
    const prefix = `${csrfCookie}=`;
    const csrf = document.cookie.split("; ").find((part) => part.startsWith(prefix))?.slice(prefix.length);
    const headers = new Headers(options?.headers);
    if (options?.method === "POST") headers.set("X-CSRF-Token", csrf ?? "");
    return fetch(`/api/v1/admin/${path}`, { ...options, headers, cache: "no-store" });
  }

  async function execute(task: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await task();
    } catch {
      setMessage("No se pudo completar la consulta. Revisa tu sesión o vuelve a intentarlo.");
    } finally {
      setBusy(false);
    }
  }

  async function register() {
    const response = await request("sources", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: "SYN-DIRECTORY" }),
    });
    if (!response.ok) throw new Error();
    const item: Source = await response.json();
    setSources([item]);
    setVersion(item.versions[0]?.version ?? "");
  }

  async function show(batch: Batch) {
    setSelected(batch);
    setErrors([]);
    const response = await request(`imports/${batch.id}/errors`);
    if (!response.ok) throw new Error();
    const report: Schemas["ImportErrors"] = await response.json();
    setErrors(report.items);
  }

  async function loadHistory(page: number) {
    const response = await request(`imports?page=${page}`);
    if (!response.ok) throw new Error();
    setHistory(await response.json());
  }

  async function submit(dryRun: boolean) {
    if (!source || !file) return;
    const form = new FormData();
    form.set("file", file);
    form.set("source_id", source.id);
    form.set("source_version", version);
    form.set("dry_run", String(dryRun));
    setPreview(null);
    setSelected(null);
    setErrors([]);
    const response = await request("imports", { method: "POST", body: form });
    if (!response.ok) {
      const location = response.headers.get("Location");
      const id = location?.split("/").pop();
      if (id) {
        const detail = await request(`imports/${encodeURIComponent(id)}`);
        if (detail.ok) await show(await detail.json());
      }
      setMessage(response.status === 409 ? "La versión es anterior o ya fue confirmada con otro archivo."
        : response.status === 413 ? "El archivo supera el límite de 20 MiB."
        : "Importación no aceptada. El directorio conserva su procedencia vigente.");
      return;
    }
    const result: Schemas["ImportResult"] = await response.json();
    if (dryRun) setPreview(result.import);
    await show(result.import);
    if (history) await loadHistory(1);
  }

  return (
    <>
      <p>Catálogo cerrado. Solo se aceptan filas que coincidan con el manifiesto de la versión elegida.</p>
      <section aria-label="Fuente">
        <h2>Fuente autorizada</h2>
        {source ? <>
          <p>{source.name} · {source.code} · Licencia sintética</p>
          <p>Procedencia: {source.provenance}</p>
          <label>Versión{" "}
            <select value={version} disabled={busy} onChange={(event) => {
              setVersion(event.target.value);
              setPreview(null);
            }}>
              {source.versions.map((item) => <option key={item.version} value={item.version}>
                {item.version} · {item.reference_date}
              </option>)}
            </select>
          </label>
          <p>Huella del manifiesto: <code>{source.versions.find((item) => item.version === version)?.manifest_sha256}</code></p>
          <label>Archivo CSV UTF-8{" "}
            <input type="file" accept=".csv,text/csv" disabled={busy} onChange={(event) => {
              setFile(event.target.files?.[0] ?? null);
              setPreview(null);
            }} />
          </label>{" "}
          <button type="button" disabled={busy || !file} onClick={() => execute(() => submit(true))}>
            Previsualizar
          </button>{" "}
          <button type="button" disabled={busy || !preview?.rows_ok} onClick={() => execute(() => submit(false))}>
            Confirmar filas válidas
          </button>
        </> : <button type="button" disabled={busy} onClick={() => execute(register)}>
          Registrar SYN-DIRECTORY
        </button>}
      </section>
      {busy && <p role="status">Procesando…</p>}
      {message && <p role="alert">{message}</p>}
      {selected && <section aria-label="Resultado">
        <h2>{statuses[selected.status]} · {selected.source_version}</h2>
        <p>{selected.rows_total} filas: {selected.rows_ok} válidas, {selected.rows_rejected} rechazadas.</p>
        <p>Fecha del intento: <time dateTime={selected.created_at}>{selected.created_at}</time></p>
        {errors.length > 0 && <table>
          <caption>Errores sin valores del archivo</caption>
          <thead><tr><th>Fila</th><th>Campo</th><th>Código</th></tr></thead>
          <tbody>{errors.map((item) => <tr key={`${item.row_number}:${item.field}:${item.error_code}`}>
            <td>{item.row_number || "Archivo"}</td><td>{item.field}</td><td>{item.error_code}</td>
          </tr>)}</tbody>
        </table>}
      </section>}
      <section aria-label="Historial">
        <h2>Historial</h2>
        <button type="button" disabled={busy} onClick={() => execute(() => loadHistory(1))}>Consultar historial</button>
        {history && (history.total === 0 ? <p>No hay importaciones.</p> : <>
          <ul>{history.items.map((batch) => <li key={batch.id}>
            <button type="button" disabled={busy} onClick={() => execute(() => show(batch))}>
              {batch.created_at} · {batch.source_version} · {statuses[batch.status]}
            </button>
          </li>)}</ul>
          <button type="button" disabled={busy || history.page <= 1}
            onClick={() => execute(() => loadHistory(history.page - 1))}>Anterior</button>{" "}
          <button type="button" disabled={busy || history.page * history.page_size >= history.total}
            onClick={() => execute(() => loadHistory(history.page + 1))}>Siguiente</button>
        </>)}
      </section>
    </>
  );
}
