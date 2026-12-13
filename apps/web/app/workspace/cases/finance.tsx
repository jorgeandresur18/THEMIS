"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import type { components } from "../../../lib/api-types";
import styles from "./cases.module.css";

type Schemas = components["schemas"];
type Obligation = Schemas["Obligation"];
type Payment = Schemas["Payment"];
type FinanceOptions = Schemas["FinanceOptions"];
const concepts = {
  agreed_remuneration: "Remuneración acordada",
  other_agreed_payment: "Otro pago acordado",
} satisfies Record<Obligation["concept"], string>;

function Choice({ name, label, values, value, required = false }: {
  name: string;
  label: string;
  values: readonly string[];
  value?: string | null;
  required?: boolean;
}) {
  return <label>{label}
    <select name={name} defaultValue={value ?? ""} required={required}>
      <option value="">{required ? "Seleccionar" : "Sin declarar"}</option>
      {values.map((item) => <option key={item} value={item}>{item}</option>)}
    </select>
  </label>;
}

export function FinancePanel({ caseId, csrfCookie, obligations, payments, options }: {
  caseId: string;
  csrfCookie: string;
  obligations: Obligation[];
  payments: Payment[];
  options: FinanceOptions;
}) {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");
  const [failed, setFailed] = useState(false);
  const router = useRouter();
  const amounts = options.amounts ?? [];
  const dates = options.dates ?? [];
  const positiveAmounts = amounts.filter((amount) => amount !== "0.00");

  async function mutate(path: string, method: string, payload?: object) {
    if (pending) return;
    const prefix = `${csrfCookie}=`;
    const csrf = document.cookie.split("; ").find((part) => part.startsWith(prefix))?.slice(prefix.length);
    setPending(true);
    setMessage("");
    try {
      const response = await fetch(`/api/v1/cases/${caseId}/${path}`, {
        method,
        cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf ?? "" },
        body: payload === undefined ? undefined : JSON.stringify(payload),
      });
      setFailed(!response.ok);
      if (response.status === 401) router.replace("/access");
      else if (response.status === 404) setMessage("El expediente o el registro ya no está disponible.");
      else if (response.status === 409) setMessage("Revisa las asignaciones y el estado del abono u obligación.");
      else if (response.status === 422) setMessage("Selecciona opciones del catálogo y revisa las fechas e importes.");
      else if (response.status === 403) setMessage("La sesión no autoriza esta operación.");
      else if (!response.ok) setMessage("No se pudo completar la operación. Intenta nuevamente.");
      else {
        setMessage("Registro actualizado.");
        router.refresh();
      }
    } catch {
      setFailed(true);
      setMessage("No se pudo contactar con la API.");
    } finally {
      setPending(false);
    }
  }

  function obligationForm(item?: Obligation) {
    async function save(event: FormEvent<HTMLFormElement>) {
      event.preventDefault();
      const fields = new FormData(event.currentTarget);
      const payload = {
        concept: fields.get("concept") as Obligation["concept"],
        amount: String(fields.get("amount")),
        period_start: String(fields.get("period_start") ?? "") || null,
        period_end: String(fields.get("period_end") ?? "") || null,
        due_date: String(fields.get("due_date") ?? "") || null,
      } satisfies Schemas["ObligationPatch"];
      if (item) await mutate(`obligations/${item.id}`, "PATCH", payload);
      else await mutate("obligations", "POST", { ...payload, currency: "USD" } satisfies Schemas["ObligationFields"]);
    }
    return <form onSubmit={save} className={styles.form}>
      <fieldset disabled={pending}>
        <legend>{item ? "Rectificar obligación" : "Nueva obligación simulada"}</legend>
        <label>Concepto
          <select name="concept" defaultValue={item?.concept ?? "agreed_remuneration"}>
            {Object.entries(concepts).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select>
        </label>
        <Choice name="amount" label="Importe (USD)" values={amounts} value={item?.amount} required />
        <Choice name="period_start" label="Inicio del período" values={dates} value={item?.period_start} />
        <Choice name="period_end" label="Fin del período" values={dates} value={item?.period_end} />
        <Choice name="due_date" label="Vencimiento declarado" values={dates} value={item?.due_date} />
        <button type="submit">{item ? "Guardar rectificación" : "Crear obligación"}</button>
      </fieldset>
    </form>;
  }

  function paymentForm(item?: Payment) {
    return <form className={styles.form} onSubmit={(event) => {
      event.preventDefault();
      const fields = new FormData(event.currentTarget);
      const payload = {
        amount: String(fields.get("amount")), paid_on: String(fields.get("paid_on") ?? "") || null,
      } satisfies Schemas["PaymentPatch"];
      if (item) void mutate(`payments/${item.id}`, "PATCH", payload);
      else void mutate("payments", "POST", { ...payload, currency: "USD" } satisfies Schemas["PaymentFields"]);
    }}>
      <fieldset disabled={pending}>
        <legend>{item ? "Rectificar abono" : "Nuevo abono simulado"}</legend>
        <Choice name="amount" label="Abono recibido (USD)" values={positiveAmounts} value={item?.amount} required />
        <Choice name="paid_on" label="Fecha de pago" values={dates} value={item?.paid_on} />
        <button type="submit">{item ? "Guardar abono" : "Registrar abono"}</button>
      </fieldset>
    </form>;
  }

  return <section aria-labelledby="finance-heading">
    <h2 id="finance-heading">Obligaciones, pagos y asignaciones</h2>
    <p>Importes declarados de un catálogo sintético. La asignación indica a qué obligación se vinculó un abono.</p>
    {pending && <p role="status">Guardando…</p>}
    {message && <p role={failed ? "alert" : "status"}>{message}</p>}
    <h3>Obligaciones</h3>
    {obligationForm()}
    {!obligations.length && <p>No hay obligaciones registradas.</p>}
    <ul className={styles.list}>
      {obligations.map((item) => <li key={`${item.id}:${item.revision}`}>
        <p><strong>{concepts[item.concept]} · USD {item.amount}</strong>{" "}
          ({item.id.slice(0, 8)}) · Vence: {item.due_date ?? "sin fecha declarada"}</p>
        <small>{item.catalog_code} · v{item.catalog_version} · Declarada</small>
        <details><summary>Rectificar obligación</summary>{obligationForm(item)}</details>
        <details><summary>Eliminar obligación</summary>
          <p>Se requiere retirar todas las asignaciones que la referencien.</p>
          <button type="button" disabled={pending}
            onClick={() => mutate(`obligations/${item.id}`, "DELETE")}>Confirmar eliminación</button>
        </details>
      </li>)}
    </ul>
    <h3>Pagos (abonos)</h3>
    {paymentForm()}
    {!payments.length && <p>No hay abonos registrados.</p>}
    <ul className={styles.list}>
      {payments.map((item) => <li key={`${item.id}:${item.revision}`}>
        <p><strong>Abono de USD {item.amount}</strong> · {item.paid_on ?? "Fecha desconocida"}</p>
        <p>{item.voided_at
          ? `Anulado · ${item.void_reason === "duplicate" ? "Duplicado" : "Error de registro"} · Asignado histórico: USD ${item.allocated_amount}`
          : `Asignado: USD ${item.allocated_amount} · Crédito no asignado: USD ${item.unallocated_credit}`}</p>
        <small>{item.catalog_code} · v{item.catalog_version} · Declarado</small>
        {item.allocations.length > 0 && <ul>
          {item.allocations.map((allocation) => <li key={allocation.obligation_id}>
            Obligación {allocation.obligation_id.slice(0, 8)}: USD {allocation.amount}
          </li>)}
        </ul>}
        {!item.voided_at && <>
          <details><summary>Rectificar abono</summary>{paymentForm(item)}</details>
          <details><summary>Asignaciones</summary>
            {!obligations.length ? <p>Registra primero una obligación.</p> : <form
              className={styles.form} onSubmit={(event) => {
                event.preventDefault();
                const fields = new FormData(event.currentTarget);
                const selections = obligations.flatMap((obligation) => {
                  const amount = String(fields.get(obligation.id) ?? "");
                  return amount ? [{ obligation_id: obligation.id, amount }] : [];
                });
                void mutate(`payments/${item.id}/allocations`, "PUT", selections);
              }}>
              <fieldset disabled={pending}>
                <legend>Reemplazar todas las asignaciones del abono</legend>
                {obligations.map((obligation) => <Choice key={obligation.id}
                  name={obligation.id} label={`${concepts[obligation.concept]} (${obligation.id.slice(0, 8)})`}
                  values={positiveAmounts}
                  value={item.allocations.find((allocation) => allocation.obligation_id === obligation.id)?.amount} />)}
                <button type="submit">Guardar asignaciones</button>
              </fieldset>
            </form>}
          </details>
          <details><summary>Anular abono</summary>
            <form onSubmit={(event) => {
              event.preventDefault();
              const reason = new FormData(event.currentTarget).get("reason");
              void mutate(`payments/${item.id}/void`, "POST", { reason });
            }}>
              <label>Motivo{" "}
                <select name="reason" required defaultValue="">
                  <option value="">Seleccionar</option>
                  <option value="duplicate">Duplicado</option>
                  <option value="entry_error">Error de registro</option>
                </select>
              </label>{" "}
              <button disabled={pending}>Confirmar anulación</button>
            </form>
          </details>
        </>}
      </li>)}
    </ul>
  </section>;
}
