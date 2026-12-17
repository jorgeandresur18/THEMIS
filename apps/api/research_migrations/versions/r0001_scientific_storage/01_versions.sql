-- PostgreSQL 17; relies on the built-in PL/pgSQL language. Installs no extension.
SET LOCAL search_path = pg_catalog;
CREATE SCHEMA instrument;
CREATE SCHEMA admission;
CREATE SCHEMA corpus;
CREATE SCHEMA audit;
CREATE SCHEMA withdrawal;
CREATE SCHEMA snapshot;
CREATE SCHEMA aggregate;

CREATE DOMAIN instrument.synthetic_code AS text
    CHECK (VALUE ~ '^SYN-[A-Za-z0-9][A-Za-z0-9._-]{0,126}$');

CREATE DOMAIN instrument.sha256_hex AS text CHECK (VALUE ~ '^[0-9a-f]{64}$');

CREATE TABLE audit.events (
    action text NOT NULL CHECK (action IN (
        'register_algorithm', 'register_retired_code', 'register_version',
        'approve_version', 'retire_version', 'approve_campaign', 'configure_campaign',
        'request_campaign_transition', 'transition_campaign', 'correct_campaign'
    )),
    object_code instrument.synthetic_code NOT NULL,
    artifact_fingerprint instrument.sha256_hex,
    actor name NOT NULL DEFAULT session_user,
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    CHECK ((action IN ('register_algorithm', 'approve_version')) = (artifact_fingerprint IS NOT NULL))
);

CREATE TABLE instrument.fingerprint_algorithms (
    code instrument.synthetic_code PRIMARY KEY CHECK (code IN ('SYN-FP-1', 'SYN-FP-2')),
    canonical_payload bytea NOT NULL,
    fingerprint instrument.sha256_hex NOT NULL
        CHECK (fingerprint = encode(sha256(canonical_payload), 'hex')),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);

CREATE TABLE instrument.versions (
    code instrument.synthetic_code PRIMARY KEY,
    kind text NOT NULL CHECK (kind IN ('dictionary', 'catalog', 'consent', 'instrument')),
    algorithm instrument.synthetic_code NOT NULL REFERENCES instrument.fingerprint_algorithms,
    canonical_payload bytea NOT NULL,
    fingerprint instrument.sha256_hex NOT NULL
        CHECK (fingerprint = encode(sha256(canonical_payload), 'hex')),
    dictionary_code instrument.synthetic_code REFERENCES instrument.versions,
    catalog_code instrument.synthetic_code REFERENCES instrument.versions,
    lifecycle text NOT NULL DEFAULT 'draft' CHECK (lifecycle IN ('draft', 'approved', 'retired')),
    approval_scope text NOT NULL DEFAULT 'synthetic_r0' CHECK (approval_scope = 'synthetic_r0'),
    proposed_by name NOT NULL DEFAULT session_user,
    approved_by name,
    approved_at timestamptz,
    retired_by name,
    retired_at timestamptz,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    CHECK ((kind = 'instrument' AND dictionary_code IS NOT NULL AND catalog_code IS NOT NULL)
        OR (kind <> 'instrument' AND dictionary_code IS NULL AND catalog_code IS NULL)),
    CHECK ((approved_by IS NULL) = (approved_at IS NULL)),
    CHECK (lifecycle <> 'approved' OR approved_by IS NOT NULL),
    CHECK (lifecycle <> 'draft' OR approved_by IS NULL),
    CHECK ((lifecycle = 'retired') = (retired_by IS NOT NULL AND retired_at IS NOT NULL)),
    CHECK (approved_by IS NULL OR approved_by <> proposed_by)
);

CREATE TABLE instrument.version_consents (
    version_code instrument.synthetic_code NOT NULL REFERENCES instrument.versions,
    consent_code instrument.synthetic_code NOT NULL REFERENCES instrument.versions,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (version_code, consent_code)
);

CREATE TABLE instrument.retired_codes (
    variable text NOT NULL CHECK (variable ~ '^V[0-9]{2}[A-Za-z0-9_]*$'),
    code text NOT NULL CHECK (code ~ '^[a-z][a-z0-9_]{0,63}$'),
    retired_in_version instrument.synthetic_code NOT NULL REFERENCES instrument.versions,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (variable, code)
);

CREATE TABLE ops.version_anchors (
    version_code instrument.synthetic_code PRIMARY KEY REFERENCES instrument.versions,
    algorithm instrument.synthetic_code NOT NULL REFERENCES instrument.fingerprint_algorithms,
    fingerprint instrument.sha256_hex NOT NULL,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);

CREATE FUNCTION instrument.no_mutation() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    RAISE EXCEPTION 'Operación incompatible con un registro inmutable';
END
$$;

CREATE FUNCTION instrument.guard_version() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'No se eliminan versiones';
    END IF;
    IF (to_jsonb(OLD) - ARRAY['lifecycle', 'approved_at', 'approved_by', 'retired_at', 'retired_by'])
       IS DISTINCT FROM
       (to_jsonb(NEW) - ARRAY['lifecycle', 'approved_at', 'approved_by', 'retired_at', 'retired_by'])
       OR NOT (
           (OLD.lifecycle = 'draft' AND NEW.lifecycle = 'approved'
                AND NEW.approved_by = session_user AND NEW.retired_at IS NULL
                AND NEW.retired_by IS NULL)
           OR (OLD.lifecycle IN ('draft', 'approved') AND NEW.lifecycle = 'retired'
                AND NEW.approved_at IS NOT DISTINCT FROM OLD.approved_at
                AND NEW.approved_by IS NOT DISTINCT FROM OLD.approved_by
                AND NEW.retired_by = session_user)
       ) THEN
        RAISE EXCEPTION 'Cambio de versión no permitido';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER version_guard BEFORE UPDATE OR DELETE ON instrument.versions
    FOR EACH ROW EXECUTE FUNCTION instrument.guard_version();
CREATE TRIGGER algorithms_guard BEFORE UPDATE OR DELETE ON instrument.fingerprint_algorithms
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER retired_codes_guard BEFORE UPDATE OR DELETE ON instrument.retired_codes
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER consents_guard BEFORE UPDATE OR DELETE ON instrument.version_consents
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER anchors_guard BEFORE UPDATE OR DELETE ON ops.version_anchors
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();

CREATE FUNCTION instrument.register_algorithm(
    p_code instrument.synthetic_code, p_payload bytea, p_fingerprint instrument.sha256_hex
) RETURNS void LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    INSERT INTO instrument.fingerprint_algorithms (code, canonical_payload, fingerprint)
    VALUES (p_code, p_payload, p_fingerprint);
    INSERT INTO audit.events (action, object_code, artifact_fingerprint)
    VALUES ('register_algorithm', p_code, p_fingerprint);
$$;

CREATE FUNCTION instrument.register_version(
    p_code instrument.synthetic_code, p_kind text, p_algorithm instrument.synthetic_code,
    p_payload bytea, p_fingerprint instrument.sha256_hex, p_dictionary instrument.synthetic_code,
    p_catalog instrument.synthetic_code, p_consents instrument.synthetic_code[]
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    payload jsonb;
BEGIN
    IF p_kind = 'instrument' THEN
        payload := convert_from(p_payload, 'UTF8')::jsonb;
        IF (payload->>'version') IS DISTINCT FROM p_code::text
           OR (payload->>'catalog') IS DISTINCT FROM p_catalog::text
           OR (p_algorithm = 'SYN-FP-2'
               AND (payload->>'dictionary') IS DISTINCT FROM p_dictionary::text)
           OR (p_algorithm = 'SYN-FP-1' AND payload ? 'dictionary')
           OR jsonb_typeof(payload->'items') IS DISTINCT FROM 'array'
           OR jsonb_array_length(payload->'items') = 0
           OR coalesce(cardinality(p_consents), 0) = 0 THEN
            RAISE EXCEPTION 'Metadatos incompatibles con la carga del instrumento';
        END IF;
        IF EXISTS (
            SELECT 1 FROM jsonb_array_elements(payload->'items') AS items(item)
            WHERE jsonb_typeof(item) IS DISTINCT FROM 'array'
                OR (item->>1) IS NULL OR (item->>1) !~ '^V[0-9]{2}[A-Za-z0-9_]*$'
                OR jsonb_typeof(item->2) IS DISTINCT FROM 'array'
        ) OR EXISTS (
            SELECT 1 FROM jsonb_array_elements(payload->'items') AS items(item)
            GROUP BY item->>1 HAVING count(*) > 1
        ) THEN
            RAISE EXCEPTION 'Variables de instrumento no admitidas';
        END IF;
    ELSIF coalesce(cardinality(p_consents), 0) <> 0 THEN
        RAISE EXCEPTION 'Solo el instrumento referencia consentimientos';
    END IF;
    INSERT INTO instrument.versions (
        code, kind, algorithm, canonical_payload, fingerprint, dictionary_code, catalog_code
    ) VALUES (p_code, p_kind, p_algorithm, p_payload, p_fingerprint, p_dictionary, p_catalog);
    INSERT INTO instrument.version_consents (version_code, consent_code)
    SELECT p_code, unnest(p_consents);
    INSERT INTO audit.events (action, object_code) VALUES ('register_version', p_code);
END
$$;

CREATE FUNCTION instrument.register_retired_code(
    p_variable text, p_code text, p_version instrument.synthetic_code
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    LOCK TABLE instrument.retired_codes IN SHARE ROW EXCLUSIVE MODE;
    IF NOT EXISTS (
        SELECT 1 FROM instrument.versions WHERE code = p_version AND kind = 'instrument'
    ) THEN
        RAISE EXCEPTION 'La referencia de retiro debe ser un instrumento';
    END IF;
    INSERT INTO instrument.retired_codes (variable, code, retired_in_version)
    VALUES (p_variable, p_code, p_version);
    INSERT INTO audit.events (action, object_code) VALUES ('register_retired_code', p_version);
END
$$;

CREATE FUNCTION instrument.approve_version(p_code instrument.synthetic_code) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    version instrument.versions%ROWTYPE;
    payload jsonb;
BEGIN
    LOCK TABLE instrument.retired_codes IN SHARE MODE;
    SELECT * INTO version FROM instrument.versions WHERE code = p_code FOR UPDATE;
    IF NOT FOUND OR version.lifecycle <> 'draft' OR version.proposed_by = session_user THEN
        RAISE EXCEPTION 'Aprobación de versión no permitida';
    END IF;
    IF version.kind = 'instrument' THEN
        PERFORM 1 FROM instrument.versions
        WHERE code IN (version.dictionary_code, version.catalog_code)
            OR code IN (
                SELECT consent_code FROM instrument.version_consents WHERE version_code = p_code
            )
        ORDER BY code FOR SHARE;
        IF NOT EXISTS (
            SELECT 1 FROM instrument.versions
            WHERE code = version.dictionary_code AND kind = 'dictionary' AND lifecycle = 'approved'
        ) OR NOT EXISTS (
            SELECT 1 FROM instrument.versions
            WHERE code = version.catalog_code AND kind = 'catalog' AND lifecycle = 'approved'
        ) OR EXISTS (
            SELECT 1
            FROM instrument.version_consents vc
            JOIN instrument.versions v ON v.code = vc.consent_code
            WHERE vc.version_code = p_code AND (v.kind <> 'consent' OR v.lifecycle <> 'approved')
        ) THEN
            RAISE EXCEPTION 'Referencias de instrumento no aprobadas';
        END IF;
        payload := convert_from(version.canonical_payload, 'UTF8')::jsonb;
        IF EXISTS (
            SELECT 1 FROM jsonb_array_elements(payload->'items') AS items(item)
            JOIN instrument.retired_codes r
                ON r.variable = item->>1 AND (item->2) ? r.code
        ) THEN
            RAISE EXCEPTION 'El instrumento reutiliza un código retirado';
        END IF;
    END IF;
    UPDATE instrument.versions
    SET lifecycle = 'approved', approved_at = clock_timestamp(), approved_by = session_user
    WHERE code = p_code;
    INSERT INTO ops.version_anchors (version_code, algorithm, fingerprint)
    VALUES (p_code, version.algorithm, version.fingerprint);
    INSERT INTO audit.events (action, object_code, artifact_fingerprint)
    VALUES ('approve_version', p_code, version.fingerprint);
END
$$;

CREATE FUNCTION instrument.retire_version(p_code instrument.synthetic_code) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    UPDATE instrument.versions
    SET lifecycle = 'retired', retired_at = clock_timestamp(), retired_by = session_user
    WHERE code = p_code AND lifecycle IN ('draft', 'approved');
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Retiro de versión no permitido';
    END IF;
    INSERT INTO audit.events (action, object_code) VALUES ('retire_version', p_code);
END
$$;

CREATE VIEW instrument.approved_versions AS
SELECT code, kind, algorithm, canonical_payload, fingerprint, dictionary_code, catalog_code
FROM instrument.versions WHERE lifecycle = 'approved';

GRANT USAGE ON SCHEMA instrument TO research_app, research_operator, research_approver;
GRANT SELECT ON instrument.approved_versions TO research_app;
GRANT EXECUTE ON FUNCTION instrument.register_algorithm(
    instrument.synthetic_code, bytea, instrument.sha256_hex
) TO research_operator;
GRANT EXECUTE ON FUNCTION instrument.register_version(
    instrument.synthetic_code, text, instrument.synthetic_code, bytea, instrument.sha256_hex,
    instrument.synthetic_code, instrument.synthetic_code, instrument.synthetic_code[]
) TO research_operator;
GRANT EXECUTE ON FUNCTION instrument.register_retired_code(
    text, text, instrument.synthetic_code
) TO research_approver;
GRANT EXECUTE ON FUNCTION instrument.approve_version(instrument.synthetic_code),
    instrument.retire_version(instrument.synthetic_code) TO research_approver;
