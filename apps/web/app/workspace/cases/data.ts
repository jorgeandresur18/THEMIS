import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import type { CompanyPage } from "./model";

export const caseSession = cache(async () => {
  const profile = process.env.THEMIS_MODE === "demo" ? "demo" : "dev";
  const prefix = `themis_${profile}`;
  const session = (await cookies()).get(`${prefix}_session`);
  if (!session) redirect("/access");
  return { prefix, session };
});

export async function privateCases(path: string) {
  const { prefix, session } = await caseSession();
  const response = await fetch(`http://api:8000/v1/cases${path}`, {
    headers: { Cookie: `${prefix}_session=${encodeURIComponent(session.value)}` },
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(8000),
  }).catch(() => null);
  if (response?.status === 401) redirect("/access");
  if (response?.status === 403) redirect("/workspace");
  return { response, csrfCookie: `${prefix}_csrf` };
}

export async function companies(): Promise<CompanyPage["items"] | null> {
  try {
    const response = await fetch("http://api:8000/v1/companies?page_size=50", {
      cache: "no-store", redirect: "error", signal: AbortSignal.timeout(8000),
    });
    if (!response.ok) return null;
    const page: CompanyPage = await response.json();
    return page.items;
  } catch {
    return null;
  }
}
