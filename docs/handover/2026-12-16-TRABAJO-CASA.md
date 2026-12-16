# THEMIS — Relevo TRABAJO → CASA (2026-12-16)

**024-B.4.** THEMIS es una iniciativa personal e independiente del Ing. Jorge Andrés Urgilés. La [ERS v0.8](../THEMIS-ERS-v0.8.md) está vigente, con su [adenda temporal R2](../R2-TEMPORAL-ADDENDUM-CANDIDATE.md). Las Puertas B y B-R están cerradas.

## Estado de los módulos

| Fase | Estado |
|---|---|
| ATHENA | Cerrada para la línea base v0.8, activada en 024-A.12. |
| ATLAS | Verificada en local; CI alojada no autorizada. |
| DIKE | Remediación temporal 023-B (`0011_temporal_attribution`) reauditada en 023-C. DIK-09 y AFF-001 ejecutable sin autorización; D-30, N-01 y N-02 pendientes; OBS-02 bloquea la exposición probatoria. |
| HERMES | HER-01 a HER-03 verificados. HER-04 a HER-10 no autorizados; UED y selector permanecen en diseño condicionado por C-02. |
| APOLLO | No autorizada; APO-07 pendiente y APO-08 propuesta. |
| ARTEMIS | Prevista para v0.2; no iniciada. |
| DIONYSUS | Posterior y opcional; no iniciada. |
| HEPHAESTUS | Calidad transversal; HEP-03 acredita RNF-04, RNF-05 pendiente. Dictamen focalizado 024-B.3.3-R aceptado para MNE-07. |
| MNEMOSYNE | MNE-05, MNE-06 y MNE-07 cerrados documentalmente solo para R0/S0. MNE-08 no iniciado; ninguna funcionalidad de investigación implementada. |
| ZEUS | No autorizada. |

## Decisiones y condiciones

- **Ratificadas para R0:** PP-01, referencia única entre trabajos elegibles según F2, y PP-11, guardado solo por envío explícito admitido. Se conservan las ratificaciones anteriores PP-02, PP-04 a PP-09 y PP-13. PP-03 (A′) sigue provisional; PP-10, PP-12 y PP-14, pendientes.
- **Instrumento:** el [acta de cierre de MNE-07](../MNEMOSYNE-MNE-07-CLOSURE.md) incluye H-01 a H-05, 43 casos de escritorio y los 18 estados OV-07. **Antes del congelamiento**, armonizar V12 con Q13 y V14 con Q15.01 mediante cambio documental autorizado. Los documentos protegidos de MNE-05 y MNE-06 se preservan.
- **Revisión:** siguen pendientes la revisión jurídica, ética, experta y cognitiva; D-19, D-24, D-25, D-26, la confirmación de D-28, CP-12 del manifiesto territorial y las comprobaciones y condiciones del acta. CP-10 requiere autorización independiente. PA-23 condiciona la granularidad territorial. No hubo pruebas funcionales ni revisión de DEV/DEMO en este cierre.
- **Seguridad y privacidad:** solo datos sintéticos. Sin identificadores, selector ni cruce de los dominios A y B. Fuentes oficiales y derivados permanecen fuera de Git y de la memoria compartida; sigue pendiente comprobar condiciones de reutilización. La separación de almacenamiento, roles y respaldos del dominio B sigue siendo requisito.

## Inventario para respaldo local

Copiar **únicamente estos 20 archivos** desde la carpeta local de fuentes indicada por el responsable a una carpeta personal autorizada **fuera de `D:\THEMIS`**, preservando `derivados-MNE-06\`. Verificar tamaño y SHA-256 tras la copia. No transferir otras descargas ni archivos del empleador. Los 20 SHA-256 fueron recalculados en TRABAJO y coinciden con [MNE-06 §9.1](../MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md#91-procedencia-catálogos-locales-y-huellas).

**Fuentes oficiales — raíz de la carpeta local**

| Archivo | Rol | Bytes | SHA-256 |
|---|---|---:|---|
| `cdpa2026.xlsx` | Territorial principal | 129401 | `0D0AE33A0A0023ED44ABCAA6B38A1C173FBDA423E368A8F12BEDDA59D65D8F3A` |
| `cge2026.pdf` | Territorial complementaria | 1093763 | `D77A2216AD976D84DFA1A9CE0D42ABBAEA47F9D11EF3897F40EEA05B80F3DFE5` |
| `cge2026.xls` | Territorial complementaria; cotejo integral pendiente | 339968 | `6E547717403A0B3894E3FF09CBCF2F0257EC7416CCA2E6FB1B87E8885DC90C4E` |
| `INEC-Boletin-Nacional-Censo2022.pdf` | Regiones; impresión de publicación oficial | 4570997 | `3BB001CF64BDC1CF14C98CA25C7223FF9D408F7860AFB01CA27E678A360E1FFB` |
| `Presentacion_GAD_Provinciales.pdf` | Contexto regional | 3043338 | `ABD188D5F4F750CF32F271FA77647BC427455C16D502DF87816E8318585F0214` |
| `ciiu 4.1 v2.xlsx` | Clasificación de actividades V03 | 224665 | `F5E6C7DDB03DDE33ADEB05537783277A3F9366FE8B0F4DDE4E71A85FFA2B582C` |
| `ciiu 4.1 v2.pdf` | Acompañante de clasificación V03 | 3493420 | `C4859E7695012CCE3B526D06058A4ACD0449C8327F356DEAEDC334F671304916` |
| `ACUERDO-MINISTERIAL-MDT-2025-195.pdf` | SBU 2026, referencia V09 para R0 | 283766 | `A81B86D162697847E6FE00B55606490EC4AAF0165172D21B85393DDF1E5B0A5F` |
| `Decreto_Ejecutivo_No._538_20261023221211.pdf` | Antecedente del SBU 2027 | 1739402 | `459837451BBA8BD6694D17919CD72EC96067C7F171D76813826C30F59F261F99` |
| `202101_SIEH_Marco-Maestro-de-Muestreo.pdf` | Contexto, excluido como referencia normativa | 1372490 | `B692830E61D5F8493BF106F42405EE1E301CB1E3503579890AA225EA00A3F63D` |

**Derivados — subcarpeta `derivados-MNE-06\`**

| Archivo | Rol | Bytes | SHA-256 |
|---|---|---:|---|
| `dpa2026_provincias_regiones.csv` | Provincias y regiones | 2150 | `A7AED6EC08A5188B10E309633818B94CFFC72A5FB63DE80AC4CE2ADACFFBA8B4` |
| `dpa2026_cantones.csv` | Cantones, padre y tipo | 7976 | `8A0531CE88878FF851AD95C07A0ACB51261746F775B57A36EAF3DE2FC28A92DE` |
| `dpa2026_cabeceras_alias.csv` | Alias de búsqueda | 11124 | `FF24579752B21CB887DA06DB37EB1E24CB74EB7EFC4DEBBBC89B19C2CEEBB06A` |
| `dpa2026_unidades_especiales_90.csv` | Unidades especiales | 273 | `9160622F9727EABA6F4CF236EBF4B74C33F4AD91D237019ACC9566D38EA15CBB` |
| `dpa2026_notas_fuente.csv` | Notas de la fuente | 423 | `FEFB81E03C4409809867C399858CF7B25ABA7AF71D9518CAD266911535984C50` |
| `ciiu41v2_secciones_grupos_v03.csv` | Correspondencia CIIU → V03 | 1503 | `8905CD53886E3F282F4C929E1A03D7697805A9DDF9CB307E12E6D8239825F960` |
| `transform_build.ps1` | Transformación local | 7880 | `22791116EF501A1A78658327A826061DA07112AFF3BEC7E014B1EF9BA1945230` |
| `transform_check.ps1` | Cotejo y generación del manifiesto | 4609 | `24C1717A5189D6BF43D2CF238E30B5125CF08FDB82D0B7E19DD545492EEF648E` |
| `MANIFIESTO_hashes.csv` | Manifiesto territorial local | 2049 | `7502CD40BF4C205A04F8EAA38ECE55E790BA458ED85E74733808701EFCF4E2AD` |
| `verificaciones.csv` | Evidencia de cotejos locales | 1485 | `2BF7B8D4C9B4D85F108D305D3FDCAE34E4616ACBEB384CD7FD5C87C1D264F825` |

## Recuperar en CASA

Después de que el responsable confirme el SHA publicado de 024-B.4, abrir PowerShell en CASA. Si `D:\THEMIS` aún no existe, clonar:

```powershell
git clone https://github.com/jorgeandresur18/THEMIS.git D:\THEMIS
```

Para una copia existente, ejecutar por bloques y detenerse si hay cambios locales, si `origin` no coincide o si falla el avance rápido. Conservar el trabajo local.

```powershell
Set-Location -LiteralPath 'D:\THEMIS'
git status --short
git remote get-url origin
```

```powershell
git switch main
git pull --ff-only origin main
git rev-parse HEAD origin/main
Get-FileHash -Algorithm SHA256 -LiteralPath 'docs/MNEMOSYNE-MNE-07-SHA256.txt'
```

Confirmar que `HEAD` coincide con `origin/main` y contiene el commit publicado de 024-B.4 (`git merge-base --is-ancestor <SHA-publicado> HEAD`; código de salida 0). La huella del manifiesto debe ser `87b3167b7b900f251f5f797fa1beb04c781059c514ed3ae1d1a212a377e8aebe`. Verificar los siete archivos contra el manifiesto y restaurar el respaldo de insumos por separado. Si 024-B.4 aún no está publicado, una clonación no recupera el cierre.

## Próximo incremento

**MNE-08, previa autorización expresa:** generador y validación de respuestas exclusivamente sintéticas para RF-42/PA-16, siguiendo el instrumento, diccionario, catálogo sintético y los 43 casos versionados. Registrar el impacto de V12/Q13 y V14/Q15.01 y resolver la armonización antes del congelamiento. Este relevo no inicia MNE-08.
