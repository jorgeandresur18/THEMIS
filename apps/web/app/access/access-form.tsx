"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import type { components } from "../../lib/api-types";

export function AccessForm() {
  const router = useRouter();
  const [invite, setInvite] = useState(false);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const payload: components["schemas"]["Invitation"] | components["schemas"]["Credentials"] =
      invite ? { token: String(data.get("token")) } :
        { email: String(data.get("email")), password: String(data.get("password")) };
    setPending(true);
    setNotice("");
    try {
      const result = await fetch(invite ? "/api/v1/auth/invitations/accept" : "/api/v1/auth/login", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (result.status === 204 && !invite) {
        form.reset();
        router.replace("/workspace");
        router.refresh();
      } else if (result.status === 201 && invite) {
        form.reset();
        setInvite(false);
        setNotice("Invitación aceptada. Inicia sesión con la credencial emitida.");
      } else {
        setNotice(result.status === 429 ? "Demasiados intentos. Espera antes de continuar." :
          result.status === 503 ? "Servicio no disponible. Intenta más tarde." :
            invite ? "Invitación no disponible." : "No se pudo iniciar sesión con esos datos.");
      }
    } catch {
      setNotice("No se pudo conectar con el servicio local.");
    } finally {
      setPending(false);
    }
  }

  return (
    <>
      <button type="button" disabled={pending} onClick={() => { setInvite(!invite); setNotice(""); }}>
        {invite ? "Volver al inicio de sesión" : "Tengo una invitación"}
      </button>
      <form key={String(invite)} onSubmit={submit}>
        {invite ? (
          <label>Token de invitación <input name="token" type="password" maxLength={43}
            autoComplete="off" required /></label>
        ) : (
          <>
            <label>Correo sintético <input name="email" type="email" maxLength={254}
              autoComplete="username" required /></label>
            <label>Contraseña <input name="password" type="password" maxLength={128}
              autoComplete="current-password" required /></label>
          </>
        )}
        <button disabled={pending} type="submit">{invite ? "Aceptar invitación" : "Iniciar sesión"}</button>
      </form>
      <p aria-live="polite">{notice}</p>
    </>
  );
}
