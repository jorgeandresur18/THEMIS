-- r0010_dataset_profile: the dataset profile of each scientific cluster (Puerta B, ADR-0033,
-- Proposed). The profile is fixed once, from the name of the database, and the database enforces
-- it on every row:
--   themis_research_test      synthetic / test          codes SYN-        (R0/S0, unchanged)
--   themis_research_realcheck real      / verification  codes THM-CHECK-  (fabricated answers)
--   themis_research_real      real      / production    codes THM-        (never THM-CHECK-)
-- In a synthetic cluster this migration only records the profile and adds the read function: no
-- table, constraint, function or grant of R0/S0 changes. In a real cluster it runs on an empty,
-- freshly provisioned database and: replaces the code domain and every dataset_kind constraint,
-- gives responses real identifiers, accepts only the H11 selector, refuses channel C batches,
-- snapshots and publications (they need their own decision), and makes the opening of a campaign
-- depend on an R1 authorisation recorded by the approver. No downgrade.

-- 1. Preconditions: fail closed before any change.
DO $$
BEGIN
    IF (SELECT array_agg(version_num::text ORDER BY version_num) FROM ops.alembic_version)
        IS DISTINCT FROM ARRAY['r0009_organisation_ref'] THEN
        RAISE EXCEPTION 'r0010 requiere exactamente la revisión r0009_organisation_ref';
    END IF;
    IF (SELECT array_agg(extname::text ORDER BY extname) FROM pg_extension)
        IS DISTINCT FROM ARRAY['plpgsql'] THEN
        RAISE EXCEPTION 'Extensiones no autorizadas en el clúster científico';
    END IF;
    IF current_database() NOT IN (
        'themis_research_test', 'themis_research_realcheck', 'themis_research_real'
    ) THEN
        RAISE EXCEPTION 'Base científica sin perfil de datos conocido';
    END IF;
    -- A real profile is only ever created on an empty cluster: nothing synthetic is relabelled.
    IF current_database() <> 'themis_research_test' AND (
        EXISTS (SELECT 1 FROM instrument.versions) OR EXISTS (SELECT 1 FROM admission.campaigns)
        OR EXISTS (SELECT 1 FROM corpus.responses) OR EXISTS (SELECT 1 FROM audit.events)
    ) THEN
        RAISE EXCEPTION 'El perfil real solo se crea en un clúster vacío';
    END IF;
END
$$;

-- 2. The profile, one immutable row.
CREATE TABLE ops.dataset_profile (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    kind text NOT NULL,
    purpose text NOT NULL,
    database text NOT NULL,
    code_prefix text NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT dataset_profile_known CHECK ((kind, purpose, database, code_prefix) IN (
        ('synthetic', 'test', 'themis_research_test', 'SYN-'),
        ('real', 'verification', 'themis_research_realcheck', 'THM-CHECK-'),
        ('real', 'production', 'themis_research_real', 'THM-')
    ))
);
REVOKE ALL ON ops.dataset_profile FROM PUBLIC;
INSERT INTO ops.dataset_profile (kind, purpose, database, code_prefix)
SELECT p.kind, p.purpose, p.database, p.code_prefix
FROM (VALUES
    ('synthetic', 'test', 'themis_research_test', 'SYN-'),
    ('real', 'verification', 'themis_research_realcheck', 'THM-CHECK-'),
    ('real', 'production', 'themis_research_real', 'THM-')
) AS p(kind, purpose, database, code_prefix)
WHERE p.database = current_database();
CREATE TRIGGER dataset_profile_guard BEFORE UPDATE OR DELETE ON ops.dataset_profile
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
CREATE TRIGGER no_truncate BEFORE TRUNCATE ON ops.dataset_profile
    FOR EACH STATEMENT EXECUTE FUNCTION instrument.no_mutation();

-- 3. Every process checks the profile at startup (gate, application, operator, backup status).
CREATE FUNCTION instrument.dataset_profile()
RETURNS TABLE (kind text, purpose text, database text, code_prefix text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT p.kind, p.purpose, p.database, p.code_prefix FROM ops.dataset_profile AS p
$$;
REVOKE EXECUTE ON FUNCTION instrument.dataset_profile() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION instrument.dataset_profile()
    TO research_app, research_operator, research_approver, research_backup;

-- 4. Real profiles only.
DO $real$
DECLARE
    profile ops.dataset_profile%ROWTYPE;
    pattern text;
    target record;
    check_name text;
BEGIN
    SELECT * INTO STRICT profile FROM ops.dataset_profile;
    IF profile.kind <> 'real' THEN
        RETURN;
    END IF;

    -- 4.1 Code namespace. The fingerprint algorithms keep their names (they name a procedure).
    pattern := CASE profile.purpose
        WHEN 'verification' THEN '^(THM-CHECK-[A-Za-z0-9][A-Za-z0-9._-]{0,126}|SYN-FP-[12])$'
        ELSE '^(THM-(?!CHECK-)[A-Za-z0-9][A-Za-z0-9._-]{0,126}|SYN-FP-[12])$'
    END;
    FOR check_name IN
        SELECT conname FROM pg_constraint WHERE contypid = 'instrument.synthetic_code'::regtype
    LOOP
        EXECUTE format('ALTER DOMAIN instrument.synthetic_code DROP CONSTRAINT %I', check_name);
    END LOOP;
    EXECUTE format(
        'ALTER DOMAIN instrument.synthetic_code ADD CONSTRAINT dataset_code CHECK (VALUE ~ %L)',
        pattern
    );

    -- 4.2 Every dataset_kind column holds 'real' only.
    FOR target IN
        SELECT a.attrelid::regclass AS rel, a.attnum, c.relname
        FROM pg_attribute AS a
        JOIN pg_class AS c ON c.oid = a.attrelid
        JOIN pg_namespace AS n ON n.oid = c.relnamespace
        WHERE a.attname = 'dataset_kind' AND NOT a.attisdropped AND c.relkind = 'r'
            AND n.nspname IN ('instrument', 'admission', 'corpus', 'audit', 'withdrawal',
                              'snapshot', 'aggregate', 'ops')
    LOOP
        FOR check_name IN
            SELECT conname FROM pg_constraint
            WHERE conrelid = target.rel AND contype = 'c' AND conkey = ARRAY[target.attnum]
        LOOP
            EXECUTE format('ALTER TABLE %s DROP CONSTRAINT %I', target.rel, check_name);
        END LOOP;
        EXECUTE format(
            'ALTER TABLE %s ALTER COLUMN dataset_kind SET DEFAULT %L, '
            'ADD CONSTRAINT %I CHECK (dataset_kind = %L)',
            target.rel, 'real', target.relname || '_dataset_kind_real', 'real'
        );
    END LOOP;

    -- 4.3 Versions are approved for this profile only.
    SELECT conname INTO STRICT check_name FROM pg_constraint
    WHERE conrelid = 'instrument.versions'::regclass AND contype = 'c'
        AND pg_get_constraintdef(oid) LIKE '%approval_scope%';
    EXECUTE format('ALTER TABLE instrument.versions DROP CONSTRAINT %I', check_name);
    EXECUTE format(
        'ALTER TABLE instrument.versions ALTER COLUMN approval_scope SET DEFAULT %L, '
        'ADD CONSTRAINT versions_approval_scope_real CHECK (approval_scope = %L)',
        'real_' || profile.purpose, 'real_' || profile.purpose
    );

    -- 4.4 Responses get identifiers of this profile.
    EXECUTE format(
        'ALTER TABLE corpus.responses ALTER COLUMN response_id SET DEFAULT (%L || gen_random_uuid()::text)',
        profile.code_prefix
    );

    -- 4.5 Only the H11 snapshot of real organisations; never the synthetic directory.
    ALTER TABLE admission.campaign_selectors DROP CONSTRAINT campaign_selectors_code_domain;
    ALTER TABLE admission.campaign_selectors ADD CONSTRAINT campaign_selectors_code_real
        CHECK (code ~ '^H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$');

    -- Fail closed if any synthetic constraint survived.
    SELECT string_agg(k.conrelid::regclass::text || '.' || k.conname, ', ') INTO check_name
    FROM pg_constraint AS k
    JOIN pg_namespace AS n ON n.oid = k.connamespace
    WHERE n.nspname IN ('instrument', 'admission', 'corpus', 'audit', 'withdrawal',
                        'snapshot', 'aggregate', 'ops')
        -- The profile table lists the three profiles on purpose.
        AND k.conrelid <> 'ops.dataset_profile'::regclass
        -- The domain keeps its historical name (synthetic_code): look for values only.
        AND pg_get_constraintdef(k.oid) ~ $re$('synthetic'|synthetic_r0|SYN-UED|\^SYN-\[)$re$;
    IF check_name IS NOT NULL THEN
        RAISE EXCEPTION 'Restricción sintética en un clúster real: %', check_name;
    END IF;
END
$real$;

-- 5. Real profiles only: what the real collection does not do yet, the database refuses.
CREATE FUNCTION ops.refuse_in_real_profile() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    RAISE EXCEPTION 'Operación no habilitada en el perfil de datos reales (ADR-0033)';
END
$$;
REVOKE EXECUTE ON FUNCTION ops.refuse_in_real_profile() FROM PUBLIC;

DO $refuse$
DECLARE
    target text;
BEGIN
    IF (SELECT kind FROM ops.dataset_profile) <> 'real' THEN
        DROP FUNCTION ops.refuse_in_real_profile();
        RETURN;
    END IF;
    -- Channel C batches, snapshots and publications of real data need their own decision.
    FOREACH target IN ARRAY ARRAY['admission.batches', 'snapshot.snapshots', 'snapshot.publications']
    LOOP
        EXECUTE format(
            'CREATE TRIGGER refuse_in_real_profile BEFORE INSERT ON %s '
            'FOR EACH STATEMENT EXECUTE FUNCTION ops.refuse_in_real_profile()',
            target
        );
    END LOOP;
END
$refuse$;

-- 6. Real profiles only: the R1 authorisation of a campaign (decision of the owner, recorded by
-- the approver with the code of the act). Without it the database refuses to open the campaign.
DO $authorise$
BEGIN
    IF (SELECT kind FROM ops.dataset_profile) <> 'real' THEN
        RETURN;
    END IF;

    ALTER TABLE audit.events DROP CONSTRAINT events_action_domain;
    ALTER TABLE audit.events ADD CONSTRAINT events_action_domain CHECK (action IN (
        'register_algorithm', 'register_retired_code', 'register_version',
        'approve_version', 'retire_version', 'approve_campaign', 'configure_campaign',
        'request_campaign_transition', 'transition_campaign', 'correct_campaign',
        'admit_batch', 'reject_batch_closed', 'reject_batch_capacity', 'reject_batch_invalid',
        'freeze_snapshot', 'apply_withdrawal', 'record_publication', 'register_selector',
        'authorize_real_campaign'
    ));

    CREATE TABLE admission.real_authorizations (
        campaign instrument.synthetic_code PRIMARY KEY REFERENCES admission.campaigns,
        act text NOT NULL CHECK (act ~ '^[A-Z0-9][A-Z0-9.-]{2,63}$'),
        authorized_by name NOT NULL DEFAULT session_user,
        authorized_at timestamptz NOT NULL DEFAULT clock_timestamp(),
        dataset_kind text NOT NULL DEFAULT 'real' CHECK (dataset_kind = 'real')
    );
    REVOKE ALL ON admission.real_authorizations FROM PUBLIC;
    CREATE TRIGGER real_authorizations_guard BEFORE UPDATE OR DELETE ON admission.real_authorizations
        FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();
    CREATE TRIGGER no_truncate BEFORE TRUNCATE ON admission.real_authorizations
        FOR EACH STATEMENT EXECUTE FUNCTION instrument.no_mutation();
END
$authorise$;

CREATE FUNCTION admission.authorize_real_campaign(
    p_campaign instrument.synthetic_code, p_act text
) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    campaign admission.campaigns%ROWTYPE;
BEGIN
    IF (SELECT kind FROM ops.dataset_profile) <> 'real' THEN
        RAISE EXCEPTION 'Solo un clúster real registra autorizaciones R1';
    END IF;
    SELECT * INTO campaign FROM admission.campaigns WHERE code = p_campaign FOR UPDATE;
    IF NOT FOUND OR campaign.status <> 'draft' OR clock_timestamp() > campaign.deadline
        OR NOT EXISTS (
            SELECT 1 FROM admission.campaign_versions AS cv
            JOIN instrument.versions AS v ON v.code = cv.instrument_version
            JOIN instrument.version_consents AS vc ON vc.version_code = v.code
            JOIN instrument.versions AS c ON c.code = vc.consent_code
            WHERE cv.campaign = p_campaign AND cv.eligible AND v.lifecycle = 'approved'
                AND c.kind = 'consent' AND c.lifecycle = 'approved'
        ) THEN
        RAISE EXCEPTION 'Autorización R1 no permitida';
    END IF;
    INSERT INTO admission.real_authorizations (campaign, act) VALUES (p_campaign, p_act);
    INSERT INTO audit.events (action, object_code) VALUES ('authorize_real_campaign', p_campaign);
END
$$;

CREATE FUNCTION admission.require_real_authorization() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog AS $$
BEGIN
    IF OLD.status = 'draft' AND NEW.status = 'open' AND NOT EXISTS (
        SELECT 1 FROM admission.real_authorizations AS a WHERE a.campaign = NEW.code
    ) THEN
        RAISE EXCEPTION 'Campaña real sin autorización R1 registrada';
    END IF;
    RETURN NEW;
END
$$;
REVOKE EXECUTE ON FUNCTION admission.authorize_real_campaign(instrument.synthetic_code, text),
    admission.require_real_authorization() FROM PUBLIC;

DO $wire$
BEGIN
    IF (SELECT kind FROM ops.dataset_profile) <> 'real' THEN
        DROP FUNCTION admission.authorize_real_campaign(instrument.synthetic_code, text);
        DROP FUNCTION admission.require_real_authorization();
        RETURN;
    END IF;
    CREATE TRIGGER require_real_authorization BEFORE UPDATE OF status ON admission.campaigns
        FOR EACH ROW EXECUTE FUNCTION admission.require_real_authorization();
    GRANT EXECUTE ON FUNCTION admission.authorize_real_campaign(instrument.synthetic_code, text)
        TO research_approver;
END
$wire$;
