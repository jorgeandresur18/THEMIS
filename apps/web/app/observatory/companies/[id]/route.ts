// 039: ficha de una organización, leída de su fragmento (companies/detail/NN.json).
import { companyDetail, JSON_HEADERS, notFound } from "../../store";

export const dynamic = "force-dynamic";

export async function GET(_request: Request, context: { params: Promise<{ id: string }> }) {
  const { id } = await context.params;
  const item = await companyDetail(id);
  return item ? Response.json(item, { headers: JSON_HEADERS }) : notFound();
}
