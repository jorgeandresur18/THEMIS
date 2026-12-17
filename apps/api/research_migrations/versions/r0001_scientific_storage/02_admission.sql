CREATE TABLE admission.campaigns (
    code instrument.synthetic_code PRIMARY KEY,
    opens_at timestamptz NOT NULL,
    deadline timestamptz NOT NULL CHECK (deadline > opens_at),
    status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'open', 'paused', 'closed')),
    pause_reason text CHECK (pause_reason IN ('pause', 'immediate_stop')),
    close_reason text CHECK (close_reason IN ('limit', 'deadline', 'early_termination')),
    -- If paused for immediate stop, resumption needs a correction recorded by the approver.
    correction_recorded boolean NOT NULL DEFAULT false,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    CHECK ((status = 'paused') = (pause_reason IS NOT NULL)),
    CHECK ((status = 'closed') = (close_reason IS NOT NULL)),
    CHECK (NOT correction_recorded OR (status = 'paused' AND pause_reason = 'immediate_stop'))
);

CREATE TABLE admission.campaign_versions (
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    instrument_version instrument.synthetic_code NOT NULL REFERENCES instrument.versions,
    eligible boolean NOT NULL DEFAULT true,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (campaign, instrument_version)
);

CREATE TABLE admission.campaign_transitions (
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    from_status text NOT NULL CHECK (from_status IN ('draft', 'open', 'paused')),
    to_status text NOT NULL CHECK (to_status IN ('open', 'paused', 'closed')),
    reason text NOT NULL CHECK (reason IN (
        'opening', 'resumption', 'pause', 'immediate_stop', 'limit', 'deadline', 'early_termination'
    )),
    actor name NOT NULL DEFAULT session_user,
    approved_by name,
    recorded_reason instrument.synthetic_code,
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    CHECK (approved_by IS NULL OR approved_by <> actor),
    CHECK ((approved_by IS NULL) = (recorded_reason IS NULL))
);

CREATE TABLE admission.counters (
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    instrument_version instrument.synthetic_code,
    code text NOT NULL CHECK (code IN (
        'CNT-01', 'CNT-01c', 'CNT-02', 'CNT-03', 'CNT-04', 'CNT-05', 'CNT-06',
        'CNT-07', 'CNT-08', 'CNT-09', 'CNT-10', 'CNT-11', 'CNT-12', 'CNT-13', 'CNT-16', 'CNT-17'
    )),
    channel text CHECK (channel ~ '^CH-[0-9]{2}$'),
    value bigint NOT NULL CHECK (value >= 0),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    FOREIGN KEY (campaign, instrument_version) REFERENCES admission.campaign_versions,
    UNIQUE NULLS NOT DISTINCT (campaign, instrument_version, code, channel),
    CHECK ((code = 'CNT-01c') = (channel IS NOT NULL)),
    CHECK (instrument_version IS NOT NULL OR code IN (
        'CNT-07', 'CNT-09', 'CNT-11', 'CNT-12', 'CNT-16', 'CNT-17'
    ))
);

CREATE TABLE admission.submission_keys (
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    digest bytea NOT NULL CHECK (octet_length(digest) = 32),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    PRIMARY KEY (campaign, digest)
);

CREATE TABLE corpus.responses (
    response_id instrument.synthetic_code PRIMARY KEY DEFAULT ('SYN-' || gen_random_uuid()::text),
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    instrument_version instrument.synthetic_code NOT NULL,
    consent_text_version instrument.synthetic_code NOT NULL,
    answers jsonb NOT NULL CHECK (jsonb_typeof(answers) = 'object'),
    quality_flags jsonb NOT NULL CHECK (jsonb_typeof(quality_flags) = 'object'),
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    FOREIGN KEY (campaign, instrument_version) REFERENCES admission.campaign_versions,
    FOREIGN KEY (instrument_version, consent_text_version) REFERENCES instrument.version_consents
);

CREATE FUNCTION admission.increment(
    p_campaign text, p_version text, p_code text, p_channel text DEFAULT NULL
) RETURNS void LANGUAGE sql SET search_path = pg_catalog AS $$
    INSERT INTO admission.counters AS existing (campaign, instrument_version, code, channel, value)
    VALUES (p_campaign, p_version, p_code, p_channel, 1)
    ON CONFLICT (campaign, instrument_version, code, channel) DO UPDATE
    SET value = existing.value + 1;
$$;

CREATE FUNCTION admission.transition(
    p_campaign text, p_from text, p_to text, p_reason text, p_approver name DEFAULT NULL,
    p_recorded_reason instrument.synthetic_code DEFAULT NULL
) RETURNS void LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    UPDATE admission.campaigns
    SET status = p_to,
        close_reason = CASE WHEN p_to = 'closed' THEN p_reason END,
        pause_reason = CASE WHEN p_to = 'paused' THEN p_reason END,
        correction_recorded = false
    WHERE code = p_campaign AND status = p_from AND status <> 'closed';
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Transición de campaña no permitida';
    END IF;
    INSERT INTO admission.campaign_transitions (
        campaign, from_status, to_status, reason, approved_by, recorded_reason
    ) VALUES (p_campaign, p_from, p_to, p_reason, p_approver, p_recorded_reason);
END
$$;

-- Shared implementation of rows 1–9. No login role can execute it directly.
CREATE FUNCTION admission.evaluate(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text,
    p_instrument text, p_answers jsonb, p_invalid_values boolean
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
              OR jsonb_typeof(p_answers) IS DISTINCT FROM 'object' THEN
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
            );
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
    p_instrument text, p_answers jsonb
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, p_answers, false);
$$;

CREATE FUNCTION admission.reject_invalid(
    p_campaign text, p_digest bytea, p_affirmed boolean, p_consent text, p_instrument text
) RETURNS text LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT admission.evaluate(p_campaign, p_digest, p_affirmed, p_consent,
                              p_instrument, NULL, true);
$$;

CREATE FUNCTION admission.record_event(
    p_campaign text, p_version text, p_code text, p_channel text DEFAULT NULL
) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
    evaluated_at timestamptz;
BEGIN
    SELECT * INTO campaign FROM admission.campaigns AS c WHERE c.code = p_campaign FOR UPDATE;
    evaluated_at := clock_timestamp();
    IF campaign.status IS DISTINCT FROM 'open'
        OR evaluated_at < campaign.opens_at OR evaluated_at > campaign.deadline THEN
        RETURN 'not_open';
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM admission.campaign_versions
        WHERE campaign_versions.campaign = p_campaign AND instrument_version = p_version
    ) OR p_code IS NULL OR p_code NOT IN ('CNT-01', 'CNT-01c', 'CNT-02', 'CNT-03', 'CNT-04', 'CNT-05')
        OR (p_code = 'CNT-01c' AND (p_channel IS NULL OR p_channel !~ '^CH-[0-9]{2}$'))
        OR (p_code <> 'CNT-01c' AND p_channel IS NOT NULL) THEN
        RETURN 'invalid';
    END IF;
    PERFORM admission.increment(p_campaign, p_version, p_code, p_channel);
    RETURN 'recorded';
END
$$;

REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA admission, instrument FROM PUBLIC;
GRANT USAGE ON SCHEMA admission TO research_app, research_operator, research_approver;
GRANT EXECUTE ON FUNCTION admission.admit(text, bytea, boolean, text, text, jsonb),
    admission.reject_invalid(text, bytea, boolean, text, text),
    admission.record_event(text, text, text, text) TO research_app;
