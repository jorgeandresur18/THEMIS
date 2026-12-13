import type { ReactNode } from "react";
import { caseSession } from "./data";

export default async function PrivateCasesLayout({ children }: { children: ReactNode }) {
  await caseSession();
  return children;
}
