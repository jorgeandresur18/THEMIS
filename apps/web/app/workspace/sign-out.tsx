"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export function SignOut({ csrfCookie }: { csrfCookie: string }) {
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);
  async function logout() {
    setPending(true);
    setFailed(false);
    const prefix = `${csrfCookie}=`;
    const csrf = document.cookie.split("; ").find((part) => part.startsWith(prefix))?.slice(prefix.length);
    try {
      const response = await fetch("/api/v1/auth/logout", {
        method: "POST", headers: { "X-CSRF-Token": csrf ?? "" },
      });
      if (response.ok || response.status === 401) {
        router.replace("/access");
        router.refresh();
      } else {
        setFailed(true);
      }
    } catch {
      setFailed(true);
    } finally {
      setPending(false);
    }
  }
  return (
    <>
      <button type="button" disabled={pending} onClick={logout}>Cerrar sesión</button>
      {failed && <p role="alert">No se pudo cerrar la sesión. Intenta de nuevo.</p>}
    </>
  );
}
