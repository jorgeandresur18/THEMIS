-- r0003_snapshots: frozen snapshots for the descriptive analysis (MNE-09).
-- ADR-0024 (Proposed), ADR-0021 §6.1 and AC-25. Synthetic data only, R0/S0. No downgrade.

-- 1. Preconditions: fail closed before any DDL.
DO $$
BEGIN
    IF (SELECT array_agg(version_num::text ORDER BY version_num) FROM ops.alembic_version)
        IS DISTINCT FROM ARRAY['r0002_batch_intake'] THEN
        RAISE EXCEPTION 'r0003 requiere exactamente la revisión r0002_batch_intake';
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname = 'research_analyst' AND rolcanlogin
            AND NOT rolsuper AND NOT rolcreaterole AND NOT rolcreatedb
            AND NOT rolreplication AND NOT rolbypassrls
    ) OR EXISTS (
        SELECT 1 FROM pg_auth_members AS m JOIN pg_roles AS r ON r.oid = m.member
        WHERE r.rolname = 'research_analyst'
    ) OR EXISTS (
        SELECT 1 FROM pg_auth_members AS m JOIN pg_roles AS r ON r.oid = m.roleid
        WHERE r.rolname = 'research_analyst'
    ) THEN
        RAISE EXCEPTION 'Falta el rol de análisis con los atributos exigidos';
    END IF;
    IF (SELECT array_agg(extname::text ORDER BY extname) FROM pg_extension)
        IS DISTINCT FROM ARRAY['plpgsql'] THEN
        RAISE EXCEPTION 'Extensiones no autorizadas en el clúster científico';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_class AS c JOIN pg_namespace AS n ON n.oid = c.relnamespace
        WHERE n.nspname IN ('snapshot', 'aggregate')
    ) OR EXISTS (
        SELECT 1 FROM pg_proc AS p JOIN pg_namespace AS n ON n.oid = p.pronamespace
        WHERE n.nspname IN ('snapshot', 'aggregate')
    ) THEN
        RAISE EXCEPTION 'Los esquemas reservados de instantáneas no están vacíos';
    END IF;
END
$$;

-- 2. Audit action of the freeze (the r0002 constraint has a fixed name).
ALTER TABLE audit.events DROP CONSTRAINT events_action_domain;
ALTER TABLE audit.events ADD CONSTRAINT events_action_domain CHECK (action IN (
    'register_algorithm', 'register_retired_code', 'register_version',
    'approve_version', 'retire_version', 'approve_campaign', 'configure_campaign',
    'request_campaign_transition', 'transition_campaign', 'correct_campaign',
    'admit_batch', 'reject_batch_closed', 'reject_batch_capacity', 'reject_batch_invalid',
    'freeze_snapshot'
));

-- 3. Frozen content. No K01 nor K02, no time of day, no insertion order, no physical row
-- identity: rows are keyed by sha256(salt || K01) with a salt of the snapshot (AC-25) and
-- written in that order, so their physical order is not the arrival order (024-E.4 DB-1). The
-- salt is kept apart with no grant: only research_owner (and research_migrator, its member),
-- the bootstrap superuser and research_backup (pg_read_all_data, for the dumps) read it.
-- It is kept so that D-19 (what a withdrawal does to frozen snapshots) stays open for
-- MNE-11; the analyst never sees it.
CREATE TABLE snapshot.snapshots (
    code instrument.synthetic_code PRIMARY KEY
        CHECK (code ~ '^SYN-SNAP-[A-Za-z0-9._-]{1,64}$'),
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    campaign_status text NOT NULL CHECK (campaign_status IN ('paused', 'closed')),
    campaign_opens_on date NOT NULL,
    campaign_deadline_on date NOT NULL,
    frozen_on date NOT NULL,
    row_count integer NOT NULL CHECK (row_count >= 0),
    schema_revision text NOT NULL CHECK (schema_revision = 'r0003_snapshots'),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);

CREATE TABLE snapshot.salts (
    snapshot instrument.synthetic_code PRIMARY KEY REFERENCES snapshot.snapshots,
    salt bytea NOT NULL CHECK (octet_length(salt) = 32),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);

CREATE TABLE snapshot.versions (
    snapshot instrument.synthetic_code NOT NULL REFERENCES snapshot.snapshots,
    code instrument.synthetic_code NOT NULL,
    kind text NOT NULL CHECK (kind IN ('dictionary', 'catalog', 'consent', 'instrument')),
    algorithm instrument.synthetic_code NOT NULL,
    canonical_payload bytea NOT NULL,
    fingerprint instrument.sha256_hex NOT NULL,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (snapshot, code)
);

CREATE TABLE snapshot.rows (
    snapshot instrument.synthetic_code NOT NULL REFERENCES snapshot.snapshots,
    sort_key bytea NOT NULL CHECK (octet_length(sort_key) = 32),
    instrument_version instrument.synthetic_code NOT NULL,
    consent_text_version instrument.synthetic_code NOT NULL,
    answers jsonb NOT NULL CHECK (jsonb_typeof(answers) = 'object'),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (snapshot, sort_key),
    FOREIGN KEY (snapshot, instrument_version) REFERENCES snapshot.versions
);

CREATE TABLE snapshot.counters (
    snapshot instrument.synthetic_code NOT NULL REFERENCES snapshot.snapshots,
    instrument_version instrument.synthetic_code,
    code text NOT NULL,
    channel text,
    value bigint NOT NULL CHECK (value >= 0),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    UNIQUE NULLS NOT DISTINCT (snapshot, instrument_version, code, channel)
);

CREATE TRIGGER snapshots_immutable BEFORE UPDATE OR DELETE ON snapshot.snapshots
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER snapshot_salts_immutable BEFORE UPDATE OR DELETE ON snapshot.salts
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER snapshot_versions_immutable BEFORE UPDATE OR DELETE ON snapshot.versions
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER snapshot_rows_immutable BEFORE UPDATE OR DELETE ON snapshot.rows
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER snapshot_counters_immutable BEFORE UPDATE OR DELETE ON snapshot.counters
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();

-- 4. The freeze: research_operator only, one campaign in pause or closed, all or nothing.
-- MNE-11 must add here the exclusion of withdrawn responses before any withdrawal exists
-- (ADR-0021 §7.5, step 2); until then the withdrawal schema has no objects.
CREATE FUNCTION snapshot.freeze(p_campaign text, p_code text) RETURNS integer
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
    salt bytea;
    frozen integer;
BEGIN
    IF p_code IS NULL OR p_code !~ '^SYN-SNAP-[A-Za-z0-9._-]{1,64}$' THEN
        RAISE EXCEPTION 'Código de instantánea no válido';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_class AS c JOIN pg_namespace AS n ON n.oid = c.relnamespace
        WHERE n.nspname = 'withdrawal'
    ) THEN
        RAISE EXCEPTION 'El retiro requiere revisar el congelamiento antes de usarlo';
    END IF;
    -- Same lock as admission and batch intake: no response enters while freezing.
    SELECT * INTO campaign FROM admission.campaigns AS c WHERE c.code = p_campaign FOR UPDATE;
    IF NOT FOUND OR campaign.status NOT IN ('paused', 'closed') THEN
        RAISE EXCEPTION 'Solo se congela una campaña existente en pausa o cerrada';
    END IF;
    IF EXISTS (SELECT 1 FROM snapshot.snapshots AS s WHERE s.code = p_code) THEN
        RAISE EXCEPTION 'La instantánea ya existe';
    END IF;

    SELECT count(*)::integer INTO frozen FROM corpus.responses AS r WHERE r.campaign = p_campaign;
    salt := decode(replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', ''), 'hex');
    INSERT INTO snapshot.snapshots (
        code, campaign, campaign_status, campaign_opens_on, campaign_deadline_on, frozen_on,
        row_count, schema_revision
    ) VALUES (
        p_code, p_campaign, campaign.status,
        (campaign.opens_at AT TIME ZONE 'America/Guayaquil')::date,
        (campaign.deadline AT TIME ZONE 'America/Guayaquil')::date,
        (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date,
        frozen, 'r0003_snapshots'
    );
    INSERT INTO snapshot.salts (snapshot, salt) VALUES (p_code, salt);
    -- Instrument versions of the campaign and every version they depend on.
    WITH RECURSIVE needed(code) AS (
        SELECT cv.instrument_version::text FROM admission.campaign_versions AS cv
        WHERE cv.campaign = p_campaign
        UNION
        SELECT vc.consent_code::text FROM instrument.version_consents AS vc
        JOIN admission.campaign_versions AS cv ON cv.instrument_version = vc.version_code
        WHERE cv.campaign = p_campaign
        UNION
        SELECT d.code FROM needed AS n
        JOIN instrument.versions AS v ON v.code = n.code
        CROSS JOIN LATERAL (VALUES (v.dictionary_code::text), (v.catalog_code::text)) AS d(code)
        WHERE d.code IS NOT NULL
    )
    INSERT INTO snapshot.versions (snapshot, code, kind, algorithm, canonical_payload, fingerprint)
    SELECT p_code, v.code, v.kind, v.algorithm, v.canonical_payload, v.fingerprint
    FROM instrument.versions AS v JOIN needed AS n ON n.code = v.code;

    INSERT INTO snapshot.rows (
        snapshot, sort_key, instrument_version, consent_text_version, answers
    )
    SELECT p_code, sha256(salt || convert_to(r.response_id, 'UTF8')),
           r.instrument_version, r.consent_text_version, r.answers
    FROM corpus.responses AS r
    WHERE r.campaign = p_campaign
    -- Written in salted-key order (024-E.4 DB-1): the physical order (ctid, also in the dumps)
    -- follows sort_key, not corpus; the free space map may still put a smaller row in an
    -- earlier page, which depends on row sizes, never on arrival. Rows never mutate.
    ORDER BY 2;
    IF (SELECT count(*) FROM snapshot.rows AS s WHERE s.snapshot = p_code) <> frozen THEN
        RAISE EXCEPTION 'Instantánea incompleta';
    END IF;

    INSERT INTO snapshot.counters (snapshot, instrument_version, code, channel, value)
    SELECT p_code, c.instrument_version, c.code, c.channel, c.value
    FROM admission.counters AS c
    WHERE c.campaign = p_campaign;

    INSERT INTO audit.events (action, object_code) VALUES ('freeze_snapshot', p_code);
    RETURN frozen;
END
$$;

-- 5. Privileges. Default privileges already withhold EXECUTE from PUBLIC.
REVOKE EXECUTE ON FUNCTION snapshot.freeze(text, text) FROM PUBLIC;
GRANT USAGE ON SCHEMA snapshot TO research_operator, research_analyst;
GRANT EXECUTE ON FUNCTION snapshot.freeze(text, text) TO research_operator;
GRANT SELECT ON snapshot.snapshots, snapshot.versions, snapshot.rows, snapshot.counters
    TO research_analyst;
