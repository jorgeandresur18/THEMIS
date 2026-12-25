-- r0006_campaign_selector: the one selector snapshot a synthetic S1 campaign fixes (HER-10b).
-- ADR-0028 D28-07, D28-08 and D28-10 (accepted for R0/S0 only), AC28-14 and AC28-40.
-- Only the code, format and fingerprint of the snapshot are stored, never its content, and the
-- responses do not carry them (design HER-07 §6.2). Synthetic data only, R0/S0. No downgrade.

-- 1. Preconditions: fail closed before any DDL.
DO $$
BEGIN
    IF (SELECT array_agg(version_num::text ORDER BY version_num) FROM ops.alembic_version)
        IS DISTINCT FROM ARRAY['r0005_robust_submission'] THEN
        RAISE EXCEPTION 'r0006 requiere exactamente la revisión r0005_robust_submission';
    END IF;
    IF (SELECT array_agg(extname::text ORDER BY extname) FROM pg_extension)
        IS DISTINCT FROM ARRAY['plpgsql'] THEN
        RAISE EXCEPTION 'Extensiones no autorizadas en el clúster científico';
    END IF;
END
$$;

-- 2. The S1 provenance variables P18 and PAR are not V-prefixed (dictionary SYN-DICT-S1-v0.1).
-- Same body as r0001 except that exact pair; CREATE OR REPLACE keeps the owner and grants.
CREATE OR REPLACE FUNCTION instrument.register_version(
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
                OR (item->>1) IS NULL
                OR (item->>1) !~ '^(V[0-9]{2}[A-Za-z0-9_]*|P18|PAR)$'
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

-- 3. Audit action.
ALTER TABLE audit.events DROP CONSTRAINT events_action_domain;
ALTER TABLE audit.events ADD CONSTRAINT events_action_domain CHECK (action IN (
    'register_algorithm', 'register_retired_code', 'register_version',
    'approve_version', 'retire_version', 'approve_campaign', 'configure_campaign',
    'request_campaign_transition', 'transition_campaign', 'correct_campaign',
    'admit_batch', 'reject_batch_closed', 'reject_batch_capacity', 'reject_batch_invalid',
    'freeze_snapshot', 'apply_withdrawal', 'record_publication', 'register_selector'
));

-- 4. One snapshot per campaign, immutable: no role may update or delete it. A format that this
-- domain does not know cannot be registered, so the campaign cannot open with it (AC28-40).
CREATE TABLE admission.campaign_selectors (
    campaign instrument.synthetic_code PRIMARY KEY REFERENCES admission.campaigns,
    code text NOT NULL CHECK (code ~ '^SYN-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$'),
    format text NOT NULL CHECK (format = 'UED-SEL v1'),
    fingerprint instrument.sha256_hex NOT NULL,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
);
REVOKE ALL ON admission.campaign_selectors FROM PUBLIC;
CREATE TRIGGER campaign_selectors_guard BEFORE UPDATE OR DELETE ON admission.campaign_selectors
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
-- R10B-06 (024-F.28): TRUNCATE guard as for the 13 registers of r0005 (RR-M11-8); fail closed
-- unless exactly 14 immutable registers carry it.
CREATE TRIGGER no_truncate BEFORE TRUNCATE ON admission.campaign_selectors
    FOR EACH STATEMENT EXECUTE FUNCTION instrument.no_mutation();
DO $$
BEGIN
    IF (SELECT count(*) FROM pg_trigger AS t
        WHERE t.tgname = 'no_truncate' AND NOT t.tgisinternal
          AND (t.tgtype & 32) <> 0) <> 14 THEN
        RAISE EXCEPTION 'Protección contra TRUNCATE incompleta';
    END IF;
END
$$;

-- 5. The operator registers it while the campaign is a draft, once.
CREATE FUNCTION admission.register_selector(
    p_campaign instrument.synthetic_code, p_code text, p_format text,
    p_fingerprint instrument.sha256_hex
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM 1 FROM admission.campaigns WHERE code = p_campaign AND status = 'draft' FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Solo una campaña en borrador registra su instantánea';
    END IF;
    INSERT INTO admission.campaign_selectors (campaign, code, format, fingerprint)
    VALUES (p_campaign, p_code, p_format, p_fingerprint);
    INSERT INTO audit.events (action, object_code) VALUES ('register_selector', p_campaign);
END
$$;

-- 6. The application reads it for the opening of the form; nothing else.
CREATE FUNCTION admission.selector_pin(p_campaign text)
RETURNS TABLE (code text, fingerprint text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT s.code, s.fingerprint::text FROM admission.campaign_selectors AS s
    WHERE s.campaign = p_campaign
$$;

REVOKE EXECUTE ON FUNCTION
    admission.register_selector(instrument.synthetic_code, text, text, instrument.sha256_hex),
    admission.selector_pin(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION
    admission.register_selector(instrument.synthetic_code, text, text, instrument.sha256_hex)
    TO research_operator;
GRANT EXECUTE ON FUNCTION admission.selector_pin(text) TO research_app;
