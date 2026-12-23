-- r0005_robust_submission (1/2): robust submission and withdrawal (ADR-0027, Proposed).
-- 024-F.1 E2, R0/S0 and synthetic data only. Replaces three functions of r0004 without editing
-- it and adds two. No table, column or counter changes; no K02 in clear and no link between a
-- K02 and a response. No downgrade.

-- 1. Preconditions: fail closed before any change.
DO $$
BEGIN
    IF (SELECT array_agg(version_num::text ORDER BY version_num) FROM ops.alembic_version)
        IS DISTINCT FROM ARRAY['r0004_withdrawal'] THEN
        RAISE EXCEPTION 'r0005 requiere exactamente la revisión r0004_withdrawal';
    END IF;
    IF (SELECT array_agg(extname::text ORDER BY extname) FROM pg_extension)
        IS DISTINCT FROM ARRAY['plpgsql'] THEN
        RAISE EXCEPTION 'Extensiones no autorizadas en el clúster científico';
    END IF;
    IF to_regprocedure('admission.submission_status(text, bytea, bytea)') IS NOT NULL
        OR to_regprocedure('withdrawal.failure_windows()') IS NOT NULL THEN
        RAISE EXCEPTION 'Las funciones de r0005 ya existen';
    END IF;
END
$$;

-- 2. Admission (replaces r0004 §4). Identical precedence and counters, except that a duplicate
-- K02 says whether the digest of the code sent with this attempt is still registered. The API
-- derives that code from the K02 (ADR-0027 D27-03), so a retry after a lost confirmation gets
-- the same code back; once the response is withdrawn and applied the digest is gone and the
-- duplicate carries no code. The check is by the code digest only: no K02-response link.
CREATE OR REPLACE FUNCTION admission.evaluate(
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
            counter := 'CNT-07';
            -- ADR-0027 D27-03 (r0005): the same code again, only while it is registered.
            IF octet_length(p_withdrawal) = 32 AND EXISTS (
                SELECT 1 FROM withdrawal.codes AS w WHERE w.code_digest = p_withdrawal
            ) THEN
                result := 'duplicate_coded';
            ELSE
                result := 'duplicate';
            END IF;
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

-- 3. Status of an earlier submission (channel A, research_app; ADR-0027 D27-04). Answers only
-- whether a K02 digest was admitted in the campaign and, if so, whether the digest of the code
-- derived from it is still registered. Counts nothing, writes nothing and never links the K02
-- to a response. FOR SHARE waits for an admission of the campaign in flight (it holds the row
-- FOR UPDATE), so a check right after a lost confirmation sees its outcome.
CREATE FUNCTION admission.submission_status(
    p_campaign text, p_digest bytea, p_withdrawal bytea
) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF octet_length(p_digest) IS DISTINCT FROM 32
        OR octet_length(p_withdrawal) IS DISTINCT FROM 32 THEN
        RETURN 'invalid';
    END IF;
    PERFORM 1 FROM admission.campaigns AS c WHERE c.code = p_campaign FOR SHARE;
    IF NOT EXISTS (
        SELECT 1 FROM admission.submission_keys AS k
        WHERE k.campaign = p_campaign AND k.digest = p_digest
    ) THEN
        RETURN 'not_stored';
    END IF;
    IF EXISTS (SELECT 1 FROM withdrawal.codes AS w WHERE w.code_digest = p_withdrawal) THEN
        RETURN 'stored_coded';
    END IF;
    RETURN 'stored';
END
$$;

-- 4. Withdrawal request (replaces r0004 §6; ADR-0027 D27-02). The same answer for an existing,
-- an unknown, an already requested or an already applied code, and no global lockout: the
-- hourly count of unknown codes stays as an aggregate signal for review (PP-10, U2) and never
-- stops a request. Capacity is bounded before the database by the API limiter (429).
CREATE OR REPLACE FUNCTION withdrawal.request(p_code_digest bytea) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    bucket timestamptz := date_trunc('hour', clock_timestamp());
    target text;
BEGIN
    IF octet_length(p_code_digest) IS DISTINCT FROM 32 THEN
        RETURN 'invalid';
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

-- 5. Review signal for the operator (PP-10, U2): the retained hourly counts of unknown codes.
-- No IP, device, code or participant; at most the current hour and the previous day.
CREATE FUNCTION withdrawal.failure_windows()
RETURNS TABLE (window_start timestamptz, failures integer)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT a.window_start, a.failures FROM withdrawal.failed_attempts AS a ORDER BY 1;
$$;

-- 6. Privileges. Replaced functions keep their grants; the new ones are stated explicitly.
REVOKE EXECUTE ON FUNCTION
    admission.submission_status(text, bytea, bytea),
    withdrawal.failure_windows()
FROM PUBLIC;
GRANT EXECUTE ON FUNCTION admission.submission_status(text, bytea, bytea) TO research_app;
GRANT EXECUTE ON FUNCTION withdrawal.failure_windows() TO research_operator;
