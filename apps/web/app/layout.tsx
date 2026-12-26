import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = { title: "THEMIS — Labor Intelligence System para Ecuador" };

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
