import Link from "next/link";
import { AccessForm } from "./access-form";

export default async function AccessPage({ searchParams }: {
  searchParams: Promise<{ deleted?: string | string[] }>;
}) {
  const { deleted } = await searchParams;
  return (
    <main>
      <Link href="/">Inicio</Link>
      <h1>Acceso a THEMIS</h1>
      <p>Investigación independiente y experimental. Usa exclusivamente credenciales sintéticas.</p>
      {deleted === "1" && <p role="status">Tu cuenta se eliminó y sus sesiones se cerraron.</p>}
      <AccessForm />
    </main>
  );
}
