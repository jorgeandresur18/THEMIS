import Link from "next/link";
import { notFound } from "next/navigation";
import { DeleteControl } from "../../delete-control";
import { companies, privateCases } from "../data";
import { CaseForm } from "../form";
import { FinancePanel } from "../finance";
import { SocialSecurity } from "../social-security";
import { modalities, statuses, type Case } from "../model";
import type { components } from "../../../../lib/api-types";
import styles from "../cases.module.css";

export default async function CaseDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id)) notFound();
  const { response, csrfCookie } = await privateCases(`/${id}`);
  if (response?.status === 404) notFound();
  const record: Case | null = response?.ok ? await response.json() : null;
  const [directory, obligations, payments, work, affiliation] = record ? await Promise.all([
    companies(),
    privateCases(`/${id}/obligations`).then(async ({ response }) =>
      response?.ok ? await response.json() as components["schemas"]["Obligations"] : null),
    privateCases(`/${id}/payments`).then(async ({ response }) =>
      response?.ok ? await response.json() as components["schemas"]["Payments"] : null),
    privateCases(`/${id}/work-periods`).then(async ({ response }) =>
      response?.ok ? await response.json() as components["schemas"]["WorkPeriods"] : null),
    privateCases(`/${id}/affiliation-periods`).then(async ({ response }) =>
      response?.ok ? await response.json() as components["schemas"]["AffiliationPeriods"] : null),
  ]) : [null, null, null, null, null];
  const company = directory?.find((item) => item.id === record?.company_id);
  return (
    <main className={styles.main}>
      <nav aria-label="Expediente"><Link href="/workspace/cases">Volver a expedientes</Link></nav>
      <h1>Ficha del expediente</h1>
      <p className={styles.badge}>Privado · Datos sintéticos · Uso experimental</p>
      {record ? <>
        <dl className={styles.details}>
          <dt>Identificador</dt><dd>{record.id}</dd>
          <dt>Estado</dt><dd>{statuses[record.status]}</dd>
          <dt>Sociedad</dt><dd>{company?.legal_name ?? (record.company_id ? "Sociedad sintética asociada" : "Sin sociedad asociada")}</dd>
          <dt>Modalidad declarada</dt><dd>{modalities[record.declared_modality ?? "unknown"]}</dd>
          <dt>Inicio simulado</dt><dd>{record.start_date ?? "Sin fecha declarada"}</dd>
          <dt>Fin simulado</dt><dd>{record.end_date ?? "Sin fecha declarada"}</dd>
          <dt>Procedencia</dt><dd>{record.provenance.code} · {record.provenance.version} · Declarada</dd>
          <dt>Creación (UTC)</dt><dd><time dateTime={record.created_at}>{record.created_at}</time></dd>
          <dt>Actualización (UTC)</dt><dd><time dateTime={record.updated_at}>{record.updated_at}</time></dd>
        </dl>
        <CaseForm key={record.updated_at} current={record} companies={directory} csrfCookie={csrfCookie} />
        {work && affiliation
          ? <SocialSecurity caseId={record.id} csrfCookie={csrfCookie} work={work.items}
            affiliation={affiliation.items} dateMin={work.date_min ?? "2024-01-01"}
            dateMax={work.date_max ?? "2025-12-31"} />
          : <section><h2>Seguridad social</h2><p role="alert">No se pudieron cargar los períodos.</p></section>}
        {obligations?.options && payments
          ? <FinancePanel caseId={record.id} csrfCookie={csrfCookie} obligations={obligations.items}
            payments={payments.items} options={obligations.options} />
          : <p role="alert">No se pudieron cargar los registros de obligaciones y pagos.</p>}
        <DeleteControl caseId={record.id} csrfCookie={csrfCookie} />
      </> : <p role="alert">No se pudo cargar el expediente. Intenta abrirlo desde el listado.</p>}
    </main>
  );
}
