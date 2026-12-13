# ADR-0020: Restauración segura y registro de eliminación

- **Estado:** Provisional (D-12); sustituye la política de restauración de ADR-0016, que se conserva como antecedente.
- **Requisitos:** RF-12, RNF-09/14, PA-13.

## Decisión

El entorno conserva un registro separado del respaldo de PostgreSQL, bajo permisos restringidos, con secuencia verificable, tipo, UUID y fecha de solicitud; nunca contenido. El registro debe permanecer disponible al restaurar una copia antigua. La copia y sus metadatos identifican el entorno y el punto hasta el que puede verificarse la continuidad del registro. Mantener marcadores al menos mientras alguna copia pueda reintroducir el objeto; autorizar su expiración solo con inventario de copias comprobado.

Registrar la intención duradera **antes** de confirmar el borrado en BD. El marcador es irrevocable y bloquea el acceso al objeto (y a sus hijos) desde que es efectivo; una operación concurrente no puede responder por un objeto marcado después del punto de confirmación. Aplicar el borrado lógico y revocar las sesiones de cuenta, con confirmación al cliente solo cuando registro y BD estén consistentes. Si falla la segunda escritura, tratar la intención como eliminación pendiente, conservar el bloqueo y reconciliar idempotentemente antes de volver a servir ese ámbito. Si no se puede verificar el registro, fallar cerrado; no responder éxito anticipado.

Purga operativa dentro de 30 días desde la solicitud confirmada, incluyendo instantáneas, informes y resultados; copias hasta 30 días desde su creación. El último respaldo que contenga datos eliminados puede durar hasta 60 días desde la solicitud. No publicar una promesa de purga simultánea en todos los medios.

Restaurar en aislamiento: cotejar continuidad e identidad del registro, reaplicar borrados lógicos y fechas originales, purgar lo ya vencido, invalidar todas las sesiones e invitaciones restauradas, verificar integridad y auditar antes de reabrir. Si no es posible garantizar la cobertura de las marcas, no reabrir.

## Validación

DIKE: borrado, recuperación de escritura incompleta y restauración sintética anterior a la solicitud, antes y después de vencer el plazo, incluidas sesiones e invitaciones. Puerta B: ensayo operativo completo, validación jurídica de plazos, dependencias y acceso, cifrado, RPO/RTO y tratamiento de referencias históricas.
