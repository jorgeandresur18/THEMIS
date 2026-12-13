"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";

export function DeleteControl({ caseId, csrfCookie }: { caseId?: string; csrfCookie: string }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [confirmed, setConfirmed] = useState(false);
  const [error, setError] = useState("");
  const label = caseId ? "Eliminar expediente" : "Eliminar mi cuenta";

  async function remove(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!confirmed || pending) return;
    const prefix = `${csrfCookie}=`;
    const csrf = document.cookie.split("; ").find((part) => part.startsWith(prefix))?.slice(prefix.length);
    setPending(true);
    setError("");
    try {
      const response = await fetch(caseId ? `/api/v1/cases/${caseId}` : "/api/v1/auth/me", {
        method: "DELETE",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf ?? "" },
        body: JSON.stringify({ confirm: "DELETE" }),
        cache: "no-store",
      });
      if (response.status === 204) {
        setConfirmed(false);
        router.replace(caseId ? "/workspace/cases?deleted=1" : "/access?deleted=1");
        router.refresh();
      } else if (response.status === 503) {
        setError("La eliminación no se pudo confirmar. El servicio puede requerir reconciliación.");
      } else if (response.status === 404) {
        setError("El expediente no está disponible.");
      } else if (response.status === 401) {
        router.replace("/access");
      } else {
        setError("No se pudo autorizar la eliminación. Verifica tu sesión.");
      }
    } catch {
      setError("No se recibió confirmación. Comprueba el estado antes de volver a intentarlo.");
    } finally {
      setPending(false);
    }
  }

  return (
    <details>
      <summary>{label}</summary>
      <p>{caseId ? "El expediente quedará inaccesible."
        : "La cuenta y sus expedientes quedarán inaccesibles y se revocarán sus sesiones."}{" "}
        Las copias se retienen temporalmente según la política local provisional.
      </p>
      <form onSubmit={remove}>
        <label>
          <input type="checkbox" checked={confirmed} disabled={pending}
            onChange={(event) => setConfirmed(event.target.checked)} />{" "}
          Confirmo esta eliminación irreversible
        </label>
        {" "}<button type="submit" disabled={!confirmed || pending}>{pending ? "Eliminando…" : label}</button>
      </form>
      {error && <p role="alert">{error}</p>}
    </details>
  );
}
