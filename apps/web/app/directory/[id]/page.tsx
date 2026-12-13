import Link from "next/link";
import { notFound } from "next/navigation";
import { directoryApi, sectors, statuses, type Company } from "../catalog";
import styles from "../directory.module.css";

export default async function CompanyPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(id)) notFound();
  const response = await directoryApi(`/${id}`);
  if (response?.status === 404) notFound();
  if (!response?.ok) return (
    <main className={styles.main}>
      <p role="alert">La ficha no está disponible temporalmente.</p>
      <Link href="/directory">Volver al directorio</Link>
    </main>
  );
  const company: Company = await response.json();
  return (
    <main className={styles.main}>
      <nav aria-label="Navegación"><Link href="/directory">Volver al directorio</Link> · <Link href="/workspace">Mi sesión</Link></nav>
      <p className={styles.badge}>Datos sintéticos</p>
      <h1>{company.legal_name}</h1>
      <dl className={styles.details}>
        <dt>Identificador sintético</dt><dd>{company.tax_id}</dd>
        <dt>Sector económico</dt><dd>{sectors[company.sector_code]}</dd>
        <dt>Provincia</dt><dd>{company.province}</dd>
        <dt>Estado simulado</dt><dd>{statuses[company.tax_status ?? "unknown"]}</dd>
        <dt>Fuente local</dt><dd>{company.provenance.source_code} · {company.provenance.source_version}</dd>
        <dt>Actualización del catálogo</dt><dd><time>{company.provenance.source_updated_at}</time></dd>
      </dl>
      <p>Esta ficha es ficticia. La ausencia de datos no indica incumplimiento.</p>
    </main>
  );
}
