import type { components } from "../../lib/api-types";

export type Company = components["schemas"]["Company"];
export type CompanyPage = components["schemas"]["CompanyPage"];

export const sectors = { manufacturing: "Manufactura", commerce: "Comercio", services: "Servicios" };
export const statuses = { active: "Activo", inactive: "Inactivo", unknown: "Desconocido" };
export const provinces = ["Azuay", "Guayas", "Pichincha"];

export function directoryApi(path: string) {
  return fetch(`http://api:8000/v1/companies${path}`, {
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(8000),
  }).catch(() => null);
}
