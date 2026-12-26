// 039: búsqueda paginada de organizaciones (SCVS y sociedades del RUC del SRI). El índice
// completo se mantiene en la memoria del servidor local; el navegador solo recibe una página.
import { companyIndex, JSON_HEADERS, notFound } from "../store";
import { PAGE_SIZE, parseQuery, searchCompanies } from "../model";

export const dynamic = "force-dynamic";

export async function GET(request: Request) {
  const index = await companyIndex();
  if (!index) return notFound();
  const query = parseQuery(new URL(request.url).searchParams);
  const result = searchCompanies(index.doc.rows, index.folded, query, PAGE_SIZE);
  return Response.json({
    build: index.doc.build, columns: index.doc.columns, ...result,
    meta: {
      scvs_year: index.doc.scvs_year, sri_version: index.doc.sri_version,
      suios_version: index.doc.suios_version ?? null, institutions: index.doc.institutions ?? [],
      employees_warning: index.doc.employees_warning, segments: index.doc.segments,
    },
  }, { headers: JSON_HEADERS });
}
