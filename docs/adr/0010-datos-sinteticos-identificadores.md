# ADR-0010: Datos sintéticos, identificadores SYN y exclusión de personas naturales

- **Estado:** Aceptado (D-07, D-11)
- **Fecha:** 2026-12-13
- **Requisitos relacionados:** RF-02, RF-03, RF-04, RF-05, RF-23, RB-14; ERS §1

## Contexto
- Un RUC sintético de 13 dígitos podría coincidir con uno real y atribuir datos ficticios a una empresa existente.
- El RUC de una persona natural incluye su cédula y su razón social es un nombre personal, lo que entra en conflicto con RF-04.
- D-11 exige identificadores inequívocos sin depender de suposiciones sobre la asignación real de RUC.

## Decisión
1. **Identificador sintético:** `tax_id_kind = 'synthetic'` y `tax_id` con el patrón `^SYN[0-9]{10}$`. Un RUC real es numérico, así que **no puede coincidir por construcción**.
2. **Nombres sintéticos:** deben contener «SINTÉTICA» (por ejemplo, «EMPRESA SINTÉTICA 000042 S.A.») y no reproducir marcas ni nombres reales.
3. **Coherencia** forzada en BD: `is_synthetic ⇔ tax_id_kind = 'synthetic'`, patrón y nombre.
4. **Personas naturales excluidas:** `CHECK (taxpayer_type = 'company')`; las filas de persona natural o de tipo desconocido se rechazan en la importación.
5. **Fuentes reales bloqueadas** en 0.1: solo `license_status = 'synthetic'`. `permitted` exige términos verificados (fuera de 0.1).
6. **Expedientes:** `dataset_kind = 'synthetic'` obligatorio en 0.1.
7. **Certificados patronales:** `CHECK (is_synthetic)`.

## Alternativas consideradas
- **RUC numéricos con un código de provincia supuestamente inexistente:** depende de reglas de asignación no verificadas. Rechazada.
- **Mostrar solo el nombre comercial de las personas naturales:** sigue siendo un dato personal. Diferida a una revisión jurídica.

## Consecuencias
- (+) Imposible confundir datos sintéticos con reales; menor riesgo de difamación y privacidad.
- (−) La validación de formato distingue dos tipos de identificador; la UI muestra el tipo.

## Validación pendiente
Antes de usar fuentes reales: verificación jurídica de licencias y del algoritmo del dígito verificador del RUC.
