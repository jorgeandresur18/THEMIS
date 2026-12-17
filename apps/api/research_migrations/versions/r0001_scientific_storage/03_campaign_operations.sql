CREATE TABLE admission.transition_requests (
    campaign instrument.synthetic_code PRIMARY KEY REFERENCES admission.campaigns,
    action text NOT NULL CHECK (action IN ('opening', 'resumption', 'early_termination')),
    reason_code instrument.synthetic_code NOT NULL,
    requested_by name NOT NULL DEFAULT session_user,
    approved_by name,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    CHECK (approved_by IS NULL OR approved_by <> requested_by)
);

CREATE TABLE admission.campaign_corrections (
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    previous_version instrument.synthetic_code NOT NULL,
    new_version instrument.synthetic_code NOT NULL,
    deviation_code instrument.synthetic_code NOT NULL,
    approved_by name NOT NULL DEFAULT session_user,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    FOREIGN KEY (campaign, previous_version) REFERENCES admission.campaign_versions,
    FOREIGN KEY (campaign, new_version) REFERENCES admission.campaign_versions,
    PRIMARY KEY (campaign, new_version),
    CHECK (previous_version <> new_version)
);

CREATE FUNCTION admission.configure_campaign(
    p_campaign instrument.synthetic_code, p_opening_day date,
    p_versions instrument.synthetic_code[]
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    opening timestamptz;
    cutoff timestamptz;
BEGIN
    IF coalesce(cardinality(p_versions), 0) = 0 THEN
        RAISE EXCEPTION 'Campaña sin versiones';
    END IF;
    opening := p_opening_day::timestamp AT TIME ZONE 'America/Guayaquil';
    -- Provisional hasta PP-03. Exactamente 23:59:59 del día 56.
    cutoff := (p_opening_day + 55 + time '23:59:59') AT TIME ZONE 'America/Guayaquil';
    INSERT INTO admission.campaigns (code, opens_at, deadline) VALUES (p_campaign, opening, cutoff);
    INSERT INTO admission.campaign_versions (campaign, instrument_version)
    SELECT p_campaign, v.code FROM instrument.versions AS v
    WHERE v.code = ANY(p_versions) AND v.kind = 'instrument';
    IF NOT EXISTS (SELECT 1 FROM admission.campaign_versions WHERE campaign = p_campaign)
        OR EXISTS (
            SELECT 1 FROM unnest(p_versions) AS requested(code)
            WHERE NOT EXISTS (
                SELECT 1 FROM admission.campaign_versions AS cv
                WHERE cv.campaign = p_campaign AND cv.instrument_version = requested.code
            )
        ) THEN
        RAISE EXCEPTION 'Versiones de campaña incompatibles';
    END IF;
    INSERT INTO audit.events (action, object_code) VALUES ('configure_campaign', p_campaign);
END
$$;

CREATE FUNCTION admission.check_transition(p_campaign text, p_action text) RETURNS text
LANGUAGE plpgsql SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
BEGIN
    SELECT * INTO campaign FROM admission.campaigns WHERE code = p_campaign FOR UPDATE;
    IF NOT FOUND OR clock_timestamp() > campaign.deadline OR (
       CASE p_action
           WHEN 'opening' THEN campaign.status <> 'draft'
           WHEN 'resumption' THEN campaign.status <> 'paused'
               OR (campaign.pause_reason = 'immediate_stop' AND NOT campaign.correction_recorded)
           WHEN 'early_termination' THEN campaign.status NOT IN ('open', 'paused')
           ELSE true
       END
    ) THEN
        RAISE EXCEPTION 'Operación de campaña no permitida';
    END IF;
    RETURN campaign.status;
END
$$;

CREATE FUNCTION admission.request_transition(
    p_campaign instrument.synthetic_code, p_action text, p_reason instrument.synthetic_code
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM admission.check_transition(p_campaign, p_action);
    INSERT INTO admission.transition_requests (campaign, action, reason_code)
    VALUES (p_campaign, p_action, p_reason)
    ON CONFLICT (campaign) DO UPDATE
    SET action = excluded.action, reason_code = excluded.reason_code,
        requested_by = session_user, approved_by = NULL;
    INSERT INTO audit.events (action, object_code) VALUES ('request_campaign_transition', p_campaign);
END
$$;

CREATE FUNCTION admission.approve_transition(
    p_campaign instrument.synthetic_code, p_action text, p_reason instrument.synthetic_code
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM admission.check_transition(p_campaign, p_action);
    UPDATE admission.transition_requests
    SET approved_by = session_user
    WHERE campaign = p_campaign AND action = p_action AND reason_code = p_reason
        AND requested_by <> session_user AND approved_by IS NULL;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No existe una solicitud pendiente para aprobar';
    END IF;
    INSERT INTO audit.events (action, object_code) VALUES ('approve_campaign', p_campaign);
END
$$;

CREATE FUNCTION admission.apply_transition(
    p_campaign instrument.synthetic_code, p_action text, p_reason instrument.synthetic_code
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    previous_status text;
    approver name;
BEGIN
    previous_status := admission.check_transition(p_campaign, p_action);
    DELETE FROM admission.transition_requests
    WHERE campaign = p_campaign AND action = p_action AND reason_code = p_reason
        AND requested_by = session_user AND approved_by IS NOT NULL AND approved_by <> session_user
    RETURNING approved_by INTO approver;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Falta la aprobación independiente de la transición';
    END IF;
    IF p_action IN ('opening', 'resumption') AND NOT EXISTS (
        SELECT 1 FROM admission.campaign_versions AS cv
        JOIN instrument.versions AS v ON v.code = cv.instrument_version
        JOIN instrument.version_consents AS vc ON vc.version_code = v.code
        JOIN instrument.versions AS c ON c.code = vc.consent_code
        WHERE cv.campaign = p_campaign AND cv.eligible AND v.lifecycle = 'approved'
            AND c.kind = 'consent' AND c.lifecycle = 'approved'
    ) THEN
        RAISE EXCEPTION 'Campaña sin versión admitida';
    END IF;
    PERFORM admission.transition(
        p_campaign, previous_status, CASE WHEN p_action = 'early_termination' THEN 'closed'
                                          ELSE 'open' END, p_action, approver, p_reason
    );
    INSERT INTO audit.events (action, object_code) VALUES ('transition_campaign', p_campaign);
END
$$;

CREATE FUNCTION admission.pause_campaign(
    p_campaign instrument.synthetic_code, p_reason text
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF p_reason IS NULL OR p_reason NOT IN ('pause', 'immediate_stop') THEN
        RAISE EXCEPTION 'Motivo de pausa no admitido';
    END IF;
    PERFORM admission.transition(p_campaign, 'open', 'paused', p_reason);
    DELETE FROM admission.transition_requests WHERE campaign = p_campaign;
    INSERT INTO audit.events (action, object_code) VALUES ('transition_campaign', p_campaign);
END
$$;

CREATE FUNCTION admission.correct_campaign(
    p_campaign instrument.synthetic_code, p_old instrument.synthetic_code,
    p_new instrument.synthetic_code, p_deviation instrument.synthetic_code
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
BEGIN
    SELECT * INTO campaign FROM admission.campaigns WHERE code = p_campaign FOR UPDATE;
    IF NOT FOUND OR campaign.status <> 'paused'
        OR campaign.pause_reason IS DISTINCT FROM 'immediate_stop'
        OR clock_timestamp() > campaign.deadline
        OR NOT EXISTS (
            SELECT 1 FROM instrument.versions
            WHERE code = p_new AND kind = 'instrument' AND lifecycle = 'approved'
            FOR SHARE
        ) THEN
        RAISE EXCEPTION 'Corrección de campaña no permitida';
    END IF;
    UPDATE admission.campaign_versions SET eligible = false
    WHERE campaign_versions.campaign = p_campaign AND instrument_version = p_old AND eligible;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No existe una versión elegible para sustituir';
    END IF;
    INSERT INTO admission.campaign_versions (campaign, instrument_version) VALUES (p_campaign, p_new);
    INSERT INTO admission.campaign_corrections (
        campaign, previous_version, new_version, deviation_code
    ) VALUES (p_campaign, p_old, p_new, p_deviation);
    UPDATE admission.campaigns SET correction_recorded = true WHERE code = p_campaign;
    DELETE FROM admission.transition_requests WHERE transition_requests.campaign = p_campaign;
    INSERT INTO audit.events (action, object_code) VALUES ('correct_campaign', p_campaign);
END
$$;

REVOKE EXECUTE ON FUNCTION admission.check_transition(text, text),
    admission.configure_campaign(instrument.synthetic_code, date, instrument.synthetic_code[]),
    admission.request_transition(instrument.synthetic_code, text, instrument.synthetic_code),
    admission.approve_transition(instrument.synthetic_code, text, instrument.synthetic_code),
    admission.apply_transition(instrument.synthetic_code, text, instrument.synthetic_code),
    admission.pause_campaign(instrument.synthetic_code, text),
    admission.correct_campaign(
        instrument.synthetic_code, instrument.synthetic_code,
        instrument.synthetic_code, instrument.synthetic_code
    ) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION
    admission.configure_campaign(instrument.synthetic_code, date, instrument.synthetic_code[]),
    admission.request_transition(instrument.synthetic_code, text, instrument.synthetic_code),
    admission.apply_transition(instrument.synthetic_code, text, instrument.synthetic_code),
    admission.pause_campaign(instrument.synthetic_code, text) TO research_operator;
GRANT EXECUTE ON FUNCTION
    admission.approve_transition(instrument.synthetic_code, text, instrument.synthetic_code),
    admission.correct_campaign(
        instrument.synthetic_code, instrument.synthetic_code,
        instrument.synthetic_code, instrument.synthetic_code
    ) TO research_approver;
