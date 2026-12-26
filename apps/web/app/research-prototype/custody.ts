// 030: descarga de los archivos de custodia de S1 v0.3 (catálogo CIUO 08 y mapa de píxeles). El
// servidor solo los entrega si su huella es la anclada (app/research-catalog). Una descarga por
// página y por archivo, solo en memoria; ante cualquier fallo, `null` y el formulario sigue con la
// búsqueda por nombre o con «No sé».

import { parseOccupations, type OccupationCatalog } from "./occupation.ts";
import { parsePixelMap, type PixelMap } from "./pixel-map.ts";
import {
  CIUO_CATALOG_VERSION, CIUO_GROUPS, DPA_CATALOG_VERSION, MAP_VERSION,
} from "./instrument.ts";

const loads = new Map<string, Promise<unknown>>();

function load<T>(file: string, parse: (text: string) => T | null): Promise<T | null> {
  if (!loads.has(file)) {
    loads.set(file, (async () => {
      try {
        const response = await fetch(`/research-catalog/${file}`, { credentials: "omit" });
        return response.ok ? parse(await response.text()) : null;
      } catch {
        return null;
      }
    })());
  }
  return loads.get(file) as Promise<T | null>;
}

export function loadOccupations(): Promise<OccupationCatalog | null> {
  return load(`${CIUO_CATALOG_VERSION}.json`, (t) => parseOccupations(t, CIUO_CATALOG_VERSION, CIUO_GROUPS));
}

export function loadPixelMap(): Promise<PixelMap | null> {
  return load(`${MAP_VERSION}.json`, (t) => parsePixelMap(t, DPA_CATALOG_VERSION));
}
