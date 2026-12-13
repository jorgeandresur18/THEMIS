import Link from "next/link";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import type { components } from "../../lib/api-types";
import { SignOut } from "./sign-out";
import { DeleteControl } from "./delete-control";

export default async function Workspace() {
  const prefix = process.env.THEMIS_MODE === "demo" ? "themis_demo" : "themis_dev";
  const session = (await cookies()).get(`${prefix}_session`);
  if (!session) redirect("/access");

  const response = await fetch("http://api:8000/v1/auth/me", {
    headers: { Cookie: `${prefix}_session=${encodeURIComponent(session.value)}` },
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(8000),
  }).catch(() => null);
  if (response?.status === 401) redirect("/access");
  if (!response?.ok) return <main><p>Sesión no disponible temporalmente.</p><Link href="/access">Volver</Link></main>;

  const account: components["schemas"]["Account"] = await response.json();
  return (
    <main>
      <nav aria-label="Navegación privada"><Link href="/">Inicio</Link> · <Link href="/workspace">Mi sesión</Link> · <Link href="/directory">Directorio sintético</Link></nav>
      <h1>Mi sesión</h1>
      <p>{account.email}</p>
      <p>Roles: {account.roles.join(", ") || "sin roles asignados"}</p>
      {account.roles.includes("worker") && <p><Link href="/workspace/cases">Expedientes</Link></p>}
      {account.roles.includes("data_admin") && <p><Link href="/workspace/imports">Fuentes e importaciones</Link></p>}
      <p>Entorno experimental de un proyecto independiente. Solo datos sintéticos.</p>
      <SignOut csrfCookie={`${prefix}_csrf`} />
      <DeleteControl csrfCookie={`${prefix}_csrf`} />
    </main>
  );
}
