-- r0009_organisation_ref: stable internal organisation reference of channel A (029, ADR-0031,
-- Proposed). R0/S0 only: responses stay synthetic (dataset_kind = 'synthetic').
--
-- The reference is ORG-<128 bits of a keyed HMAC> that the API derives from the RUC confirmed
-- in the pinned list; the RUC itself never reaches the database. It is a column of
-- corpus.responses OUTSIDE the answers: no role holds a grant on the table (only its owner), so
-- no application or analysis role reads it; only the roles that already read the whole corpus do
-- (the bootstrap superuser, the owner's migrator member and research_backup through
-- pg_read_all_data). Snapshots copy the answers only; withdrawal or purge deletes it with the row.
-- No role, grant on the table, linkage function or publication is added. No downgrade.

-- 1. Preconditions: fail closed before any change.
DO $$
BEGIN
    IF (SELECT array_agg(version_num::text ORDER BY version_num) FROM ops.alembic_version)
        IS DISTINCT FROM ARRAY['r0008_h11_selector'] THEN
        RAISE EXCEPTION 'r0009 requiere exactamente la revisión r0008_h11_selector';
    END IF;
    IF EXISTS (
        SELECT 1 FROM information_schema.column_privileges
        WHERE table_schema = 'corpus' AND table_name = 'responses'
            AND grantee <> (SELECT tableowner FROM pg_tables
                            WHERE schemaname = 'corpus' AND tablename = 'responses')
    ) OR EXISTS (
        SELECT 1 FROM information_schema.table_privileges
        WHERE table_schema = 'corpus' AND table_name = 'responses'
            AND grantee <> (SELECT tableowner FROM pg_tables
                            WHERE schemaname = 'corpus' AND tablename = 'responses')
    ) THEN
        RAISE EXCEPTION 'corpus.responses tiene privilegios para roles distintos de su propietario';
    END IF;
END
$$;

-- 2. The column. Only with the «selected» route (P18 derived); never with any other route.
ALTER TABLE corpus.responses
    ADD COLUMN organisation_ref text
        CONSTRAINT responses_organisation_ref_shape CHECK (organisation_ref ~ '^ORG-[0-9a-f]{32}$'),
    ADD CONSTRAINT responses_organisation_ref_route
        CHECK (organisation_ref IS NULL OR answers->>'P18' = 'derived');
COMMENT ON COLUMN corpus.responses.organisation_ref IS
    'ADR-0031: keyed pseudonymous organisation reference; no login role may read it; never '
    'published, ranked or analysed by organisation without approved privacy criteria.';

-- 3. Admission with the reference (replaces r0005 §2; same precedence and counters). A
-- reference with the wrong shape, or without the «selected» route, is an invalid value.
CREATE FUNCTION admission.evaluate(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text,
    p_instrument text, p_answers jsonb, p_invalid_values boolean, p_withdrawal bytea,
    p_organisation text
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
              OR octet_length(p_withdrawal) IS DISTINCT FROM 32
              OR EXISTS (SELECT 1 FROM withdrawal.codes AS w WHERE w.code_digest = p_withdrawal)
              -- r0009 (ADR-0031): a reference only with its shape and the «selected» route.
              OR (p_organisation IS NOT NULL
                  AND (p_organisation !~ '^ORG-[0-9a-f]{32}$'
                       OR p_answers->>'P18' IS DISTINCT FROM 'derived')) THEN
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
                campaign, instrument_version, consent_text_version, answers, quality_flags,
                organisation_ref
            ) VALUES (
                p_campaign, recognized, p_consent, p_answers,
                jsonb_build_object(
                    'Q01', coalesce(p_answers->>'V05' = 'yes' AND p_answers->>'V06a' = 'no', false),
                    'Q02', NULL::boolean
                ),
                p_organisation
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

-- 4. Entry points. The seven-argument admission stays, without a reference, for every
-- existing caller; channel A uses the eight-argument one.
CREATE FUNCTION admission.admit(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text,
    p_instrument text, p_answers jsonb, p_withdrawal bytea, p_organisation text
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, p_answers, false, p_withdrawal, p_organisation);
$$;

CREATE OR REPLACE FUNCTION admission.admit(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text,
    p_instrument text, p_answers jsonb, p_withdrawal bytea
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, p_answers, false, p_withdrawal, NULL);
$$;

CREATE OR REPLACE FUNCTION admission.reject_invalid(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text, p_instrument text
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, NULL, true, NULL, NULL);
$$;

DROP FUNCTION admission.evaluate(text, bytea, boolean, text, text, jsonb, boolean, bytea);

-- 5. Privileges. Replaced functions keep their grants; the new ones are stated explicitly.
REVOKE EXECUTE ON FUNCTION
    admission.evaluate(text, bytea, boolean, text, text, jsonb, boolean, bytea, text),
    admission.admit(text, bytea, boolean, text, text, jsonb, bytea, text)
FROM PUBLIC;
GRANT EXECUTE ON FUNCTION admission.admit(text, bytea, boolean, text, text, jsonb, bytea, text)
TO research_app;
