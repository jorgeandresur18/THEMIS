import type { components } from "../../../lib/api-types";

export type Case = components["schemas"]["Case"];
export type CaseFields = components["schemas"]["CaseFields"];
export type CasePage = components["schemas"]["CasePage"];
export type CompanyPage = components["schemas"]["CompanyPage"];

export const modalities = {
  unknown: "Sin determinar",
  employment_contract: "Contrato de trabajo",
  professional_services_invoice: "Servicios profesionales con factura",
  verbal_agreement: "Acuerdo verbal",
  other: "Otra modalidad simulada",
} satisfies Record<NonNullable<CaseFields["declared_modality"]>, string>;

export const statuses = {
  incomplete: "Datos básicos incompletos",
  recorded: "Datos básicos registrados",
} satisfies Record<Case["status"], string>;

export const dateOptions = ["2024", "2025"].flatMap((year) =>
  ["01", "04", "07", "10"].map((month) => `${year}-${month}-01`),
);
