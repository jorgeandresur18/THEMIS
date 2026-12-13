import Link from "next/link";
import { companies, privateCases } from "./data";
import { CaseForm } from "./form";
import { statuses, type CasePage } from "./model";
import styles from "./cases.module.css";

export default async function Cases({ searchParams }: {
  searchParams: Promise<{ page?: string | string[]; deleted?: string | string[] }>;
}) {
  const { page, deleted } = await searchParams;
  const query = new URLSearchParams({ page: typeof page === "string" ? page : "1" });
  const { response, csrfCookie } = await privateCases(`?${query}`);
  const result: CasePage | null = response?.ok ? await response.json() : null;
  const directory = result ? await companies() : null;
  return (
    <main className={styles.main}>
      <nav aria-label="Expedientes"><Link href="/workspace">Mi sesión</Link></nav>
      <h1>Expedientes</h1>
      <p className={styles.badge}>Privado · Datos sintéticos · Uso experimental</p>
      {deleted === "1" && <p role="status">El expediente se eliminó y ya no está disponible.</p>}
      {!result ? <p role="alert">
        {response?.status === 422 ? "La página solicitada no es válida." : "No se pudieron cargar los expedientes."}{" "}
        <Link href="/workspace/cases">Volver al listado</Link>
      </p> : <>
        <CaseForm companies={directory} csrfCookie={csrfCookie} />
        <h2>Mis expedientes</h2>
        {result.total === 0 ? <p>Todavía no tienes expedientes.</p> : <>
          {result.items.length === 0 && <p>Sin resultados en esta página. <Link href="/workspace/cases">Primera página</Link></p>}
          <ul className={styles.list}>
            {result.items.map((record) => <li key={record.id}>
              <Link href={`/workspace/cases/${record.id}`}>Expediente {record.id.slice(0, 8).toUpperCase()}</Link>
              <small>{statuses[record.status]} · {directory?.find((item) => item.id === record.company_id)?.legal_name
                ?? (record.company_id ? "Sociedad sintética asociada" : "Sin sociedad asociada")}</small>
            </li>)}
          </ul>
          <nav aria-label="Paginación" className={styles.pagination}>
            {result.page > 1 && <Link href={`?page=${result.page - 1}`}>Anterior</Link>}
            <span>Página {result.page}</span>
            {result.page * result.page_size < result.total && <Link href={`?page=${result.page + 1}`}>Siguiente</Link>}
          </nav>
        </>}
      </>}
    </main>
  );
}
