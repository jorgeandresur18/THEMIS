import styles from "./directory.module.css";

export default function Loading() {
  return <main className={styles.main}><h1>Directorio sintético</h1><p role="status">Cargando catálogo local…</p></main>;
}
