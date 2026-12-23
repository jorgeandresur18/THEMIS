-- r0005_robust_submission (2/2): TRUNCATE guards for the immutable registers (RR-M11-8).
-- 024-F.1 E2-b, R0/S0. Row triggers do not fire on TRUNCATE; only the owner could truncate,
-- and now neither the owner can. Every table with an UPDATE OR DELETE immutability trigger in
-- r0001 to r0004 gets a statement trigger that raises. Restoration (pg_restore into a new
-- database) never truncates. The fixture of the gate tamper suite still disables triggers.

DO $$
DECLARE
    target text;
BEGIN
    FOREACH target IN ARRAY ARRAY[
        'instrument.versions', 'instrument.fingerprint_algorithms', 'instrument.retired_codes',
        'instrument.version_consents', 'ops.version_anchors', 'admission.batches',
        'snapshot.snapshots', 'snapshot.salts', 'snapshot.versions', 'snapshot.rows',
        'snapshot.counters', 'snapshot.publications', 'withdrawal.applied_entries'
    ] LOOP
        IF to_regclass(target) IS NULL THEN
            RAISE EXCEPTION 'Falta un registro inmutable esperado';
        END IF;
        EXECUTE format(
            'CREATE TRIGGER no_truncate BEFORE TRUNCATE ON %s '
            'FOR EACH STATEMENT EXECUTE FUNCTION instrument.no_mutation()',
            target
        );
    END LOOP;
END
$$;

-- Fail closed if an immutable register is left without its guard.
DO $$
BEGIN
    IF (SELECT count(*) FROM pg_trigger AS t
        WHERE t.tgname = 'no_truncate' AND NOT t.tgisinternal
          AND (t.tgtype & 32) <> 0) <> 13 THEN
        RAISE EXCEPTION 'Protección contra TRUNCATE incompleta';
    END IF;
END
$$;
