-- r0004_withdrawal (1/2): synthetic withdrawal with a code (MNE-11).
-- ADR-0026 (Proposed), ADR-0021 §8 and RB-21. Synthetic data only, R0/S0. No downgrade.

-- 1. Preconditions: fail closed before any DDL.
DO $$
BEGIN
    IF (SELECT array_agg(version_num::text ORDER BY version_num) FROM ops.alembic_version)
        IS DISTINCT FROM ARRAY['r0003_snapshots'] THEN
        RAISE EXCEPTION 'r0004 requiere exactamente la revisión r0003_snapshots';
    END IF;
    IF (SELECT array_agg(extname::text ORDER BY extname) FROM pg_extension)
        IS DISTINCT FROM ARRAY['plpgsql'] THEN
        RAISE EXCEPTION 'Extensiones no autorizadas en el clúster científico';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_class AS c JOIN pg_namespace AS n ON n.oid = c.relnamespace
        WHERE n.nspname = 'withdrawal'
    ) OR EXISTS (
        SELECT 1 FROM pg_proc AS p JOIN pg_namespace AS n ON n.oid = p.pronamespace
        WHERE n.nspname = 'withdrawal'
    ) THEN
        RAISE EXCEPTION 'El esquema reservado de retiro no está vacío';
    END IF;
END
$$;

-- 2. Audit actions (the r0003 constraint has a fixed name) and the snapshot revision.
ALTER TABLE audit.events DROP CONSTRAINT events_action_domain;
ALTER TABLE audit.events ADD CONSTRAINT events_action_domain CHECK (action IN (
    'register_algorithm', 'register_retired_code', 'register_version',
    'approve_version', 'retire_version', 'approve_campaign', 'configure_campaign',
    'request_campaign_transition', 'transition_campaign', 'correct_campaign',
    'admit_batch', 'reject_batch_closed', 'reject_batch_capacity', 'reject_batch_invalid',
    'freeze_snapshot', 'apply_withdrawal', 'record_publication'
));

DO $$
DECLARE
    revision_check name;
BEGIN
    SELECT c.conname INTO STRICT revision_check
    FROM pg_constraint AS c
    WHERE c.conrelid = 'snapshot.snapshots'::regclass AND c.contype = 'c'
        AND (SELECT array_agg(a.attname::text)
             FROM pg_attribute AS a
             WHERE a.attrelid = c.conrelid AND a.attnum = ANY (c.conkey)) = ARRAY['schema_revision'];
    EXECUTE format('ALTER TABLE snapshot.snapshots DROP CONSTRAINT %I', revision_check);
END
$$;
ALTER TABLE snapshot.snapshots ADD CONSTRAINT snapshots_schema_revision_domain
    CHECK (schema_revision IN ('r0003_snapshots', 'r0004_withdrawal'));

-- 3. Withdrawal tables (ADR-0021 §8.1). The digest of the code is the only pseudonymous link
-- to a response (ERS §1); it disappears with the response. No K01 leaves this schema.
CREATE TABLE withdrawal.codes (
    code_digest bytea PRIMARY KEY CHECK (octet_length(code_digest) = 32),
    response_id instrument.synthetic_code NOT NULL UNIQUE
        REFERENCES corpus.responses ON DELETE CASCADE,
    requested boolean NOT NULL DEFAULT false,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);

-- Journal sequences already applied in this database (no K01, no response digest).
CREATE TABLE withdrawal.applied_entries (
    sequence integer PRIMARY KEY CHECK (sequence > 0),
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);
CREATE TRIGGER applied_entries_immutable BEFORE UPDATE OR DELETE ON withdrawal.applied_entries
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();

-- Global count of failed requests per hour (OV-07-12): no IP, device, code or participant.
CREATE TABLE withdrawal.failed_attempts (
    window_start timestamptz PRIMARY KEY,
    failures integer NOT NULL CHECK (failures > 0),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);

-- 4. Admission with a withdrawal code. The code is generated in Python and only its digest
-- crosses the boundary (ADR-0021 §8.1, O-12); a response is stored together with it or not at
-- all. Precedence and counters are those of r0001 (ADR-0022) with one more invalid cause.
DROP FUNCTION admission.admit(text, bytea, boolean, text, text, jsonb);
DROP FUNCTION admission.evaluate(text, bytea, boolean, text, text, jsonb, boolean);

CREATE FUNCTION admission.evaluate(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text,
    p_instrument text, p_answers jsonb, p_invalid_values boolean, p_withdrawal bytea
) RETURNS text LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
    evaluated_at timestamptz;
    recognized text;
    version_payload bytea;
    version_eligible boolean;
    saved bigint;
    result text;
    counter text;
    stored_id text;
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'La admisión científica requiere READ COMMITTED';
    END IF;
    SELECT * INTO campaign FROM admission.campaigns AS c WHERE c.code = p_campaign FOR UPDATE;
    IF NOT FOUND THEN
        RETURN 'not_open';
    END IF;
    evaluated_at := clock_timestamp();
    SELECT cv.instrument_version, v.canonical_payload, cv.eligible AND v.lifecycle = 'approved'
    INTO recognized, version_payload, version_eligible
    FROM admission.campaign_versions AS cv
    JOIN instrument.versions AS v ON v.code = cv.instrument_version
    WHERE cv.campaign = p_campaign AND cv.instrument_version = p_instrument
    FOR SHARE OF v;

    IF campaign.status = 'closed' THEN
        CASE campaign.close_reason
            WHEN 'limit' THEN result := 'closed_limit'; counter := 'CNT-11';
            WHEN 'deadline' THEN result := 'closed_deadline'; counter := 'CNT-12';
            WHEN 'early_termination' THEN result := 'closed_early'; counter := 'CNT-17';
        END CASE;
    ELSIF campaign.status IN ('open', 'paused') AND evaluated_at > campaign.deadline THEN
        PERFORM admission.transition(p_campaign, campaign.status, 'closed', 'deadline');
        result := 'deadline'; counter := 'CNT-12';
    ELSIF campaign.status = 'draft' OR evaluated_at < campaign.opens_at THEN
        RETURN 'not_open';
    ELSIF campaign.status = 'paused' THEN
        RETURN 'paused';
    ELSE
        SELECT coalesce(sum(c.value), 0)::bigint INTO saved FROM admission.counters AS c
        WHERE c.campaign = p_campaign AND c.code = 'CNT-06';
        IF saved >= 500 THEN
            PERFORM admission.transition(p_campaign, 'open', 'closed', 'limit');
            result := 'limit'; counter := 'CNT-11';
        ELSIF EXISTS (
            SELECT 1 FROM admission.submission_keys AS k
            WHERE k.campaign = p_campaign AND k.digest = p_digest
        ) THEN
            result := 'duplicate'; counter := 'CNT-07';
        ELSIF p_affirmed IS NOT TRUE OR NOT EXISTS (
            SELECT 1 FROM instrument.versions AS c
            WHERE c.code = p_consent AND c.kind = 'consent' AND c.lifecycle = 'approved'
              AND EXISTS (
                  SELECT 1 FROM admission.campaign_versions AS cv
                  JOIN instrument.version_consents AS vc ON vc.version_code = cv.instrument_version
                  JOIN instrument.versions AS v ON v.code = cv.instrument_version
                  WHERE cv.campaign = p_campaign AND vc.consent_code = c.code
                      AND cv.eligible AND v.lifecycle = 'approved'
                      AND (version_eligible IS NOT TRUE OR cv.instrument_version = recognized)
              )
            FOR SHARE OF c
        ) THEN
            result := 'consent_missing'; counter := 'CNT-16';
        ELSIF version_eligible IS NOT TRUE OR p_invalid_values
              OR octet_length(p_digest) IS DISTINCT FROM 32
              OR jsonb_typeof(p_answers) IS DISTINCT FROM 'object'
              -- MNE-11: no response without its withdrawal code (D-19).
              OR octet_length(p_withdrawal) IS DISTINCT FROM 32
              OR EXISTS (SELECT 1 FROM withdrawal.codes AS w WHERE w.code_digest = p_withdrawal) THEN
            result := 'invalid'; counter := 'CNT-09';
        ELSIF EXISTS (
            SELECT 1 FROM jsonb_object_keys(p_answers) AS supplied(variable)
            WHERE NOT EXISTS (
                SELECT 1
                FROM jsonb_array_elements(convert_from(version_payload, 'UTF8')::jsonb->'items')
                     AS items(item)
                WHERE items.item->>1 = supplied.variable
            )
        ) THEN
            result := 'invalid'; counter := 'CNT-09';
        ELSE
            INSERT INTO corpus.responses (
                campaign, instrument_version, consent_text_version, answers, quality_flags
            ) VALUES (
                p_campaign, recognized, p_consent, p_answers,
                jsonb_build_object(
                    'Q01', coalesce(p_answers->>'V05' = 'yes' AND p_answers->>'V06a' = 'no', false),
                    'Q02', NULL::boolean
                )
            ) RETURNING response_id INTO stored_id;
            INSERT INTO withdrawal.codes (code_digest, response_id) VALUES (p_withdrawal, stored_id);
            INSERT INTO admission.submission_keys (campaign, digest) VALUES (p_campaign, p_digest);
            IF saved = 499 THEN
                PERFORM admission.transition(p_campaign, 'open', 'closed', 'limit');
            END IF;
            result := 'admitted'; counter := 'CNT-06';
        END IF;
    END IF;
    PERFORM admission.increment(p_campaign, recognized, counter);
    RETURN result;
END
$$;

CREATE FUNCTION admission.admit(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text,
    p_instrument text, p_answers jsonb, p_withdrawal bytea
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, p_answers, false, p_withdrawal);
$$;

CREATE OR REPLACE FUNCTION admission.reject_invalid(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text, p_instrument text
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, NULL, true, NULL);
$$;

-- 5. Batch intake with a withdrawal code per unique row (channel C). As r0002 (ADR-0023 §5),
-- plus: every row carries the digest of its code, the same for every copy of one K02 and
-- different between K02; a digest already registered is a content rejection. The digests of
-- the codes registered for fresh rows are returned so that only those codes are delivered.
CREATE OR REPLACE FUNCTION admission.admit_batch(
    p_campaign text, p_batch_code text, p_file_digest bytea, p_instrument text,
    p_declared_rows integer, p_rows jsonb, p_structure_ok boolean, p_content_ok boolean
) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    pre record;
    digests bytea[];
    admitted integer;
    coded text[];
BEGIN
    -- One decision per transaction (ADR-0023 §5.4): a second call aborts the transaction.
    IF to_regclass('pg_temp.themis_batch_decision') IS NOT NULL THEN
        RAISE EXCEPTION 'Solo se admite una decisión de lote por transacción';
    END IF;
    CREATE TEMPORARY TABLE themis_batch_decision () ON COMMIT DROP;

    SELECT * INTO pre
    FROM admission.batch_precheck(p_campaign, p_file_digest, p_batch_code, p_instrument);
    IF pre.result = 'already_admitted' OR pre.result IN ('not_open', 'paused') THEN
        RETURN jsonb_build_object('result', pre.result);
    ELSIF pre.result IN ('closed_limit', 'closed_deadline', 'closed_early') THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-19', 'reject_batch_closed', pre.result
        );
    ELSIF pre.result = 'deadline' THEN
        PERFORM admission.transition(p_campaign, pre.status, 'closed', 'deadline');
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-19', 'reject_batch_closed', 'deadline'
        );
    ELSIF pre.result = 'limit' THEN
        PERFORM admission.transition(p_campaign, 'open', 'closed', 'limit');
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-19', 'reject_batch_closed', 'limit'
        );
    ELSIF pre.result = 'invalid' THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;

    -- L7: structure. Without a verdict the state no longer explains the call (NC-09).
    IF p_structure_ok IS NULL THEN
        RETURN jsonb_build_object('result', 'retry_required');
    END IF;
    IF NOT p_structure_ok OR p_declared_rows IS NULL OR p_declared_rows NOT BETWEEN 1 AND 1000
        OR jsonb_typeof(p_rows) IS DISTINCT FROM 'array' THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;
    -- Separate statement: jsonb_array_length needs an array and OR has no evaluation order.
    IF jsonb_array_length(p_rows) <> p_declared_rows OR EXISTS (
        SELECT 1 FROM jsonb_array_elements(p_rows) AS r(item)
        WHERE jsonb_typeof(r.item) IS DISTINCT FROM 'object'
    ) THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;
    IF EXISTS (
        SELECT 1 FROM jsonb_array_elements(p_rows) AS r(item)
        WHERE jsonb_typeof(r.item->'k02_digest') IS DISTINCT FROM 'string'
            OR (r.item->>'k02_digest') !~ '^[0-9a-f]{64}$'
    ) THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;

    -- L8: capacity over unique rows (PA′-5), K02 only.
    SELECT array_agg(decode(r.item->>'k02_digest', 'hex') ORDER BY r.position)
    INTO digests
    FROM jsonb_array_elements(p_rows) WITH ORDINALITY AS r(item, position);
    IF admission.batch_unique_rows(p_campaign, digests) > 500 - pre.saved THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-13', 'reject_batch_capacity', 'capacity'
        );
    END IF;

    -- L9: content. The verdict on values comes from intake; the database re-checks what it
    -- can (ADR-0023 §10): row envelope, version, explicit consent, answer keys, conflicts and,
    -- since r0004, the withdrawal code digest of every row.
    IF p_content_ok IS NULL THEN
        RETURN jsonb_build_object('result', 'retry_required');
    END IF;
    IF NOT p_content_ok THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;
    IF EXISTS (
        SELECT 1 FROM jsonb_array_elements(p_rows) AS r(item)
        WHERE (SELECT array_agg(k.key ORDER BY k.key COLLATE "C")
               FROM jsonb_object_keys(r.item) AS k(key))
                IS DISTINCT FROM ARRAY['answers', 'consent_affirmed', 'consent_version',
                                       'instrument_version', 'k02_digest', 'withdrawal_digest']
            OR (r.item->>'instrument_version') IS DISTINCT FROM pre.recognized
            OR (r.item->'consent_affirmed') IS DISTINCT FROM 'true'::jsonb
            OR jsonb_typeof(r.item->'consent_version') IS DISTINCT FROM 'string'
            OR jsonb_typeof(r.item->'answers') IS DISTINCT FROM 'object'
            OR jsonb_typeof(r.item->'withdrawal_digest') IS DISTINCT FROM 'string'
            OR (r.item->>'withdrawal_digest') !~ '^[0-9a-f]{64}$'
    ) THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;
    IF EXISTS (
        SELECT 1 FROM jsonb_array_elements(p_rows) AS r(item)
        WHERE NOT EXISTS (
                SELECT 1 FROM instrument.version_consents AS vc
                JOIN instrument.versions AS c ON c.code = vc.consent_code
                WHERE vc.version_code = pre.recognized
                    AND vc.consent_code = (r.item->>'consent_version')
                    AND c.kind = 'consent' AND c.lifecycle = 'approved'
            )
            OR (SELECT array_agg(k.key ORDER BY k.key COLLATE "C")
                FROM jsonb_object_keys(r.item->'answers') AS k(key))
                IS DISTINCT FROM (
                    SELECT array_agg(i.item->>1 ORDER BY (i.item->>1) COLLATE "C")
                    FROM instrument.versions AS v,
                         jsonb_array_elements(
                             convert_from(v.canonical_payload, 'UTF8')::jsonb->'items'
                         ) AS i(item)
                    WHERE v.code = pre.recognized
                )
            OR EXISTS (
                SELECT 1 FROM withdrawal.codes AS w
                WHERE w.code_digest = decode(r.item->>'withdrawal_digest', 'hex')
            )
    ) OR EXISTS (
        SELECT 1 FROM jsonb_array_elements(p_rows) AS r(item)
        GROUP BY r.item->>'k02_digest'
        HAVING count(DISTINCT r.item) > 1
    ) OR EXISTS (
        SELECT 1 FROM jsonb_array_elements(p_rows) AS r(item)
        GROUP BY r.item->>'withdrawal_digest'
        HAVING count(DISTINCT r.item->>'k02_digest') > 1
    ) THEN
        RETURN admission.batch_reject(
            p_campaign, pre.recognized, 'CNT-20', 'reject_batch_invalid', 'invalid'
        );
    END IF;

    -- L10: admit the first copy of each unique row, in file order, with its K02 digest and
    -- its withdrawal code (MNE-11).
    CREATE TEMPORARY TABLE themis_batch_fresh ON COMMIT DROP AS
    WITH numbered AS (
        SELECT r.item, r.position, decode(r.item->>'k02_digest', 'hex') AS digest
        FROM jsonb_array_elements(p_rows) WITH ORDINALITY AS r(item, position)
    ), firsts AS (
        SELECT DISTINCT ON (n.digest) n.item, n.position, n.digest
        FROM numbered AS n ORDER BY n.digest, n.position
    )
    SELECT f.item, f.position, f.digest, ('SYN-' || gen_random_uuid()::text) AS response_id
    FROM firsts AS f
    WHERE NOT EXISTS (
        SELECT 1 FROM admission.submission_keys AS k
        WHERE k.campaign = p_campaign AND k.digest = f.digest
    );
    INSERT INTO corpus.responses (
        response_id, campaign, instrument_version, consent_text_version, answers, quality_flags
    )
    SELECT fresh.response_id, p_campaign, pre.recognized, fresh.item->>'consent_version',
           fresh.item->'answers',
           jsonb_build_object(
               'Q01', coalesce(
                   (fresh.item->'answers')->>'V05' = 'yes'
                       AND (fresh.item->'answers')->>'V06a' = 'no',
                   false
               ),
               'Q02', NULL::boolean
           )
    FROM pg_temp.themis_batch_fresh AS fresh ORDER BY fresh.position;
    GET DIAGNOSTICS admitted = ROW_COUNT;
    INSERT INTO withdrawal.codes (code_digest, response_id)
    SELECT decode(fresh.item->>'withdrawal_digest', 'hex'), fresh.response_id
    FROM pg_temp.themis_batch_fresh AS fresh ORDER BY fresh.digest;
    INSERT INTO admission.submission_keys (campaign, digest)
    SELECT p_campaign, fresh.digest FROM pg_temp.themis_batch_fresh AS fresh;
    SELECT coalesce(array_agg(fresh.item->>'withdrawal_digest'
                              ORDER BY fresh.item->>'withdrawal_digest'), '{}')
    INTO coded FROM pg_temp.themis_batch_fresh AS fresh;
    DROP TABLE pg_temp.themis_batch_fresh;

    PERFORM admission.increment_by(p_campaign, pre.recognized, 'CNT-06', admitted);
    PERFORM admission.increment_by(p_campaign, pre.recognized, 'CNT-07', p_declared_rows - admitted);
    INSERT INTO admission.batches (
        campaign, batch_code, file_digest, instrument_version,
        declared_rows, admitted_rows, duplicate_rows
    ) VALUES (
        p_campaign, p_batch_code, p_file_digest, pre.recognized,
        p_declared_rows, admitted, p_declared_rows - admitted
    );
    INSERT INTO audit.events (action, object_code) VALUES ('admit_batch', p_batch_code);
    IF pre.saved + admitted >= 500 THEN
        PERFORM admission.transition(p_campaign, 'open', 'closed', 'limit');
    END IF;
    RETURN jsonb_build_object(
        'result', 'admitted',
        'admitted_rows', admitted,
        'duplicate_rows', p_declared_rows - admitted,
        'coded_digests', to_jsonb(coded)
    );
END
$$;

-- 6. Withdrawal request (channel A, research_app). One answer for an existing, an unknown, an
-- already requested or an already applied code: the endpoint is not an oracle. Requests are
-- idempotent. A global limit of failed requests per hour stops enumeration before any lookup.
CREATE FUNCTION withdrawal.request(p_code_digest bytea) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    bucket timestamptz := date_trunc('hour', clock_timestamp());
    failed integer;
    target text;
BEGIN
    IF octet_length(p_code_digest) IS DISTINCT FROM 32 THEN
        RETURN 'invalid';
    END IF;
    SELECT a.failures INTO failed FROM withdrawal.failed_attempts AS a WHERE a.window_start = bucket;
    IF coalesce(failed, 0) >= 100 THEN
        RETURN 'throttled';
    END IF;
    SELECT r.campaign INTO target
    FROM withdrawal.codes AS w JOIN corpus.responses AS r ON r.response_id = w.response_id
    WHERE w.code_digest = p_code_digest;
    IF FOUND THEN
        -- Same lock as admission, intake and freeze: a request never races a freeze.
        PERFORM 1 FROM admission.campaigns AS c WHERE c.code = target FOR UPDATE;
        UPDATE withdrawal.codes SET requested = true
        WHERE code_digest = p_code_digest AND NOT requested;
    ELSE
        DELETE FROM withdrawal.failed_attempts WHERE window_start < bucket - interval '1 day';
        INSERT INTO withdrawal.failed_attempts AS a (window_start, failures) VALUES (bucket, 1)
        ON CONFLICT (window_start) DO UPDATE SET failures = a.failures + 1;
    END IF;
    RETURN 'received';
END
$$;

-- 7. Operator side (local command with the journal, ADR-0021 §8.3). ``pending`` lists the
-- digests sha256(K01) of requested withdrawals, never K01. ``apply`` deletes one response and
-- its code in one transaction, counts CNT-10 (C_g unchanged) and records the journal
-- sequence; it is idempotent for an already applied sequence.
CREATE FUNCTION withdrawal.pending() RETURNS TABLE (response_digest text)
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT encode(sha256(convert_to(w.response_id, 'UTF8')), 'hex')
    FROM withdrawal.codes AS w WHERE w.requested ORDER BY 1;
$$;

CREATE FUNCTION withdrawal.apply(p_response_digest text, p_sequence integer) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    target record;
BEGIN
    IF p_response_digest IS NULL OR p_response_digest !~ '^[0-9a-f]{64}$'
        OR p_sequence IS NULL OR p_sequence < 1 THEN
        RAISE EXCEPTION 'Retiro no válido';
    END IF;
    SELECT r.response_id, r.campaign, r.instrument_version, w.requested INTO target
    FROM corpus.responses AS r LEFT JOIN withdrawal.codes AS w ON w.response_id = r.response_id
    WHERE encode(sha256(convert_to(r.response_id, 'UTF8')), 'hex') = p_response_digest;
    IF EXISTS (SELECT 1 FROM withdrawal.applied_entries AS a WHERE a.sequence = p_sequence) THEN
        IF target.response_id IS NOT NULL THEN
            RAISE EXCEPTION 'Secuencia de retiro ya usada por otra respuesta';
        END IF;
        RETURN 'already_applied';
    END IF;
    IF target.response_id IS NULL THEN
        -- Nothing to delete (e.g. replayed after a restore that predates the response).
        RETURN 'absent';
    END IF;
    IF target.requested IS NOT TRUE THEN
        RAISE EXCEPTION 'La respuesta no tiene un retiro solicitado';
    END IF;
    PERFORM 1 FROM admission.campaigns AS c WHERE c.code = target.campaign FOR UPDATE;
    DELETE FROM corpus.responses WHERE response_id = target.response_id;
    PERFORM admission.increment(target.campaign, target.instrument_version, 'CNT-10');
    INSERT INTO withdrawal.applied_entries (sequence, campaign) VALUES (p_sequence, target.campaign);
    INSERT INTO audit.events (action, object_code) VALUES ('apply_withdrawal', target.campaign);
    RETURN 'applied';
END
$$;

-- 8. Freeze (replaces r0003): a campaign with a requested withdrawal not yet applied is not
-- frozen, so every snapshot excludes every withdrawn response and keeps CNT-06 = rows +
-- CNT-10. Frozen snapshots, their salts and their rows are never changed by a withdrawal (D-19
-- as accepted in 024-E.8: only future snapshots exclude it; RB-21).
CREATE OR REPLACE FUNCTION snapshot.freeze(p_campaign text, p_code text) RETURNS integer
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
    salt bytea;
    frozen integer;
BEGIN
    IF p_code IS NULL OR p_code !~ '^SYN-SNAP-[A-Za-z0-9._-]{1,64}$' THEN
        RAISE EXCEPTION 'Código de instantánea no válido';
    END IF;
    -- Same lock as admission, batch intake and withdrawal requests.
    SELECT * INTO campaign FROM admission.campaigns AS c WHERE c.code = p_campaign FOR UPDATE;
    IF NOT FOUND OR campaign.status NOT IN ('paused', 'closed') THEN
        RAISE EXCEPTION 'Solo se congela una campaña existente en pausa o cerrada';
    END IF;
    IF EXISTS (SELECT 1 FROM snapshot.snapshots AS s WHERE s.code = p_code) THEN
        RAISE EXCEPTION 'La instantánea ya existe';
    END IF;
    IF EXISTS (
        SELECT 1 FROM withdrawal.codes AS w JOIN corpus.responses AS r
            ON r.response_id = w.response_id
        WHERE w.requested AND r.campaign = p_campaign
    ) THEN
        RAISE EXCEPTION 'Hay retiros solicitados sin aplicar: se aplican antes de congelar';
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
        frozen, 'r0004_withdrawal'
    );
    INSERT INTO snapshot.salts (snapshot, salt) VALUES (p_code, salt);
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
    -- Written in salted-key order (024-E.4 DB-1).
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

-- 9. Privileges. Default privileges already withhold EXECUTE from PUBLIC; stated again.
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA withdrawal, admission FROM PUBLIC;
GRANT USAGE ON SCHEMA withdrawal TO research_app, research_operator;
GRANT EXECUTE ON FUNCTION
    admission.admit(text, bytea, boolean, text, text, jsonb, bytea),
    withdrawal.request(bytea)
TO research_app;
GRANT EXECUTE ON FUNCTION withdrawal.pending(), withdrawal.apply(text, integer)
TO research_operator;
