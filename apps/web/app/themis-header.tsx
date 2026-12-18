import Link from "next/link";
import styles from "./themis-theme.module.css";

export function ThemisHeader({ context }: { context: string }) {
  return (
    <header className={styles.header}>
      <div className={styles.headerInner}>
        <Link href="/" prefetch={false} className={styles.brand}>
          <svg className={styles.mark} viewBox="0 0 32 32" fill="none" aria-hidden="true">
            <rect x="3" y="5" width="26" height="22" rx="11" stroke="currentColor" strokeWidth="2" />
            <path d="M9 16h14" stroke="currentColor" strokeWidth="2" />
          </svg>
          THEMIS
        </Link>
        <span className={styles.context}>{context}</span>
      </div>
    </header>
  );
}
