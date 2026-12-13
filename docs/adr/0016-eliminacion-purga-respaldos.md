# ADR-0016: Eliminación, purga y respaldos

- **Estado:** Aceptado provisionalmente (D-12). **Requiere validación jurídica** (retenciones legales aplicables) antes de la Puerta B.
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-12, RNF-03, RNF-09, RNF-14

## Contexto
RF-12 exige que la eliminación impida el acceso y siga una política de respaldo. D-12 aprueba provisionalmente una ventana de purga de 30 días y pide definir el tratamiento de los respaldos y de las instantáneas.

## Decisión
1. **Eliminación lógica inmediata** de caso o cuenta: `deleted_at`; acceso cortado (404); si es la cuenta, las sesiones quedan revocadas.
2. **Purga física a los 30 días** (comando programado localmente): borrado en cascada del caso y todos sus dependientes, **incluidas evaluaciones, instantáneas `input_snapshot`, hallazgos y evaluaciones neutrosóficas**. El trigger de inmutabilidad admite el borrado solo desde el rol del proceso de purga.
3. **Lápidas** (`deletion_tombstones`): solo tipo de objeto, identificador UUID y fechas, sin contenido.
4. **Respaldos:** rotación con retención máxima propuesta de 30 días, de modo que un dato purgado desaparece de todos los respaldos en unos 60 días como máximo desde su eliminación.
5. **Restauración:** antes de reabrir el servicio se **reaplican las lápidas**; la operación se audita (`backup.restore`, `tombstones.reapply`).
6. **Auditoría:** conserva identificadores y acciones sin contenido sensible; su plazo de retención se fijará con asesoría jurídica.
7. **Fuera de control:** los informes HTML descargados por el usuario; se le informa.
8. En 0.1 los respaldos son locales y solo contienen datos sintéticos; la política se prueba igualmente (PA-13).

## Alternativas consideradas
- **Borrado físico inmediato:** impide corregir eliminaciones accidentales y complica la consistencia de los respaldos. Rechazada.
- **Cifrado por expediente con destrucción de clave (*crypto-shredding*):** eficaz con los respaldos, pero añade complejidad de gestión de claves. Candidata para la Puerta B si la validación jurídica lo aconseja.

## Consecuencias
- (+) Plazo máximo acotado de permanencia de datos; restauraciones seguras.
- (−) Requiere un proceso programado y disciplina operativa en la restauración.

## Validación pendiente
- Asesoría jurídica sobre plazos de retención obligatorios y bases de tratamiento.
- Definición de RPO/RTO (RNF-09).
