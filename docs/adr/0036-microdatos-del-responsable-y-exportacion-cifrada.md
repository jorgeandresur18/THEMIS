# ADR-0036: Microdatos del responsable y exportación cifrada

- **Estado:** **Propuesto** (057). Implementado y verificado en perfiles desechables, en la rama `work/her-11-sri`. Requiere la aprobación del responsable.
- **Fecha:** 2027-01-01.
- **Complementa:** [ADR-0035](0035-apertura-r1-por-el-responsable-y-panel-privado.md) (panel privado), sin sustituirlo. Se mantienen ADR-0021, ADR-0026 (retiro y diario), ADR-0027, ADR-0031 (referencia empresarial) y ADR-0033 (perfil real).

## Contexto

El panel de 053 y 056 solo muestra agregados. Para revisar la calidad de los datos de R1 y preparar el análisis, el responsable necesita ver cada cuestionario respondido y disponer de una copia de trabajo fuera del servidor.

La hoja P-v1.0, que aceptaron las personas participantes, fija tres límites:

1. «Solo el investigador responsable (Ing. Jorge Andrés Urgilés) puede ver las respuestas individuales».
2. Sobre la referencia de la organización: «ninguna cuenta de análisis puede leerlo».
3. Con el retiro, «se eliminarán su respuesta y los datos no agrupados que salieron de ella».

`research_analyst` no sirve para este acceso: puede escribir en `snapshot.record_publication` y se diseñó para el análisis agregado.

## Decisión

1. **Rol nuevo `research_microdata`** (r0013): sin ningún privilegio sobre tablas; solo ejecuta las funciones del esquema `microdata`.
   - Con `LOGIN` solo si existe su secreto; `NOINHERIT`; `statement_timeout` de 30 s.
   - En clústeres existentes se crea con `infra/postgres/microdata-role.sql`, antes de r0013; la migración comprueba sus atributos.
2. **Lo que se sirve:** un seudónimo (los primeros 16 hexadecimales de `sha256('THEMIS-MICRO-v1:' || response_id)`, que no se deriva del diario de retiros), las versiones del instrumento y del consentimiento, y las respuestas.
   - **Nunca** se sirven `response_id` (K01), K02, M02, `organisation_ref`, la campaña, la hora ni el orden de llegada. Las filas se ordenan por seudónimo.
   - En un perfil real solo se sirven las respuestas con la hoja `THM-CONSENT-S1-v1.0` o `THM-CHECK-CONSENT-S1-v1.0`. Una hoja nueva exige revisar su texto y una migración.
3. **Auditoría:** cada lectura (lista, vista, exportación y sello) queda en `microdata.access_log`, una tabla de solo inserción, protegida contra TRUNCATE, con la cuenta y la marca de retiros vigente. El panel registra además `research.panel_read` en el dominio A.
4. **Vista en el panel:** `/admin/microdatos` (lista) y `/admin/microdatos/{seudónimo}` (cuestionario con sus etiquetas). Solo se abren a las cuentas de `THEMIS_ADMIN_MICRODATA_ACCOUNTS`. Sin esa lista o sin el secreto, la vista responde 404, igual que a una cuenta no autorizada. Sigue siendo accesible solo por el túnel SSH.
5. **Exportación cifrada:** solo por SSH, con `up.sh microdata-export`.
   - El CSV (una fila por respuesta y una columna por variable) y el diccionario de variables se cifran con gpg (AES-256), con una frase que el responsable escribe al exportar y que no se guarda.
   - El CSV en claro nunca se escribe en disco.
   - La lectura y el sello (SHA-256 del CSV en claro) se hacen en una sola transacción.
   - El panel no exporta microdatos. No hay dependencias nuevas.
6. **Retiro:** la marca de retiros de cada exportación permite a `microdata.exports()` marcarla como **obsoleta** cuando después se aplica un retiro (`up.sh microdata-status`). Sus copias deben destruirse y debe generarse otra, para cumplir «se eliminarán … los datos no agrupados».

## Consecuencias

- El responsable ve y exporta cada respuesta sin identificadores directos, y cada acceso queda registrado.
- Las copias fuera del servidor son responsabilidad del responsable: cifradas, sin sincronización automática y destruidas cuando queden obsoletas. THEMIS no puede borrarlas por sí mismo.
- No se añade reautenticación reforzada: protegen la lista de cuentas, el túnel SSH y la auditoría.
- Los microdatos nunca se publican. Los resultados se siguen publicando solo agregados y con control de divulgación.
- `research_analyst` no cambia.
