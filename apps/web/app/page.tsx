import Link from "next/link";

export default function Home() {
  return (
    <main>
      <h1>THEMIS — ATLAS</h1>
      <p>Proyecto independiente de investigación y desarrollo. No es un sistema oficial del IESS.</p>
      <p>Entorno local. Solo datos sintéticos.</p>
      <p><Link href="/access">Acceder a THEMIS</Link></p>
      <p><Link href="/directory">Directorio sintético</Link></p>
      <p><Link href="/research-prototype">Prototipo del formulario científico (demostración sintética)</Link></p>
      <Link href="/api/v1/health" prefetch={false}>Consultar estado local de la API</Link>
    </main>
  );
}
