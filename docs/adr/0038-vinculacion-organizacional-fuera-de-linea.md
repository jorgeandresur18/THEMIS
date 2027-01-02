# ADR-0038: Vinculación organizacional resuelta fuera de línea por el investigador responsable

- **Estado:** **Propuesto** (060). **No implementado.** Requiere, en este orden:
  1. la revisión de la ERS que concilie RB-19 y PA-30 (B) con ADR-0031 (D-060-1);
  2. la aceptación del responsable (D-060-2) y su decisión sobre las respuestas de P-v1.0 (D-060-3);
  3. ADR-0039 aceptado.
- **Fecha:** 2027-01-02.
- **Sustituiría parcialmente**, una vez aceptado:
  - **ADR-0031 D31-05**, en «no se añade ninguna función de vinculación, ningún rol»: solo las tres funciones y el rol de abajo;
  - **ADR-0031 D31-06**, en «análisis por organización»: solo con los criterios de ADR-0039.
- **Se mantienen:** D31-01 a D31-04 y D31-07; ADR-0036, que sigue sin servir nunca `organisation_ref` en los microdatos; R-14; ADR-0021 y ADR-0026.
- **Análisis:** [ORG-LINKAGE-060](../ORG-LINKAGE-060.md).

## Contexto

La hoja P-v1.0 prevé agrupar las respuestas por organización y que solo el investigador responsable, con la clave, pueda saber a qué organización corresponde un código (C-2, C-3, C-5 y C-6). También promete que THEMIS no guarda el RUC ni el nombre (C-1) y que ninguna cuenta de análisis lee el código (C-5).

Hoy, en el servidor, la clave (en el proceso `api`, que solo escribe la referencia) y la capacidad de leer la referencia nunca coinciden en un mismo proceso. Esa es la garantía técnica de C-5.

## Decisión

| Id | Decisión |
|---|---|
| D38-01 | **La clave nunca resuelve referencias en el servidor.** Ni el panel, ni la base, ni ningún servicio nuevo la reciben. La resolución se hace solo en la computadora del responsable, con la clave tecleada desde su gestor de contraseñas. No se guarda en ningún archivo |
| D38-02 | **Ninguna correspondencia se guarda en THEMIS.** No se crea ninguna tabla, caché ni archivo del servidor que una la referencia con el RUC o con el nombre (C-1) |
| D38-03 | **Rol `research_linkage`** (migración aditiva `r0014_linkage`):<br>- sin privilegios sobre tablas; `NOINHERIT`; `statement_timeout` de 30 s;<br>- `LOGIN` solo si existe su secreto;<br>- lo usa solo `up.sh`, nunca el panel ni la API. Ejecuta solo las funciones `SECURITY DEFINER` de D38-04 |
| D38-04 | **Tres funciones, con su auditoría en la misma transacción:**<br>- `linkage.group_sizes()`: número de organizaciones con 1, de 2 a 4, de 5 a 9 y 10 o más respuestas. Sin referencias;<br>- `linkage.org_aggregates(cuenta)`: solo sobre la instantánea congelada tras el cierre de la campaña y como máximo dos veces por campaña. Por cada referencia con al menos **k_int** respuestas (ADR-0039) sirve `n` y los recuentos marginales de cada variable cerrada. Nunca filas, seudónimos, campaña ni hora;<br>- `linkage.one(cuenta, seudónimo, motivo)`: la referencia de una sola respuesta, solo si su hoja está en la lista de hojas que informan de la consulta individual (inicialmente vacía; P-v1.1 la añadiría). El motivo es obligatorio y se registra |
| D38-05 | **`linkage.access_log`:** solo inserciones, protegido contra TRUNCATE, con la cuenta, la función, el motivo, la marca de retiros y el SHA-256 de lo servido. Nunca la referencia |
| D38-06 | **Exportación por SSH** (`up.sh linkage-export org-analysis` o `up.sh linkage-export quality-check <seudónimo> <motivo>`):<br>- cifrada con gpg (AES-256) y una frase que no se guarda;<br>- nada en claro en disco ni en el journal (`--log-driver none`);<br>- sellada con su SHA-256;<br>- `up.sh linkage-status` la marca obsoleta cuando después se aplica un retiro;<br>- `up.sh linkage-purge` borra las copias del servidor |
| D38-07 | **Guion fuera de línea** (`scripts/research/linkage_resolve.py`, solo la biblioteca estándar):<br>- lee la exportación descifrada y el catálogo público H11 fijado por la campaña, comprobado por su SHA-256, y pide la clave;<br>- recalcula `ORG-` + HMAC de cada RUC con la misma etiqueta que `admission/organisations.py`;<br>- produce un informe local con la razón social, el RUC, el tipo, la actividad, la provincia y el enlace a la ficha pública de `/directorio`;<br>- no tiene red, no escribe la clave y cifra su salida |
| D38-08 | **Panel:** lista las exportaciones de vinculación (sello, propósito, vigente u obsoleta) y los tamaños de grupo, con la supresión de ADR-0039. **Nunca nombres, RUC ni referencias.** El acceso sigue como en ADR-0035 y ADR-0036 |
| D38-09 | **Respuestas de P-v1.0:** solo `group_sizes` y `org_aggregates` (facultades F-2 y F-3), salvo la decisión D-060-3 C del responsable. `one` no devuelve nada para ellas |

## Consecuencias

- El análisis por organización es posible sin que ningún componente en línea reúna la clave y la referencia.
- La consulta individual queda reservada a hojas que la informen expresamente, y siempre con un motivo registrado.
- La custodia de las copias fuera del servidor es responsabilidad del responsable, como en ADR-0036: cifradas, sin sincronización automática y destruidas cuando queden obsoletas o acabe el análisis.
- **Riesgo residual:**
  - quien tenga la clave, la exportación y el catálogo puede resolver la organización de un agregado;
  - una petición de terceros sobre la clave sigue abierta (V-02, pregunta 2).
- **Alternativas descartadas:**
  - resolver en el panel, porque exige dar la clave al panel o guardar la correspondencia;
  - una tabla referencia-RUC, por C-1;
  - filas individuales con la referencia en `org-analysis`, porque cruzadas con los microdatos dan la consulta individual;
  - resolver en el servidor con la clave de `api`, porque reúne la clave y la lectura en un mismo lugar.
- **Pruebas exigidas antes de aceptar la implementación:**
  - privilegios de `research_linkage`;
  - ninguna fila en `org_aggregates`;
  - nada servido por debajo de k_int;
  - `one` vacío con P-v1.0;
  - auditoría y obsolescencia tras un retiro;
  - guion fuera de línea con datos sintéticos y una clave `SYN`;
  - ensayo de `r0014` sobre un clúster con datos sintéticos;
  - ninguna página del panel con un número de 13 cifras.
