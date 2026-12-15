-- 0011: common daily synthetic domain (A-03), explicit temporal evidence attributes (A-01),
-- historical employer attribution (M-02/M-03), rule registry trust boundary and append-only
-- rule rows (M-01/A-02/B-05), audit correlation for declarations (B-04).
-- Existing rows are not reinterpreted: unknown dates remain unknown.

-- A-03 -----------------------------------------------------------------------------------------
-- One inclusive civil-day domain, America/Guayaquil business days: [2024-01-01, 2025-12-31].
ALTER DOMAIN atlas.evidence_date DROP CONSTRAINT evidence_date_check;
ALTER DOMAIN atlas.evidence_date ADD CONSTRAINT evidence_date_check
    CHECK (VALUE BETWEEN DATE '2024-01-01' AND DATE '2025-12-31');

DO $$
DECLARE item record;
BEGIN
    FOR item IN SELECT conrelid::regclass AS relation, conname FROM pg_constraint
        WHERE contype='c' AND conrelid IN ('atlas.casework_work_periods'::regclass,
                                           'atlas.casework_affiliation_periods'::regclass)
          AND pg_get_constraintdef(oid) LIKE '%2024-04-01%'
    LOOP
        EXECUTE format('ALTER TABLE %s DROP CONSTRAINT %I', item.relation, item.conname);
    END LOOP;
    FOR item IN SELECT conname FROM pg_constraint
        WHERE contype='c' AND conrelid='atlas.evidence_checks'::regclass
          AND pg_get_constraintdef(oid) LIKE '%2025-02-01%'
    LOOP
        EXECUTE format('ALTER TABLE atlas.evidence_checks DROP CONSTRAINT %I', item.conname);
    END LOOP;
END $$;
ALTER TABLE atlas.casework_work_periods ADD CONSTRAINT work_periods_day_domain CHECK (
    (start_date IS NULL OR start_date BETWEEN DATE '2024-01-01' AND DATE '2025-12-31')
    AND (end_date IS NULL OR end_date BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'));
ALTER TABLE atlas.casework_affiliation_periods ADD CONSTRAINT affiliation_periods_day_domain CHECK (
    (start_date IS NULL OR start_date BETWEEN DATE '2024-01-01' AND DATE '2025-12-31')
    AND (end_date IS NULL OR end_date BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'));
ALTER TABLE atlas.evidence_checks ADD CONSTRAINT evidence_checks_mask_domain
    CHECK (NOT isempty(mask) AND mask <@ daterange('2024-01-01','2026-01-01'));

-- M-02/M-03 ------------------------------------------------------------------------------------
-- Employer in effect over time. Only employer changes are recorded; other case edits do not
-- affect attribution. History before this migration is unknown: a baseline row starts now.
CREATE TABLE atlas.casework_employer_history (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    case_id uuid NOT NULL REFERENCES atlas.casework_cases ON DELETE CASCADE,
    effective_from timestamptz NOT NULL DEFAULT clock_timestamp(),
    company_id uuid REFERENCES atlas.directory_companies(id),
    provenance text NOT NULL CHECK (provenance IN ('recorded','baseline'))
);
CREATE INDEX casework_employer_history_case ON atlas.casework_employer_history
    (case_id, effective_from DESC, id DESC);
INSERT INTO atlas.casework_employer_history(case_id,company_id,provenance)
SELECT id,company_id,'baseline' FROM atlas.casework_cases;
CREATE POLICY employer_history_owner ON atlas.casework_employer_history TO themis_app
    USING (EXISTS (SELECT 1 FROM atlas.casework_cases c WHERE c.id=case_id AND c.deleted_at IS NULL
        AND c.owner_id::text=current_setting('app.user_id', true)));
CREATE POLICY employer_history_maintenance ON atlas.casework_employer_history TO themis_migrator
    USING (true) WITH CHECK (true);

CREATE FUNCTION atlas.record_employer() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
BEGIN
    IF TG_OP='INSERT' OR NEW.company_id IS DISTINCT FROM OLD.company_id THEN
        INSERT INTO atlas.casework_employer_history(case_id,company_id,provenance)
        VALUES (NEW.id,NEW.company_id,'recorded');
    END IF;
    RETURN NULL;
END $$;
CREATE TRIGGER casework_employer_history AFTER INSERT OR UPDATE OF company_id
    ON atlas.casework_cases FOR EACH ROW EXECUTE FUNCTION atlas.record_employer();

-- NULL when unknown (before the baseline) or when no employer was declared at that moment.
CREATE FUNCTION atlas.employer_at(target uuid, moment timestamptz) RETURNS uuid
LANGUAGE sql STABLE SET search_path TO pg_catalog AS $$
    SELECT company_id FROM atlas.casework_employer_history
    WHERE case_id=target AND effective_from<=moment
    ORDER BY effective_from DESC, id DESC LIMIT 1
$$;

-- A-01 -----------------------------------------------------------------------------------------
ALTER TABLE atlas.evidence_catalog ADD COLUMN validity_rule text NOT NULL DEFAULT 'required'
    CHECK (validity_rule IN ('required','not_applicable'));

ALTER TABLE atlas.evidence_sources
    ADD COLUMN issued_state text, ADD COLUMN validity_state text, ADD COLUMN validity daterange,
    ADD COLUMN emission_of integer, ADD COLUMN recorded_by text, ADD COLUMN approval_id uuid
        REFERENCES atlas.evidence_approvals ON DELETE CASCADE;
UPDATE atlas.evidence_sources SET
    issued_state=CASE WHEN kind='declaration' THEN 'not_applicable'
                      WHEN issued_on IS NULL THEN 'unknown' ELSE 'known' END,
    validity_state=CASE WHEN kind='declaration' THEN 'not_applicable' ELSE 'unknown' END,
    recorded_by=CASE WHEN kind='declaration' THEN 'worker' ELSE 'evidence_operator' END;
ALTER TABLE atlas.evidence_sources
    ALTER COLUMN issued_state SET NOT NULL, ALTER COLUMN validity_state SET NOT NULL,
    ALTER COLUMN recorded_by SET NOT NULL,
    ADD CONSTRAINT evidence_sources_issued_state CHECK (
        issued_state IN ('known','unknown','not_applicable')
        AND (issued_state='known')=(issued_on IS NOT NULL)
        AND (kind='declaration')=(issued_state='not_applicable')),
    ADD CONSTRAINT evidence_sources_validity_state CHECK (
        validity_state IN ('known','unknown','not_applicable')
        AND (validity_state='known')=(validity IS NOT NULL)
        AND (kind<>'declaration' OR validity_state='not_applicable')
        AND (validity IS NULL OR (NOT isempty(validity) AND NOT lower_inf(validity)
             AND NOT upper_inf(validity) AND validity <@ daterange('2024-01-01','2026-01-01')))),
    ADD CONSTRAINT evidence_sources_emission_of CHECK (emission_of>0 AND emission_of<revision),
    ADD CONSTRAINT evidence_sources_emission_act FOREIGN KEY (case_id,scope,id,emission_of)
        REFERENCES atlas.evidence_sources(case_id,scope,id,revision) ON DELETE CASCADE,
    ADD CONSTRAINT evidence_sources_recorded_by CHECK (
        recorded_by IN ('worker','evidence_operator')
        AND (recorded_by='worker')=(kind='declaration')
        AND (recorded_by='evidence_operator' OR approval_id IS NULL));

ALTER TABLE atlas.evidence_assertions
    ADD COLUMN observed_state text, ADD COLUMN observation_of integer, ADD COLUMN change_kind text;
UPDATE atlas.evidence_assertions SET
    observed_state=CASE WHEN observed_on IS NULL THEN 'unknown' ELSE 'known' END,
    change_kind=CASE WHEN retired THEN 'retirement' WHEN revision=1 THEN 'initial'
                     ELSE 'unspecified' END;
ALTER TABLE atlas.evidence_assertions
    ALTER COLUMN observed_state SET NOT NULL, ALTER COLUMN change_kind SET NOT NULL,
    ADD CONSTRAINT evidence_assertions_observed_state CHECK (
        observed_state IN ('known','unknown') AND (observed_state='known')=(observed_on IS NOT NULL)),
    ADD CONSTRAINT evidence_assertions_change_kind CHECK (
        change_kind IN ('initial','transcription','new_observation','retirement','unspecified')
        -- 'initial' only at revision 1; legacy 0009 documents may be retired at revision 1.
        AND (change_kind<>'initial' OR revision=1)
        AND (revision=1 OR change_kind<>'initial')
        AND (revision>1 OR change_kind IN ('initial','retirement'))
        AND retired=(change_kind='retirement')
        AND (observation_of IS NULL OR change_kind IN ('transcription','retirement'))
        AND (change_kind<>'transcription' OR observation_of IS NOT NULL)),
    ADD CONSTRAINT evidence_assertions_observation_of CHECK (
        observation_of>0 AND observation_of<revision),
    ADD CONSTRAINT evidence_assertions_observation_act FOREIGN KEY (case_id,scope,id,observation_of)
        REFERENCES atlas.evidence_assertions(case_id,scope,id,revision) ON DELETE CASCADE;

ALTER TABLE atlas.evidence_checks ADD COLUMN checked_at timestamptz,
    ADD COLUMN approval_id uuid REFERENCES atlas.evidence_approvals ON DELETE CASCADE;
UPDATE atlas.evidence_checks SET checked_at=recorded_at;
ALTER TABLE atlas.evidence_checks ALTER COLUMN checked_at SET NOT NULL,
    ADD CONSTRAINT evidence_checks_checked_at CHECK (checked_at<=recorded_at);

-- Functions ------------------------------------------------------------------------------------
-- An acquired scope stays valid after an employer rectification (M-02); acquiring a new scope
-- still requires the case's current employer to match the catalog.
CREATE OR REPLACE FUNCTION atlas.evidence_scope(target uuid, relation text) RETURNS boolean
LANGUAGE plpgsql SET search_path TO pg_catalog AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM atlas.evidence_scopes WHERE case_id=target AND scope=relation)
    THEN
        INSERT INTO atlas.evidence_scopes(case_id,scope,company_id)
        SELECT c.id,k.scope,c.company_id
        FROM atlas.casework_cases c JOIN atlas.directory_companies d ON d.id=c.company_id
        JOIN atlas.evidence_catalog k ON k.employer=d.tax_id
        WHERE c.id=target AND c.deleted_at IS NULL AND c.dataset_kind='synthetic'
          AND k.scope=relation
        ON CONFLICT (case_id,scope) DO NOTHING;
    END IF;
    RETURN EXISTS (SELECT 1 FROM atlas.evidence_scopes s
        JOIN atlas.casework_cases c ON c.id=s.case_id
        WHERE s.case_id=target AND s.scope=relation AND c.deleted_at IS NULL
          AND c.dataset_kind='synthetic');
END $$;

DROP FUNCTION atlas.evidence_declare(uuid,jsonb,uuid,uuid,integer,text);
CREATE FUNCTION atlas.evidence_declare(target uuid, item jsonb, request uuid,
    installation uuid, epoch uuid, sequence integer, digest text) RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    actor uuid;
    relation text := item->>'scope';
    claim uuid := (item->>'claim')::uuid;
    expected integer := (item->>'expected')::integer;
    change text := coalesce(item->>'change','initial');
    prior atlas.evidence_assertions%ROWTYPE;
    root_id uuid;
    observed date := (item->>'observed_on')::date;
    act integer;
BEGIN
    IF request IS NULL OR NOT atlas.evidence_checkpoint(installation,epoch,sequence,digest)
    THEN RETURN false; END IF;
    SELECT c.owner_id INTO actor FROM atlas.casework_cases c
    JOIN atlas.identity_users u ON u.id=c.owner_id AND u.status='active'
    JOIN atlas.identity_user_roles r ON r.user_id=u.id AND r.role='worker'
    WHERE c.id=target AND c.owner_id::text=current_setting('app.user_id',true)
      AND c.deleted_at IS NULL AND c.dataset_kind='synthetic' FOR UPDATE OF c;
    IF actor IS NULL OR expected IS NULL OR expected<0 OR claim IS NULL
       OR jsonb_typeof(item) IS DISTINCT FROM 'object' OR
       item - ARRAY['scope','claim','expected','change','polarity','start_min','start_max',
                    'end_min','end_max','observed_on','affiliation_start','affiliation_start_max',
                    'retired'] <> '{}'::jsonb
    THEN RETURN false; END IF;
    SELECT a.* INTO prior FROM atlas.evidence_assertions a
    JOIN atlas.evidence_sources s ON
        (s.case_id,s.scope,s.id,s.revision)=(a.case_id,a.scope,a.source_id,a.source_revision)
    WHERE a.case_id=target AND a.scope=relation AND a.id=claim AND s.kind='declaration'
    ORDER BY a.revision DESC LIMIT 1;
    IF coalesce(prior.revision,0)<>expected OR prior.retired
       OR (expected=0)<>(change='initial')
       OR change NOT IN ('initial','transcription','new_observation','retirement')
       OR (change='retirement')<>coalesce((item->>'retired')::boolean,false)
    THEN RETURN false; END IF;
    IF change IN ('transcription','retirement') THEN
        -- The same observation act: its date is carried, never replaced or invented.
        act := coalesce(prior.observation_of,prior.revision);
        IF observed IS NOT NULL AND observed IS DISTINCT FROM prior.observed_on
        THEN RETURN false; END IF;
        observed := prior.observed_on;
    END IF;
    IF expected=0 AND NOT atlas.evidence_scope(target,relation) THEN RETURN false; END IF;
    root_id := coalesce(prior.source_id,gen_random_uuid());
    INSERT INTO atlas.evidence_sources(case_id,scope,id,revision,kind,origin,issued_state,
        validity_state,recorded_by)
    VALUES (target,relation,root_id,expected+1,'declaration','SYN-SELF-REPORT','not_applicable',
        'not_applicable','worker');
    INSERT INTO atlas.evidence_assertions
        (case_id,scope,id,revision,source_id,source_revision,polarity,
         start_min,start_max,end_min,end_max,observed_on,observed_state,observation_of,
         change_kind,affiliation_start,affiliation_start_max,retired)
    VALUES (target,relation,claim,expected+1,root_id,expected+1,item->>'polarity',
         (item->>'start_min')::date,(item->>'start_max')::date,
         (item->>'end_min')::date,(item->>'end_max')::date,
         observed,CASE WHEN observed IS NULL THEN 'unknown' ELSE 'known' END,act,change,
         (item->>'affiliation_start')::date,
         coalesce(item->>'affiliation_start_max',item->>'affiliation_start')::date,
         change='retirement');
    INSERT INTO atlas.audit_events(request_id,actor_id,actor_role,action,outcome,target_type,target_id)
    VALUES (request,actor,'worker','case.update','success','case',target);
    RETURN true;
EXCEPTION WHEN integrity_constraint_violation OR data_exception THEN
    RETURN false;
END $$;

CREATE OR REPLACE FUNCTION atlas.evidence_approve(target uuid, item jsonb, deadline timestamptz,
    expected_installation uuid, expected_epoch uuid, expected_sequence integer, expected_digest text)
RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    permission uuid := gen_random_uuid();
    relation text := item->>'scope';
    field text;
BEGIN
    IF session_user<>'themis_evidence_approver' OR current_database() NOT IN ('themis_dev','themis_demo')
       OR jsonb_typeof(item) IS DISTINCT FROM 'object'
       OR item->>'action' IS NULL OR item->>'action' NOT IN ('document','check','link')
       OR deadline IS NULL OR NOT isfinite(deadline) OR deadline<=clock_timestamp()
    THEN RETURN NULL; END IF;
    IF item - (CASE item->>'action'
        WHEN 'link' THEN ARRAY['action','scope','period','revision']
        WHEN 'document' THEN ARRAY['action','scope','source','claim','revision','change',
            'polarity','start_min','start_max','end_min','end_max','observed_on',
            'affiliation_start','affiliation_start_max','retired','validity_start',
            'validity_end','validity_not_applicable']
        ELSE ARRAY['action','scope','source','source_revision','claim','revision','check',
            'check_revision','mask_start','mask_end','scope_start_min','scope_start_max',
            'scope_end_min','scope_end_max','result','expires_at','checked_at','predecessors']
    END) <> '{}'::jsonb THEN RETURN NULL; END IF;
    -- Validate every stored value, including fields in a plan that never executes.
    IF EXISTS (
        SELECT 1 FROM jsonb_each_text(item) AS f(key,value)
        WHERE CASE
            WHEN key IN ('scope','action','predecessors') THEN false
            WHEN key IN ('period','source','claim','check') THEN
                value IS NULL OR value !~ '^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$'
            WHEN key IN ('revision','source_revision','check_revision') THEN
                value IS NULL OR value !~ '^[1-9][0-9]{0,8}$'
            WHEN key='polarity' THEN value IS NULL OR
                value NOT IN ('affiliation_present','affiliation_absent','inconclusive')
            WHEN key='result' THEN value IS NULL OR
                value NOT IN ('pending','fit','not_fit','inconclusive','revoked')
            WHEN key='change' THEN value IS NULL OR
                value NOT IN ('initial','transcription','new_observation','retirement')
            WHEN key IN ('retired','validity_not_applicable') THEN
                value IS NULL OR value NOT IN ('true','false')
            WHEN key IN ('expires_at','checked_at') THEN value IS NOT NULL AND
                value !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?(Z|[+]00:00)$'
            ELSE value IS NOT NULL AND value !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
        END
    ) THEN RETURN NULL; END IF;
    -- Every date must be a real day inside the common synthetic domain.
    FOR field IN SELECT key FROM jsonb_each_text(item) AS f(key,value)
        WHERE value ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
    LOOP
        PERFORM (item->>field)::atlas.evidence_date;
    END LOOP;
    IF item ? 'predecessors' THEN
        IF jsonb_typeof(item->'predecessors') IS DISTINCT FROM 'array' THEN RETURN NULL; END IF;
        IF EXISTS (
            SELECT 1 FROM jsonb_array_elements(item->'predecessors') p
            WHERE p::text !~ '^\["[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", [1-9][0-9]{0,8}\]$'
        ) THEN RETURN NULL; END IF;
        -- A predecessor list is a set; the wire order carries no authority.
        item := jsonb_set(item,'{predecessors}', (
            SELECT coalesce(jsonb_agg(p ORDER BY (p->>0)::uuid,(p->>1)::integer),'[]'::jsonb)
            FROM (SELECT DISTINCT value AS p FROM jsonb_array_elements(item->'predecessors')) ids
        ));
    END IF;
    IF NOT EXISTS (SELECT 1 FROM atlas.lifecycle_checkpoint WHERE singleton AND
        (identity,epoch,sequence,digest)=
            (expected_installation,expected_epoch,expected_sequence,expected_digest))
    THEN RETURN NULL; END IF;
    -- An acquired scope remains usable; a new scope requires the current catalog employer.
    PERFORM c.id FROM atlas.casework_cases c
        JOIN atlas.identity_users u ON u.id=c.owner_id AND u.status='active'
        WHERE c.id=target AND c.deleted_at IS NULL AND c.dataset_kind='synthetic'
          AND (EXISTS (SELECT 1 FROM atlas.evidence_scopes s WHERE s.case_id=c.id AND s.scope=relation)
               OR EXISTS (SELECT 1 FROM atlas.directory_companies d
                   JOIN atlas.evidence_catalog k ON k.employer=d.tax_id AND k.scope=relation
                   WHERE d.id=c.company_id))
        FOR UPDATE OF c;
    IF NOT FOUND THEN RETURN NULL; END IF;
    INSERT INTO atlas.evidence_approvals(id,case_id,scope,installation,epoch,profile,version,
        plan,digest,expires_at,expected_checks)
    SELECT permission,target,relation,identity,epoch,current_database(),'1.0.0',
        item,encode(sha256(convert_to(item::text,'UTF8')),'hex'),deadline,
        CASE WHEN item->>'action'='check' THEN (
            SELECT count(*) FROM atlas.evidence_checks WHERE case_id=target AND scope=relation
              AND assertion_id=(item->>'claim')::uuid AND assertion_revision=(item->>'revision')::int
        ) END
    FROM atlas.lifecycle_checkpoint WHERE singleton;
    IF NOT FOUND THEN RETURN NULL; END IF;
    INSERT INTO atlas.audit_events(request_id,actor_role,action,outcome,target_type,target_id)
    VALUES (permission,session_user,'case.update','success','case',target);
    RETURN permission;
EXCEPTION WHEN integrity_constraint_violation OR data_exception THEN
    RETURN NULL;
END $$;

CREATE OR REPLACE FUNCTION atlas.evidence_execute(permission uuid, expected_installation uuid,
    expected_epoch uuid, expected_sequence integer, expected_digest text)
RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    grant_row atlas.evidence_approvals%ROWTYPE;
    item jsonb;
    target uuid;
    relation text;
    claim uuid;
    rev integer;
    action text;
    change text;
    issued date;
    catalog_digest text;
    catalog_validity text;
    source uuid;
    prior atlas.evidence_assertions%ROWTYPE;
    prior_source atlas.evidence_sources%ROWTYPE;
    observed date;
    act integer;
    validity_state text;
    validity daterange;
    check_id uuid;
    check_rev integer;
    checked timestamptz;
    mask daterange;
    possible daterange;
    certain daterange;
    prior_heads jsonb;
    predecessor jsonb;
    day date;
    low date;
    high date;
    start_high date;
    end_low date;
    result text;
BEGIN
    IF session_user<>'themis_evidence_operator' THEN RETURN 'denied'; END IF;
    BEGIN
        SELECT * INTO STRICT grant_row FROM atlas.evidence_approvals
            WHERE id=permission FOR UPDATE;
        target := grant_row.case_id;
        relation := grant_row.scope;
        PERFORM c.id FROM atlas.casework_cases c
            JOIN atlas.identity_users u ON u.id=c.owner_id AND u.status='active'
            WHERE c.id=target AND c.deleted_at IS NULL AND c.dataset_kind='synthetic'
            FOR UPDATE OF c;
        IF NOT FOUND OR grant_row.revoked_at IS NOT NULL
           OR grant_row.expires_at<=clock_timestamp()
           OR grant_row.profile<>current_database() OR grant_row.executor<>session_user
           OR NOT EXISTS (SELECT 1 FROM atlas.lifecycle_checkpoint
               WHERE singleton AND identity=grant_row.installation AND epoch=grant_row.epoch
               AND (identity,epoch,sequence,digest)=
                   (expected_installation,expected_epoch,expected_sequence,expected_digest))
        THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
        IF grant_row.applied_at IS NOT NULL THEN RETURN 'already_applied'; END IF;
        IF NOT atlas.evidence_scope(target,relation) THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;

        item := grant_row.plan;
        action := item->>'action';
        IF action='link' THEN
            -- M-03: attribution comes from the employer in effect when that exact period
            -- revision was recorded, matched against the scope's fixed employer. Unknown
            -- history (before 0011) stays unattributed.
            INSERT INTO atlas.evidence_work_links(case_id,scope,period_id,revision)
            SELECT target,relation,p.id,p.revision FROM atlas.casework_work_periods p
            JOIN atlas.evidence_scopes s ON s.case_id=p.case_id AND s.scope=relation
            WHERE p.case_id=target AND p.id=(item->>'period')::uuid
              AND p.revision=(item->>'revision')::integer AND NOT p.removed
              AND atlas.employer_at(p.case_id,p.recorded_at)=s.company_id
              AND NOT EXISTS (SELECT 1 FROM atlas.evidence_work_links old
                  WHERE old.case_id=p.case_id AND old.period_id=p.id AND old.scope<>relation)
              AND NOT EXISTS (SELECT 1 FROM atlas.casework_work_periods newer
                  WHERE newer.case_id=p.case_id AND newer.id=p.id AND newer.revision>p.revision);
            IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
        ELSIF action='document' THEN
            source := (item->>'source')::uuid;
            claim := (item->>'claim')::uuid;
            rev := (item->>'revision')::integer;
            change := coalesce(item->>'change','initial');
            observed := (item->>'observed_on')::date;
            SELECT issued_on,manifest_digest,validity_rule INTO STRICT issued,catalog_digest,
                catalog_validity FROM atlas.evidence_catalog WHERE scope=relation;
            IF (rev=1)<>(change='initial')
               OR (change='retirement')<>coalesce((item->>'retired')::boolean,false)
               OR (item ? 'validity_start')<>(item ? 'validity_end')
            THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
            IF rev>1 THEN
                SELECT a.* INTO STRICT prior FROM atlas.evidence_assertions a
                JOIN atlas.evidence_sources s ON
                    (s.case_id,s.scope,s.id,s.revision)=
                    (a.case_id,a.scope,a.source_id,a.source_revision)
                WHERE a.case_id=target AND a.scope=relation AND a.id=claim
                  AND a.revision=rev-1 AND NOT a.retired AND s.id=source
                  AND s.kind='simulated_document';
                SELECT * INTO STRICT prior_source FROM atlas.evidence_sources
                    WHERE case_id=target AND scope=relation AND id=source AND revision=rev-1;
                IF change IN ('transcription','retirement') THEN
                    act := coalesce(prior.observation_of,prior.revision);
                    IF observed IS NOT NULL AND observed IS DISTINCT FROM prior.observed_on
                    THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
                    observed := prior.observed_on;
                END IF;
            END IF;
            IF coalesce((item->>'validity_not_applicable')::boolean,false) THEN
                IF catalog_validity<>'not_applicable' OR item ? 'validity_start'
                THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
                validity_state := 'not_applicable';
            ELSIF item ? 'validity_start' THEN
                validity_state := 'known';
                validity := daterange((item->>'validity_start')::date,
                                      (item->>'validity_end')::date,'[]');
            ELSE
                validity_state := 'unknown';
            END IF;
            INSERT INTO atlas.evidence_sources(case_id,scope,id,revision,kind,origin,root,
                issued_on,digest,issued_state,validity_state,validity,emission_of,recorded_by,
                approval_id)
            VALUES (target,relation,source,rev,'simulated_document','SYN-AFFILIATION',relation,
                issued,catalog_digest,'known',validity_state,validity,
                CASE WHEN rev>1 THEN coalesce(prior_source.emission_of,rev-1) END,
                'evidence_operator',permission);
            INSERT INTO atlas.evidence_assertions(case_id,scope,id,revision,source_id,
                source_revision,polarity,start_min,start_max,end_min,end_max,observed_on,
                observed_state,observation_of,change_kind,affiliation_start,
                affiliation_start_max,retired)
            VALUES (target,relation,claim,rev,source,rev,item->>'polarity',
                (item->>'start_min')::date,(item->>'start_max')::date,
                (item->>'end_min')::date,(item->>'end_max')::date,
                observed,CASE WHEN observed IS NULL THEN 'unknown' ELSE 'known' END,act,change,
                (item->>'affiliation_start')::date,
                coalesce(item->>'affiliation_start_max',item->>'affiliation_start')::date,
                change='retirement');
        ELSIF action='check' THEN
            claim := (item->>'claim')::uuid;
            rev := (item->>'revision')::integer;
            check_id := (item->>'check')::uuid;
            check_rev := (item->>'check_revision')::integer;
            checked := coalesce((item->>'checked_at')::timestamptz,clock_timestamp());
            mask := daterange((item->>'mask_start')::date,(item->>'mask_end')::date,'[]');
            SELECT a.start_min,a.end_max INTO STRICT low,high
            FROM atlas.evidence_assertions a JOIN atlas.evidence_sources s ON
                (s.case_id,s.scope,s.id,s.revision)=(a.case_id,a.scope,a.source_id,a.source_revision)
            WHERE a.case_id=target AND a.scope=relation AND a.id=claim AND a.revision=rev
              AND a.source_id=(item->>'source')::uuid
              AND a.source_revision=(item->>'source_revision')::integer
              AND NOT a.retired AND s.kind='simulated_document'
              AND NOT EXISTS (SELECT 1 FROM atlas.evidence_assertions later
                  WHERE later.case_id=target AND later.scope=relation
                    AND later.id=claim AND later.revision>rev);
            IF low IS NULL OR high IS NULL OR isempty(mask) OR lower_inf(mask) OR upper_inf(mask)
                OR NOT mask <@ daterange(low,high,'[]')
                OR NOT mask <@ daterange('2024-01-01','2026-01-01')
                OR checked>clock_timestamp()
            THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
            IF grant_row.expected_checks IS DISTINCT FROM (
                SELECT count(*) FROM atlas.evidence_checks WHERE case_id=target AND scope=relation
                  AND assertion_id=claim AND assertion_revision=rev
            ) THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;

            predecessor := coalesce(item->'predecessors','[]'::jsonb);
            FOR day IN SELECT lower(mask)+n FROM generate_series(0,upper(mask)-lower(mask)-1) n
            LOOP
                SELECT coalesce(jsonb_agg(jsonb_build_array(h.id,h.revision)
                    ORDER BY h.id,h.revision),'[]'::jsonb) INTO prior_heads
                FROM atlas.evidence_heads(target,relation,claim,rev,day,clock_timestamp()) h;
                IF prior_heads<>predecessor THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
            END LOOP;
            IF ((item->>'result'='revoked' OR check_rev>1) AND predecessor='[]'::jsonb)
               OR (check_rev>1 AND NOT predecessor @>
                    jsonb_build_array(jsonb_build_array(check_id,check_rev-1)))
            THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
            low := (item->>'scope_start_min')::date;
            high := (item->>'scope_end_max')::date;
            start_high := (item->>'scope_start_max')::date;
            end_low := (item->>'scope_end_min')::date;
            IF num_nonnulls(low,high,start_high,end_low) NOT IN (0,4)
               OR low>start_high OR end_low>high OR low>high
            THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
            IF low IS NOT NULL THEN
                possible := daterange(low,high,'[]');
                IF least(start_high,high)<=greatest(low,end_low) THEN
                    certain := daterange(least(start_high,high),greatest(low,end_low),'[]');
                END IF;
            END IF;
            INSERT INTO atlas.evidence_checks(case_id,scope,assertion_id,assertion_revision,
                id,revision,result,mask,start_min,start_max,end_min,end_max,possible,certain,
                expires_at,checked_at,approval_id)
            VALUES (target,relation,claim,rev,check_id,check_rev,item->>'result',
                mask,low,start_high,end_low,high,possible,certain,
                (item->>'expires_at')::timestamptz,checked,permission);
            INSERT INTO atlas.evidence_check_edges
                (case_id,scope,assertion_id,assertion_revision,
                 successor,successor_revision,predecessor,predecessor_revision)
            SELECT target,relation,claim,rev,check_id,check_rev,
                (p->>0)::uuid,(p->>1)::integer FROM jsonb_array_elements(predecessor) p;
        ELSE
            RAISE EXCEPTION USING ERRCODE='P0002';
        END IF;
        IF grant_row.expires_at<=clock_timestamp() THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
        UPDATE atlas.evidence_approvals SET applied_at=clock_timestamp() WHERE id=permission;
        result := 'applied';
    EXCEPTION WHEN no_data_found OR integrity_constraint_violation OR data_exception THEN
        result := 'denied';
    END;
    INSERT INTO atlas.audit_events(request_id,actor_role,action,outcome,target_type,target_id)
    VALUES (permission,session_user,'case.update',
        CASE WHEN result='applied' THEN 'success' ELSE 'denied' END,'case',
        CASE WHEN result='applied' THEN target END);
    RETURN result;
END $$;

REVOKE ALL ON FUNCTION atlas.record_employer(), atlas.employer_at(uuid,timestamptz),
    atlas.evidence_declare(uuid,jsonb,uuid,uuid,uuid,integer,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION atlas.evidence_declare(uuid,jsonb,uuid,uuid,uuid,integer,text)
    TO themis_app;

-- M-01 / A-02 / B-05 ---------------------------------------------------------------------------
-- Registry writes require the dedicated login themis_rules (provisioned and granted separately
-- with infra/postgres/rules-role-grants.sql) plus a live human session of the required role.
-- The application role keeps read access only.
REVOKE EXECUTE ON FUNCTION atlas.rule_register(bytea,bytea),
    atlas.rule_change(bytea,uuid,text,bytea) FROM themis_app;

CREATE OR REPLACE FUNCTION atlas.rule_register(session_digest bytea, payload bytea) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    actor uuid;
    object_id uuid;
    data jsonb;
    target text := 'rule';
    rule_number bigint;
    policy uuid;
    validity daterange;
BEGIN
    PERFORM 1 FROM atlas.rule_registry WHERE singleton FOR UPDATE;
    IF session_user='themis_rules' THEN
        actor := atlas.rule_actor(session_digest,'rules_admin');
    END IF;
    IF actor IS NOT NULL AND octet_length(payload)<=16384 THEN
        BEGIN
            data := convert_from(payload,'UTF8')::jsonb;
            validity := daterange((data->>'valid_from')::date,(data->>'valid_to')::date);
            IF data->>'scope' IS DISTINCT FROM 'synthetic' OR data->>'format' IS DISTINCT FROM '1'
            THEN RAISE EXCEPTION USING ERRCODE='22023'; END IF;
            IF data->>'kind'='policy' THEN
                target := 'policy';
                INSERT INTO atlas.evidence_policy_versions(code,version,validity,manifest)
                VALUES(data->>'code',data->>'version',validity,payload) RETURNING id INTO object_id;
            -- New executable versions (including future AFF-001) must name packaged logic.
            ELSIF data->>'kind'='rule' AND data->>'code' ~ '^(AFF-001|SYN-[A-Z0-9-]{1,32})$'
                AND data#>>'{logic,ref}' IS NOT NULL THEN
                SELECT id INTO STRICT policy FROM atlas.evidence_policy_versions
                    WHERE code=data#>>'{policy,code}' AND version=data#>>'{policy,version}'
                    AND encode(manifest_sha256,'hex')=data#>>'{policy,sha256}';
                INSERT INTO atlas.legal_rules(code,dimension,title,purpose)
                VALUES(data->>'code',data->>'dimension',data->>'code','Verificación sintética')
                ON CONFLICT(code) DO NOTHING;
                SELECT id INTO STRICT rule_number FROM atlas.legal_rules
                    WHERE code=data->>'code' AND dimension=data->>'dimension';
                INSERT INTO atlas.legal_rule_versions(
                    rule_id,version,jurisdiction,maturity,validity,policy_id,logic_ref,logic_sha256,manifest
                ) VALUES(rule_number,data->>'version',data->>'jurisdiction',data->>'maturity',validity,
                    policy,data#>>'{logic,ref}',decode(data#>>'{logic,sha256}','hex'),payload)
                RETURNING id INTO object_id;
            END IF;
        EXCEPTION WHEN no_data_found OR data_exception OR integrity_constraint_violation THEN
            object_id := NULL;
        END;
    END IF;
    IF object_id IS NOT NULL THEN UPDATE atlas.rule_registry SET generation=generation+1; END IF;
    INSERT INTO atlas.audit_events(request_id,actor_id,actor_role,action,target_type,target_id,outcome)
    VALUES(gen_random_uuid(),actor,'rules_admin','rule.register',target,object_id,
        CASE WHEN object_id IS NULL THEN 'denied' ELSE 'success' END);
    RETURN object_id;
END $$;

CREATE OR REPLACE FUNCTION atlas.rule_change(session_digest bytea, object_id uuid, action text,
    expected bytea)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    role_name text := CASE WHEN action='review' THEN 'legal_reviewer' ELSE 'rules_admin' END;
    actor uuid;
    rule_row atlas.legal_rule_versions%ROWTYPE;
    policy_row atlas.evidence_policy_versions%ROWTYPE;
    target text := 'rule';
    changed boolean := false;
BEGIN
    IF action IS NULL OR action NOT IN ('review','activate','retire') THEN RETURN false; END IF;
    PERFORM 1 FROM atlas.rule_registry WHERE singleton FOR UPDATE;
    IF session_user='themis_rules' THEN
        actor := atlas.rule_actor(session_digest,role_name);
    END IF;
    IF actor IS NOT NULL THEN
        BEGIN
            SELECT * INTO rule_row FROM atlas.legal_rule_versions WHERE id=object_id;
            IF FOUND AND rule_row.manifest_sha256=expected THEN
                IF action='review' AND rule_row.lifecycle='draft' AND rule_row.logic_sha256 IS NOT NULL THEN
                    INSERT INTO atlas.rule_reviews(rule_version_id,reviewer_id,manifest_sha256)
                    VALUES(object_id,actor,expected);
                    UPDATE atlas.legal_rule_versions SET lifecycle='reviewed' WHERE id=object_id;
                    changed := true;
                ELSIF action='activate' AND rule_row.lifecycle IN ('draft','reviewed')
                    AND rule_row.logic_sha256 IS NOT NULL
                    -- AFF-001 activation stays locked until DIK-09 is expressly authorized.
                    AND NOT EXISTS (SELECT 1 FROM atlas.legal_rules r
                        WHERE r.id=rule_row.rule_id AND r.code='AFF-001')
                    AND NOT EXISTS (SELECT 1 FROM atlas.rule_reviews r
                        WHERE r.rule_version_id=object_id AND r.reviewer_id=actor)
                    AND EXISTS (SELECT 1 FROM atlas.evidence_policy_versions p
                        WHERE p.id=rule_row.policy_id AND p.lifecycle='active'
                        AND rule_row.validity <@ p.validity)
                THEN
                    UPDATE atlas.legal_rule_versions SET lifecycle='active',
                        activated_by=actor,activated_at=clock_timestamp() WHERE id=object_id;
                    changed := true;
                ELSIF action='retire' AND rule_row.lifecycle='active' THEN
                    UPDATE atlas.legal_rule_versions SET lifecycle='retired' WHERE id=object_id;
                    changed := true;
                END IF;
            ELSIF rule_row.id IS NULL AND action<>'review' THEN
                target := 'policy';
                SELECT * INTO policy_row FROM atlas.evidence_policy_versions WHERE id=object_id;
                IF FOUND AND policy_row.manifest_sha256=expected THEN
                    IF action='activate' AND policy_row.lifecycle='draft' THEN
                        UPDATE atlas.evidence_policy_versions SET lifecycle='active',
                            activated_by=actor,activated_at=clock_timestamp() WHERE id=object_id;
                        changed := true;
                    ELSIF action='retire' AND policy_row.lifecycle='active'
                        AND NOT EXISTS (SELECT 1 FROM atlas.legal_rule_versions
                            WHERE policy_id=object_id AND lifecycle='active')
                    THEN
                        UPDATE atlas.evidence_policy_versions SET lifecycle='retired' WHERE id=object_id;
                        changed := true;
                    END IF;
                END IF;
            END IF;
        EXCEPTION WHEN integrity_constraint_violation THEN
            changed := false;
        END;
    END IF;
    IF changed THEN UPDATE atlas.rule_registry SET generation=generation+1; END IF;
    INSERT INTO atlas.audit_events(request_id,actor_id,actor_role,action,target_type,target_id,outcome)
    VALUES(gen_random_uuid(),actor,role_name,'rule.'||action,target,
        CASE WHEN changed THEN object_id END,CASE WHEN changed THEN 'success' ELSE 'denied' END);
    RETURN changed;
END $$;

-- B-05: only forward lifecycle transitions; registry rows are never deleted.
CREATE OR REPLACE FUNCTION atlas.guard_rule_version() RETURNS trigger LANGUAGE plpgsql
SET search_path TO pg_catalog AS $$
BEGIN
    IF TG_OP='DELETE' THEN
        RAISE EXCEPTION 'Rule registry rows are append-only' USING ERRCODE='23514';
    END IF;
    IF (to_jsonb(NEW) - ARRAY['lifecycle','activated_by','activated_at','manifest_sha256','check_key'])
        IS DISTINCT FROM
        (to_jsonb(OLD) - ARRAY['lifecycle','activated_by','activated_at','manifest_sha256','check_key'])
    THEN RAISE EXCEPTION 'Rule and policy versions are immutable' USING ERRCODE='23514'; END IF;
    IF NEW.lifecycle IS DISTINCT FROM OLD.lifecycle
       AND (OLD.lifecycle,NEW.lifecycle) NOT IN
           (('draft','reviewed'),('draft','active'),('reviewed','active'),('active','retired'))
    THEN RAISE EXCEPTION 'Invalid rule lifecycle transition' USING ERRCODE='23514'; END IF;
    IF NEW.lifecycle IS NOT DISTINCT FROM OLD.lifecycle
       AND (NEW.activated_by,NEW.activated_at) IS DISTINCT FROM (OLD.activated_by,OLD.activated_at)
    THEN RAISE EXCEPTION 'Activation metadata is immutable' USING ERRCODE='23514'; END IF;
    RETURN NEW;
END $$;
CREATE FUNCTION atlas.reject_rule_mutation() RETURNS trigger LANGUAGE plpgsql
SET search_path TO pg_catalog AS $$
BEGIN
    RAISE EXCEPTION 'Rule registry rows are append-only' USING ERRCODE='23514';
END $$;
CREATE TRIGGER rule_version_append_only BEFORE DELETE ON atlas.legal_rule_versions
    FOR EACH ROW EXECUTE FUNCTION atlas.guard_rule_version();
CREATE TRIGGER policy_version_append_only BEFORE DELETE ON atlas.evidence_policy_versions
    FOR EACH ROW EXECUTE FUNCTION atlas.guard_rule_version();
CREATE TRIGGER rule_reviews_append_only BEFORE UPDATE OR DELETE ON atlas.rule_reviews
    FOR EACH ROW EXECUTE FUNCTION atlas.reject_rule_mutation();
CREATE TRIGGER legal_rules_append_only BEFORE UPDATE OR DELETE ON atlas.legal_rules
    FOR EACH ROW EXECUTE FUNCTION atlas.reject_rule_mutation();
