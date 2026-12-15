# DIKE — Registro de reglas versionadas

> **PROMPT 023-B:** el registro ya no acepta manifiestos ni artefactos aportados por el llamador. Las reglas se registran desde el catálogo empaquetado con huellas calculadas por el servidor, mediante el login `themis_rules`; la aplicación conserva solo lectura. Ver [remediación](DIKE-REMEDIATION-023B.md#3-a-02--catálogo-verificable-de-reglas-adr-0005).

**PROMPT 021 · DIK-08 · ERS v0.7.** El registro de uso interno no implementa evaluaciones. `AFF-001` identifica D2 y el propósito de comparar períodos trabajados y cobertura de afiliación. La revisión `0.1.0` es un borrador sin referencia ni huella de lógica ejecutable; su manifiesto conserva las huellas exactas de la especificación, controles, oráculos R2 y aprobación que contiene OBS-01/02. El registro acepta identidades sintéticas de prueba `SYN-*`; ninguna de las demás reglas del producto se ejecuta en este corte.

## Persistencia y activación

| Tabla | Contrato implementado |
|---|---|
| `legal_rules` | Código único, título, propósito y una dimensión. Sin agregación entre dimensiones. |
| `legal_rule_versions` | Versión única por código, alcance sintético, jurisdicción `EC`, madurez `experimental`, vigencia `[desde, hasta)`, política exacta, referencias, código/hash disponible y manifiesto. La base rechaza superponer activas del mismo código. |
| `evidence_policy_versions` | Versiones de `SYN-AFFILIATION`: catálogo v1.0.0 fijado por las huellas de sus escenarios, procedimiento `SYN-MANIFEST`, propósito `affiliation_support`, alcance sintético, política de observación desconocida y retrospectiva. `1.0.0` conserva el identificador que ya grababa `0009`; la FK protege comprobaciones existentes. |
| `rule_reviews`, `rule_registry` | Revisión técnica del manifiesto exacto; contador transaccional de cambios para la futura recaptura DIK-09. |

Los manifiestos se conservan como bytes JSON UTF-8 con formato `1`, claves ordenadas, fechas ISO y SHA-256. La selección coteja los bytes canónicos, la referencia a política, las huellas de catálogo y los artefactos exactos de lógica y dependencias entregados por el servidor. Los manifiestos no se interpretan como código ni provocan importaciones. Sin regla activa para `as_of` se obtiene `rule_not_available`; si faltan dependencias o integridad, `dependency_not_available`. No se usa la versión más reciente como sustituto.

El servicio abre `administration` bajo bloqueo de ciclo de vida y exige que el punto de control coincida. PostgreSQL comprueba la sesión activa y el rol `rules_admin` para registro, activación y retiro; `legal_reviewer` puede registrar revisión técnica. Son roles existentes: no se crean revisores ni validaciones de carácter jurídico. El administrador puede activar un borrador experimental autorizado; si se hizo una revisión, el activador debe ser otra persona. La autorización vincula el SHA-256 esperado. Un retiro es terminal y conserva versiones y revisiones. La activación se serializa bajo bloqueo de registro y se protege con restricciones de exclusión; una regla activa impide retirar su política. El rol de aplicación no tiene escritura directa sobre las tablas del registro. La auditoría guarda acción, actor, resultado y destino administrativo, sin datos de expedientes.

El comando interno `python -m themis.dike.rules.sync <manifiesto.json>` registra borradores en una instalación local configurada. Solicita una sesión de `rules_admin` de forma interactiva sin mostrarla ni admitirla como argumento. La activación sigue siendo una operación separada del servicio interno.

## Elegibilidad temporal

El filtro puro recibe la vista autorizada de un futuro capturador, la política elegida, `as_of` y el instante operativo fijo `T`. Usa días civiles de Guayaquil: ocurrencia al corte inclusivo, vigencia documental al corte, operación y vencimiento de comprobaciones en `T`. Conserva inclusión, exclusión y motivos. Una incorporación tardía de fuente anterior puede entrar; una nueva observación o emisión posterior queda excluida de forma predeterminada. `explicit_source` requiere un permiso confiable de la vista para la fuente/revisión, ámbito, intervalo y huella exacta de política; este incremento no crea un almacén de permisos retrospectivos por expediente ni siembra excepciones.

La rectificación solo conserva fechas si se acredita el mismo acto de origen; las fechas no demostradas permanecen desconocidas. La aptitud se representa aparte de la elegibilidad temporal. Una comprobación de otra política, fuente o afirmación no se hereda. La base de `0009` solo emite para su política `1.0.0`; emitir para revisiones posteriores requiere una ampliación autorizada. Cuando un documento de `0009` carece de vigencia demostrada no se le asigna una por defecto. No se implementan segmentación, indicadores, `knowledge_cutoff`, ni reconstrucción histórica.

## Migración y actualización controlada

`0010_versioned_rules` sucede a `0009_affiliation_evidence`; mantiene datos anteriores y añade la referencia a política sin reclasificar comprobaciones. El downgrade elimina el registro nuevo, retira su FK y conserva las entradas históricas de auditoría. Verificar el downgrade solo en copias desechables. El restaurador admite respaldos válidos de `0009`, pero desde PROMPT 023-A solo los migra con autorización explícita ([ATLAS-ENVIRONMENTS](ATLAS-ENVIRONMENTS.md)); sin ella la instalación queda cerrada.

Restaurar recupera el registro contenido en la copia, no las activaciones posteriores a ella. Una futura reproducción deberá comprobar la versión y los artefactos exactos capturados, y declarar una dependencia no disponible si la copia no los contiene.

Para actualizar un perfil habitual, autorizar primero la ventana local y seguir el [procedimiento de ATLAS](ATLAS-ENVIRONMENTS.md#4-migración-autorizada-de-un-entorno-persistente) (desde PROMPT 023-A, `startup` ya no migra bases existentes); verificar cabeza `0010_versioned_rules`, catálogo, comprobaciones existentes, estado del diario y humo antes de reabrir. En caso de fallo conservar el cierre y resolver en una copia desechable. PROMPT 021 no actualiza dev/demo habituales.

## Dependencias de DIK-09

Autorizar por separado la lógica pura AFF-001, los insumos de ocurrencia y vigencia demostrados, la captura transaccional de expediente y generación del registro, la revalidación antes de persistir, y el manifiesto de una instantánea inmutable. La documentación aprobada y los criterios OBS-01/02 se conservan; antes de cualquier lectura probatoria, SSR, reproducción o descarga se debe aprobar y verificar OBS-02 hasta la última salida controlada. PA-04, PA-06, APO-07 y Puerta B no se cierran con este incremento.
