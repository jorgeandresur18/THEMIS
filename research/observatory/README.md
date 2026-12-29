# research/observatory: procesamiento del observatorio laboral experimental (HERMES, 039)

Solo usa la biblioteca estándar de Python. Lee y escribe únicamente en la carpeta de custodia
(`D:\H11-CUSTODIA\fuentes-abiertas`), **nunca en el repositorio**. Detalle, licencias, validaciones y
pendientes: [docs/HERMES-OPEN-DATA-OBSERVATORY.md](../../docs/HERMES-OPEN-DATA-OBSERVATORY.md).
Decisión: [ADR-0034](../../docs/adr/0034-observatorio-datos-abiertos.md) (Propuesto).

| Módulo | Función |
|---|---|
| `catalog` | Fuentes, URL oficiales permitidas, licencias y exposición (`local` o `custody`) |
| `acquire`, `validate`, `manifest` | Descarga manual, validación por formato, SHA-256 y manifiestos |
| `enemdu`, `reess`, `iess`, `mdt`, `scvs`, `sri` | Normalización y comprobaciones por fuente |
| `suios` (039-A) | Organizaciones sociales: SUIOS, SDH 2022 y SGDPN; instantáneas y registro de cambios en `SUIOS\processed` ([detalle](../../docs/HERMES-OPEN-DATA-SUIOS.md)) |
| `build`, `assemble` | Importación incremental, última versión válida y agregados para la web |
| `parse`, `xlsx`, `dpa`, `common` | Utilidades: números locales, XLSX, catálogo DPA (huella anclada) |

```powershell
# Desde research/observatory
python -B -m hermes_obs.acquire --custody D:/H11-CUSTODIA/fuentes-abiertas
python -B -m hermes_obs.build --custody D:/H11-CUSTODIA/fuentes-abiertas `
  --dpa D:/H11-CUSTODIA/servir/SYN-CAT-DPA2026.json --release D:/H11-CUSTODIA/release-nacional
python -B -m pytest -q   # pruebas con datos sintéticos construidos en la propia prueba
```

Los mismos pasos están en `scripts/observatory/*.ps1`.
