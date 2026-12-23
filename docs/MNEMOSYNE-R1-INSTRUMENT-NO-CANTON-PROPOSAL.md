# MNEMOSYNE — Propuesta de instrumento para R1 sin cantón (024-F.1 E2)

**Estado:** **propuesta registrada**, sin aprobación, sin implementar y sin registrar en ningún almacenamiento. El responsable la autorizó a registrarse en 024-F.1 E2, conservando las versiones anteriores y **sin congelar el instrumento**. Su origen es la decisión preliminar de E1 ([registro](R1-PREPARATION-E1.md#1-decisiones-preliminares-registradas)).

**Límites:**

- No modifica D-20 (autorizada: provincia y cantón opcionales).
- No modifica el instrumento `SYN-INSTR-S0-v0.2`, el diccionario `SYN-DICT-v0.2`, el cuestionario S0, el protocolo, el preregistro, el consentimiento ni ninguna versión anclada o con huella.
- No congela el instrumento para R1.
- No habilita R1. Solo datos sintéticos.

## 1. Qué se propone

| Elemento | Versión vigente (se conserva intacta) | Propuesta para R1 |
|---|---|---|
| Lugar efectivo de trabajo | V17 (tipo de lugar), V02 (provincia opcional), V16 (cantón opcional, dependiente de V02 y de `fixed_site`); V01 (región) derivada | V17 y V02 sin cambios; **sin V16**; V01 derivada igual |
| Pregunta del formulario | Q3, «Cantón o ciudad cabecera» | Se elimina |
| Tablas del plan de análisis | T-12 (provincia: T-12a V05 × V02, T-12b V04 × V02) y T-13 (cantón: solo V05 × V16, excepcional) | **T-12 se mantiene**; **T-13 se elimina** |
| PI-5 y OE-5 | E1 por región, provincia y, excepcionalmente, cantón | E1 por región y provincia; V04 sin cambios (región y provincia) |
| Catálogo territorial | `SYN-CAT-v1` con cantones | Mismo catálogo; los cantones dejan de usarse en el formulario |

**Corrección del registro de E1:** E1 indicaba que «T-12 y T-13 desaparecen del plan de análisis». No es así: T-12 es la tabla de provincia y se mantiene; solo desaparece T-13, la de cantón. El estudio de E0 ya mostró que ninguna tabla publicaba cantón con 300, 400 ni 500 respuestas ([registro E0](R1-PREPARATION-E0-RECORD.md)).

## 2. Motivo

- **Minimización y riesgo de reidentificación:** el cantón es la variable territorial más fina del instrumento. Con un tamaño de 400 a 500 respuestas, T-13 queda suprimida casi por completo, mientras V16 se sigue recogiendo y custodiando (RNF-16, RB-19).
- **Utilidad:** en E0, T-13 no publicó ninguna celda con 300, 400 ni 500 respuestas. Quitar V16 no reduce lo publicable observado. El efecto exacto sobre las demás tablas requiere analizar la versión nueva (PA-23).
- **Carga para la persona:** una pregunta menos.

## 3. Lo que exigiría adoptarla

Ninguno de estos pasos está autorizado ni hecho:

1. **Decisión expresa del responsable que modifique D-20 para R1.** La versión vigente se conserva para R0/S0.
2. **Versiones nuevas**, sin editar las protegidas:
   - instrumento, con el código propuesto `SYN-INSTR-S0-v0.3` (pendiente de asignación definitiva);
   - diccionario, con la ficha de V16 retirada y los saltos de V02 revisados;
   - cuestionario;
   - plan de análisis sin T-13 y PI-5 ajustado.

   Cada una con su huella y su trazabilidad (MNE-06 y MNE-07).
3. **Casos sintéticos y validación** de la versión nueva con el generador de `research/mnemosyne/` (MNE-08) y PA-23 sobre esa versión.
4. **Código, en un incremento propio y autorizado:**
   - `require_supported_items` en `domain/rules.py` hoy exige V16 entre las variables de presentación;
   - registro y anclaje de la versión (inventario y anclas);
   - pregunta Q3 del formulario web;
   - huella `PINNED_FINGERPRINT`;
   - tablas de análisis.
5. **Revisión del instrumento** por el revisor que se designe, y **revisión cognitiva** (CP-09 y CP-10) antes de cualquier persona.
6. **Congelamiento** para R1 solo después de lo anterior, de PP-14 y de CP-12 (verificación formal del manifiesto territorial; distinta del criterio CP-12 de la Puerta B-R).

## 4. Consecuencias y riesgos

- PI-5 pierde el nivel cantonal, que en la práctica no era publicable.
- Las respuestas de R0/S0 con V16 siguen siendo válidas para su versión. Una campaña de R1 solo admitiría la versión nueva (`admission.campaign_versions`).
- Si el revisor del instrumento o el comité de ética piden conservar el cantón, la propuesta se retira sin efecto sobre lo vigente.

## 5. Estado

| Paso | Estado |
|---|---|
| Registro de la propuesta | Hecho (este documento) |
| Decisión sobre D-20 para R1 | Pendiente |
| Versiones nuevas y huellas | Pendiente |
| Validación sintética y PA-23 | Pendiente |
| Implementación | Pendiente; requiere autorización propia |
| Congelamiento para R1 | **No congelado** |
