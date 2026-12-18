# HER-04 · Precisión documental de AC-10 sobre `plpgsql` (R0/S0)

**Estado:** propuesta preparada en 024-C.13, por autorización del responsable, **pendiente de su aceptación expresa**. Alcance exclusivo: entorno científico desechable R0/S0. Complementa la lectura de [ADR-0021](adr/0021-almacenamiento-cientifico-independiente.md) §6.1, §10 y AC-10, y la prueba negativa 2. **No modifica el texto de ningún ADR aceptado**; si se acepta, rige como precisión interpretativa, igual que las precisiones del [acta 024-C.10](HERMES-ADR-0022-ACCEPTANCE.md).

## 1. Texto de la precisión

> **P-AC10-01.** En ADR-0021 §6.1, §10 y AC-10, «ninguna extensión» significa que, en la base científica, `pg_extension` contiene **exclusivamente** `plpgsql` en el esquema `pg_catalog`. Es el lenguaje procedimental incorporado que `initdb` instala en `template1` en toda instalación de PostgreSQL 17. No es una dependencia ni una extensión añadida por THEMIS. Ninguna migración, rol ni procedimiento científico ejecuta `CREATE EXTENSION`.
>
> **P-AC10-02.** Se cumple AC-10 cuando se dan a la vez las condiciones siguientes:
> - `pg_extension = {(plpgsql, pg_catalog)}`;
> - `pg_foreign_server`, `pg_foreign_data_wrapper`, `pg_publication` y `pg_subscription` están vacíos;
> - `CREATE EXTENSION dblink` y `CREATE EXTENSION postgres_fdw` se rechazan para todos los roles de conexión;
> - la compuerta de arranque se niega a abrir ante cualquier otra extensión.
>
> **P-AC10-03.** La precisión no autoriza ninguna otra extensión, tampoco las de confianza (*trusted*). Incorporar una requiere un ADR nuevo.

## 2. Control implementado

- `themis.research.storage.version_gate.verify_extensions` compara `pg_extension` (nombre y esquema) con `AUTHORIZED_EXTENSIONS = (("plpgsql", "pg_catalog"),)`.
- Se ejecuta dentro de la transacción `REPEATABLE READ` y `READ ONLY` de la compuerta, después de la identidad y la revisión, y antes del inventario anclado. También la ejecuta la operación `provision`, que invoca la compuerta al terminar.
- Cualquier diferencia hace fallar la compuerta con un mensaje saneado. Al fallar la compuerta, `research-storage-ready` y los servicios que dependen de ella no se ejecutan.

| Evidencia | Resultado (024-C.13) |
|---|---|
| `tests/test_research_version_gate.py` | 2 pruebas y 5 subcasos: se acepta solo `plpgsql`/`pg_catalog`; se rechazan una extensión adicional, `plpgsql` en otro esquema y un catálogo vacío |
| `scripts/research/check_gate.ps1`, T13 | `pgcrypto` creada por el superusuario de arranque (accesorio): la compuerta se niega; tras retirarla, abre |
| `check_gate.ps1`, T14 | `dblink` creada por el superusuario de arranque: la compuerta se niega; tras retirarla, abre |
| `check_gate.ps1`, T15 | `pgcrypto` creada por `research_owner` (mediante `research_migrator`): **la creación tiene éxito**, la compuerta se niega y, tras retirarla, abre |
| `check_postgres_extended.py` | `pg_extension = {plpgsql}`; `dblink` y `postgres_fdw` rechazadas a los seis roles de conexión; sin servidores remotos, envoltorios, publicaciones ni suscripciones |

## 3. Limitaciones registradas

1. **Comprobación solo en el arranque.** La compuerta verifica el estado al abrir; no vigila de forma continua. Una extensión creada por un rol privilegiado después de una apertura correcta permanece hasta el siguiente arranque, que entonces se detiene. No se cierra la ventana entre comprobación y uso.
2. **Riesgo residual demostrado (T15).** `research_owner` es propietario de la base y tiene `CREATE` sobre ella, de modo que puede instalar extensiones *trusted* (por ejemplo, `pgcrypto`). Las funciones operativas no lo exponen y los roles `research_app`, `research_operator`, `research_approver`, `research_analyst` y `research_backup` no pueden hacerlo. Pero una migración o una sesión del migrador sí podría. Hoy lo mitigan la revisión de migraciones, la compuerta en el siguiente arranque y la prueba de integración.
3. **Superusuario de arranque.** `research_admin` puede crear cualquier extensión, desactivar disparadores o alterar la propia comprobación. El control no protege frente a él; su credencial queda fuera del proceso de aplicación y, en las pruebas, se usa solo como accesorio.
4. **Ámbito de la base.** La compuerta inspecciona `themis_research_test`. Las bases `postgres` y `template1` del mismo clúster tienen solo `plpgsql`, pero no se comprueban en cada arranque. Los roles operativos no tienen `CONNECT` sobre ellas.
5. **Servidores remotos y publicaciones.** Se verifican en la integración (P-AC10-02), no en la compuerta. Su creación exige privilegios de los que carecen los roles operativos.

**Refuerzos posibles, no implementados (requieren autorización):**
- extender la compuerta a servidores remotos, publicaciones y suscripciones;
- un disparador de eventos instalado por el superusuario en `init-research.sh` que rechace `CREATE EXTENSION` en tiempo de ejecución. Cambiaría la inicialización del clúster y requiere su propio análisis.
