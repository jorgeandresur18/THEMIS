import Link from "next/link";
import { directoryApi, provinces, sectors, statuses, type CompanyPage } from "./catalog";
import styles from "./directory.module.css";

type Parameters = Record<string, string | string[] | undefined>;

export default async function Directory({ searchParams }: { searchParams: Promise<Parameters> }) {
  const query = await searchParams;
  const params = new URLSearchParams();
  for (const key of ["tax_id", "q", "sector_code", "province", "tax_status", "page"]) {
    const value = query[key];
    if (typeof value === "string" && value.trim()) params.set(key, value.trim());
  }
  params.set("page_size", "12");
  const response = await directoryApi(`?${params}`);
  const result: CompanyPage | null = response?.ok ? await response.json() : null;
  const pages = result ? Math.ceil(result.total / result.page_size) : 0;
  function pageLink(page: number) {
    const target = new URLSearchParams(params);
    target.set("page", String(page));
    return `/directory?${target}`;
  }

  return (
    <main className={styles.main}>
      <nav aria-label="Navegación"><Link href="/">Inicio</Link> · <Link href="/workspace">Mi sesión</Link></nav>
      <header>
        <p className={styles.badge}>Datos sintéticos</p>
        <h1>Directorio de sociedades ficticias</h1>
        <p>Catálogo local de investigación. El estado registrado es simulado y no indica incumplimiento.</p>
      </header>
      <form action="/directory" method="get" className={styles.filters}>
        <label>Identificador exacto
          <input name="tax_id" placeholder="SYN0000000001" maxLength={13} defaultValue={params.get("tax_id") ?? ""} />
        </label>
        <label>O razón social
          <input name="q" placeholder="Ej. sintética" maxLength={100} defaultValue={params.get("q") ?? ""} />
        </label>
        <label>Sector <select name="sector_code" defaultValue={params.get("sector_code") ?? ""}>
          <option value="">Todos</option>
          {Object.entries(sectors).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select></label>
        <label>Provincia <select name="province" defaultValue={params.get("province") ?? ""}>
          <option value="">Todas</option>
          {provinces.map((value) => <option key={value}>{value}</option>)}
        </select></label>
        <label>Estado simulado <select name="tax_status" defaultValue={params.get("tax_status") ?? ""}>
          <option value="">Todos</option>
          {Object.entries(statuses).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select></label>
        <div className={styles.actions}><button type="submit">Buscar</button><Link href="/directory">Limpiar</Link></div>
      </form>
      {!result ? (
        <p role="alert">{response?.status === 422
          ? "Usa un identificador SYN válido o una razón social de 3 a 100 caracteres, por separado, y filtros válidos."
          : "El directorio no está disponible temporalmente. Vuelve a intentar la consulta."}</p>
      ) : (
        <section aria-label="Resultados">
          <p role="status">{result.total === 0 ? "Sin coincidencias." : `${result.total} sociedades ficticias`}</p>
          {result.total > 0 && result.items.length === 0 && <p>Esta página no tiene resultados. <Link href={pageLink(1)}>Ir a la primera</Link></p>}
          <ul className={styles.results}>
            {result.items.map((company) => (
              <li key={company.id}>
                <Link href={`/directory/${company.id}`}>{company.legal_name}</Link>
                <small>{company.tax_id} · {sectors[company.sector_code]} · {company.province} · {statuses[company.tax_status ?? "unknown"]}</small>
              </li>
            ))}
          </ul>
          {pages > 1 && result.page <= pages && (
            <nav aria-label="Paginación" className={styles.actions}>
              {result.page > 1 && <Link href={pageLink(result.page - 1)}>Anterior</Link>}
              <span>Página {result.page} de {pages}</span>
              {result.page < pages && <Link href={pageLink(result.page + 1)}>Siguiente</Link>}
            </nav>
          )}
        </section>
      )}
    </main>
  );
}
