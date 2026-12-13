import Link from "next/link";
import styles from "./directory.module.css";

export default function NotFound() {
  return <main className={styles.main}><h1>Sociedad no disponible</h1><Link href="/directory">Volver al directorio</Link></main>;
}
