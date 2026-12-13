import Link from "next/link";
import { AccessForm } from "./access-form";

export default function AccessPage() {
  return (
    <main>
      <Link href="/">Inicio</Link>
      <h1>Acceso a THEMIS</h1>
      <p>Investigación independiente y experimental. Usa exclusivamente credenciales sintéticas.</p>
      <AccessForm />
    </main>
  );
}
