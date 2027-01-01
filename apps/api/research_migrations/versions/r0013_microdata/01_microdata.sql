-- r0013_microdata (057, ADR-0036 Proposed): the responsable's view of each response, and its
-- encrypted export, through research_microdata. Compatible with consent P-v1.0: «Solo el
-- investigador responsable (...) puede ver las respuestas individuales» and «ninguna cuenta de
-- análisis puede leer» the organisation reference. So research_microdata has no table privilege
-- and only executes these functions, which:
-- - return the answers of a response with a pseudonym (a keyed digest of the response key that the
--   withdrawal journal cannot produce), its instrument and consent versions, and nothing else: no
--   response key, submission key, organisation reference, campaign, time or arrival order (rows
--   come ordered by pseudonym);
-- - serve only responses whose consent is known to allow this access (P-v1.0 and its check twin;
--   any synthetic consent in a synthetic cluster): a later consent stays out until a migration adds
--   it after reviewing its text;
-- - record every read in microdata.access_log (append-only), with the withdrawal watermark: an
--   export is obsolete as soon as a later withdrawal is applied, and must then be destroyed.
-- No change to existing tables.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname = 'research_microdata' AND NOT rolinherit
            AND NOT rolsuper AND NOT rolcreaterole AND NOT rolcreatedb
            AND NOT rolreplication AND NOT rolbypassrls
    ) OR EXISTS (
        SELECT 1 FROM pg_auth_members AS m JOIN pg_roles AS r ON r.oid = m.member
        WHERE r.rolname = 'research_microdata'
    ) OR EXISTS (
        SELECT 1 FROM pg_auth_members AS m JOIN pg_roles AS r ON r.oid = m.roleid
        WHERE r.rolname = 'research_microdata'
    ) THEN
        RAISE EXCEPTION 'Falta el rol de microdatos con los atributos exigidos';
    END IF;
END
$$;

CREATE SCHEMA microdata AUTHORIZATION research_owner;
REVOKE ALL ON SCHEMA microdata FROM PUBLIC;

CREATE TABLE microdata.access_log (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    actor name NOT NULL DEFAULT session_user,
    account text NOT NULL CHECK (account ~ '^(research_admin-[0-9]{3}|operator)$'),
    purpose text NOT NULL CHECK (purpose IN ('list', 'view', 'export', 'seal')),
    pseudonym text CHECK (pseudonym ~ '^[0-9a-f]{16}$'),
    rows integer NOT NULL CHECK (rows >= 0),
    watermark integer NOT NULL CHECK (watermark >= 0),
    export_id bigint REFERENCES microdata.access_log,
    digest text CHECK (digest ~ '^[0-9a-f]{64}$'),
    CHECK ((purpose = 'view') = (pseudonym IS NOT NULL)),
    CHECK ((purpose = 'seal') = (export_id IS NOT NULL AND digest IS NOT NULL))
);
REVOKE ALL ON microdata.access_log FROM PUBLIC;
CREATE UNIQUE INDEX access_log_one_seal ON microdata.access_log (export_id) WHERE purpose = 'seal';
CREATE TRIGGER access_log_immutable BEFORE UPDATE OR DELETE ON microdata.access_log
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER no_truncate BEFORE TRUNCATE ON microdata.access_log
    FOR EACH STATEMENT EXECUTE FUNCTION instrument.no_mutation();

-- Highest applied withdrawal entry: an export made before a later one holds withdrawn data.
CREATE FUNCTION microdata.watermark() RETURNS integer
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT coalesce(max(sequence), 0) FROM withdrawal.applied_entries
$$;

-- Internal, granted to nobody: the rows the functions below may serve.
CREATE FUNCTION microdata.rows()
RETURNS TABLE (pseudonym text, instrument text, consent text, answers jsonb)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT left(encode(sha256(convert_to('THEMIS-MICRO-v1:' || r.response_id, 'UTF8')), 'hex'), 16),
           r.instrument_version::text, r.consent_text_version::text,
           r.answers - ARRAY['K01', 'K02', 'M02', 'organisation_ref']
      FROM corpus.responses AS r
     WHERE (SELECT kind FROM ops.dataset_profile) = 'synthetic'
        OR r.consent_text_version IN ('THM-CONSENT-S1-v1.0', 'THM-CHECK-CONSENT-S1-v1.0')
$$;

-- Every response, for the list of the panel or for an export. One access_log row per call; for
-- an export, its id is kept for microdata.seal in the same transaction.
CREATE FUNCTION microdata.responses(p_account text, p_purpose text)
RETURNS TABLE (pseudonym text, instrument text, consent text, answers jsonb)
LANGUAGE plpgsql VOLATILE SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    logged bigint;
BEGIN
    IF p_purpose IS NULL OR p_purpose NOT IN ('list', 'export') THEN
        RAISE EXCEPTION 'Finalidad de lectura no admitida' USING ERRCODE = '22023';
    END IF;
    INSERT INTO microdata.access_log (account, purpose, rows, watermark)
    VALUES (p_account, p_purpose, (SELECT count(*) FROM microdata.rows()), microdata.watermark())
    RETURNING id INTO logged;
    IF p_purpose = 'export' THEN
        PERFORM set_config('themis.microdata_export', logged::text, true);
    END IF;
    RETURN QUERY SELECT * FROM microdata.rows() AS m ORDER BY m.pseudonym;
END
$$;

-- One response by its pseudonym (zero or one row), recorded with the pseudonym.
CREATE FUNCTION microdata.response(p_account text, p_pseudonym text)
RETURNS TABLE (pseudonym text, instrument text, consent text, answers jsonb)
LANGUAGE plpgsql VOLATILE SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF p_pseudonym IS NULL OR p_pseudonym !~ '^[0-9a-f]{16}$' THEN
        RAISE EXCEPTION 'Seudónimo no válido' USING ERRCODE = '22023';
    END IF;
    INSERT INTO microdata.access_log (account, purpose, pseudonym, rows, watermark)
    VALUES (p_account, 'view', p_pseudonym,
            (SELECT count(*) FROM microdata.rows() AS m WHERE m.pseudonym = p_pseudonym),
            microdata.watermark());
    RETURN QUERY SELECT * FROM microdata.rows() AS m WHERE m.pseudonym = p_pseudonym;
END
$$;

-- SHA-256 of the plain CSV of the export read in this same transaction.
CREATE FUNCTION microdata.seal(p_account text, p_digest text) RETURNS bigint
LANGUAGE plpgsql VOLATILE SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    export bigint := nullif(current_setting('themis.microdata_export', true), '')::bigint;
    source microdata.access_log%ROWTYPE;
    sealed bigint;
BEGIN
    SELECT * INTO source FROM microdata.access_log
     WHERE id = export AND purpose = 'export' AND actor = session_user AND account = p_account;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No hay una exportación leída en esta transacción' USING ERRCODE = '22023';
    END IF;
    INSERT INTO microdata.access_log (account, purpose, rows, watermark, export_id, digest)
    VALUES (p_account, 'seal', source.rows, source.watermark, export, p_digest)
    RETURNING id INTO sealed;
    RETURN sealed;
END
$$;

-- Sealed exports, newest first, and whether a withdrawal applied since makes them obsolete.
CREATE FUNCTION microdata.exports()
RETURNS TABLE (id bigint, occurred_at timestamptz, account text, rows integer,
               watermark integer, digest text, obsolete boolean)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT s.export_id, e.occurred_at, s.account, s.rows, s.watermark, s.digest,
           s.watermark < microdata.watermark()
      FROM microdata.access_log AS s
      JOIN microdata.access_log AS e ON e.id = s.export_id
     WHERE s.purpose = 'seal'
     ORDER BY s.export_id DESC
$$;

REVOKE EXECUTE ON FUNCTION microdata.watermark(), microdata.rows(),
    microdata.responses(text, text), microdata.response(text, text),
    microdata.seal(text, text), microdata.exports() FROM PUBLIC;
GRANT USAGE ON SCHEMA microdata, instrument TO research_microdata;
GRANT EXECUTE ON FUNCTION microdata.responses(text, text), microdata.response(text, text),
    microdata.seal(text, text), microdata.exports() TO research_microdata;
GRANT EXECUTE ON FUNCTION instrument.dataset_profile() TO research_microdata;
