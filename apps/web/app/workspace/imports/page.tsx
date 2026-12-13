import Link from "next/link";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { ImportPanel } from "./panel";

export default async function Imports() {
  const profile = process.env.THEMIS_MODE === "demo" ? "demo" : "dev";
  const prefix = `themis_${profile}`;
  const session = (await cookies()).get(`${prefix}_session`);
  if (!session) redirect("/access");
  const response = await fetch("http://api:8000/v1/admin/sources", {
    headers: { Cookie: `${prefix}_session=${encodeURIComponent(session.value)}` },
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(8000),
  }).catch(() => null);
  if (response?.status === 401) redirect("/access");
  if (response?.status === 403) redirect("/workspace");

  return (
    <main>
      <nav aria-label="Administración"><Link href="/workspace">Mi sesión</Link> · <Link href="/directory">Directorio</Link></nav>
      <h1>Fuentes e importaciones sintéticas</h1>
      {response?.ok
        ? <ImportPanel initialSources={await response.json()} csrfCookie={`${prefix}_csrf`} />
        : <p role="alert">Administración no disponible. El directorio conserva su procedencia vigente.</p>}
    </main>
  );
}
