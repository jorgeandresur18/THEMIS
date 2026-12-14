CREATE DOMAIN atlas.evidence_date AS date CHECK (
    VALUE BETWEEN DATE '2025-01-01' AND DATE '2025-01-31'
);
CREATE TABLE atlas.evidence_catalog (
    scope text PRIMARY KEY,
    employer text NOT NULL REFERENCES atlas.directory_companies(tax_id),
    subject text NOT NULL CHECK (subject LIKE 'SYN-%'),
    version text NOT NULL CHECK (version='1.0.0'),
    issued_on atlas.evidence_date NOT NULL CHECK (issued_on=DATE '2025-01-30'),
    manifest_digest text GENERATED ALWAYS AS (
        encode(sha256(('SYN-AFFILIATION|' || scope || '|' || employer || '|' ||
                       subject || '|' || version || '|2025-01-30')::bytea), 'hex')
    ) STORED,
    UNIQUE (scope,version)
);
INSERT INTO atlas.evidence_catalog(scope,employer,subject,version,issued_on) VALUES
    ('SYN-REL-A','SYN0000000001','SYN-SUBJECT-01','1.0.0','2025-01-30'),
    ('SYN-REL-B','SYN0000000001','SYN-SUBJECT-01','1.0.0','2025-01-30'),
    ('SYN-REL-C','SYN0000000002','SYN-SUBJECT-01','1.0.0','2025-01-30');

CREATE TABLE atlas.evidence_scopes (
    case_id uuid NOT NULL REFERENCES atlas.casework_cases ON DELETE CASCADE,
    scope text NOT NULL REFERENCES atlas.evidence_catalog,
    company_id uuid NOT NULL REFERENCES atlas.directory_companies(id),
    PRIMARY KEY (case_id,scope)
);
CREATE TABLE atlas.evidence_work_links (
    case_id uuid NOT NULL,
    scope text NOT NULL,
    period_id uuid NOT NULL,
    revision integer NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (case_id,period_id,revision),
    FOREIGN KEY (case_id,scope) REFERENCES atlas.evidence_scopes ON DELETE CASCADE,
    FOREIGN KEY (case_id,period_id,revision)
        REFERENCES atlas.casework_work_periods ON DELETE CASCADE
);
CREATE TABLE atlas.evidence_sources (
    case_id uuid NOT NULL,
    scope text NOT NULL,
    id uuid NOT NULL,
    revision integer NOT NULL CHECK (revision>0),
    kind text NOT NULL CHECK (kind IN ('declaration','simulated_document')),
    catalog_version text NOT NULL DEFAULT '1.0.0',
    origin text NOT NULL CHECK (origin IN ('SYN-SELF-REPORT','SYN-AFFILIATION')),
    root text,
    issued_on atlas.evidence_date,
    digest text CHECK (digest ~ '^[0-9a-f]{64}$'),
    previous integer GENERATED ALWAYS AS (NULLIF(revision-1,0)) STORED,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (case_id,scope,id,revision),
    UNIQUE (id,revision),
    FOREIGN KEY (case_id,scope) REFERENCES atlas.evidence_scopes ON DELETE CASCADE,
    FOREIGN KEY (scope,catalog_version) REFERENCES atlas.evidence_catalog(scope,version),
    FOREIGN KEY (case_id,scope,id,previous)
        REFERENCES atlas.evidence_sources ON DELETE CASCADE,
    CHECK (
        (kind='declaration' AND origin='SYN-SELF-REPORT'
         AND root IS NULL AND issued_on IS NULL AND digest IS NULL)
        OR (kind='simulated_document' AND origin='SYN-AFFILIATION'
            AND root IS NOT NULL AND root=scope AND issued_on IS NOT NULL AND digest IS NOT NULL)
    )
);
CREATE TABLE atlas.evidence_assertions (
    case_id uuid NOT NULL,
    scope text NOT NULL,
    id uuid NOT NULL,
    revision integer NOT NULL CHECK (revision>0),
    source_id uuid NOT NULL,
    source_revision integer NOT NULL,
    polarity text NOT NULL CHECK (
        polarity IN ('affiliation_present','affiliation_absent','inconclusive')
    ),
    start_min atlas.evidence_date,
    start_max atlas.evidence_date,
    end_min atlas.evidence_date,
    end_max atlas.evidence_date,
    observed_on atlas.evidence_date,
    affiliation_start atlas.evidence_date,
    affiliation_start_max atlas.evidence_date,
    retired boolean NOT NULL DEFAULT false,
    previous integer GENERATED ALWAYS AS (NULLIF(revision-1,0)) STORED,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (case_id,scope,id,revision),
    UNIQUE (id,revision),
    FOREIGN KEY (case_id,scope,source_id,source_revision)
        REFERENCES atlas.evidence_sources ON DELETE CASCADE,
    FOREIGN KEY (case_id,scope,id,previous)
        REFERENCES atlas.evidence_assertions ON DELETE CASCADE,
    CHECK ((start_min IS NULL)=(start_max IS NULL) AND start_min<=start_max),
    CHECK ((end_min IS NULL)=(end_max IS NULL) AND end_min<=end_max),
    CHECK (start_min<=end_max),
    CHECK ((affiliation_start IS NULL)=(affiliation_start_max IS NULL)),
    CHECK (affiliation_start IS NULL OR (
        polarity='affiliation_present' AND affiliation_start<=affiliation_start_max
    ))
);
CREATE TABLE atlas.evidence_checks (
    case_id uuid NOT NULL,
    scope text NOT NULL,
    assertion_id uuid NOT NULL,
    assertion_revision integer NOT NULL,
    id uuid NOT NULL,
    revision integer NOT NULL CHECK (revision>0),
    policy text NOT NULL DEFAULT 'SYN-AFFILIATION-1.0.0' CHECK (policy='SYN-AFFILIATION-1.0.0'),
    procedure text NOT NULL DEFAULT 'SYN-MANIFEST' CHECK (procedure='SYN-MANIFEST'),
    purpose text NOT NULL DEFAULT 'affiliation_support' CHECK (purpose='affiliation_support'),
    result text NOT NULL CHECK (result IN ('pending','fit','not_fit','inconclusive','revoked')),
    author name NOT NULL DEFAULT session_user,
    mask daterange NOT NULL,
    start_min atlas.evidence_date,
    start_max atlas.evidence_date,
    end_min atlas.evidence_date,
    end_max atlas.evidence_date,
    possible daterange,
    certain daterange,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at timestamptz,
    PRIMARY KEY (case_id,scope,assertion_id,assertion_revision,id,revision),
    UNIQUE (id,revision),
    FOREIGN KEY (case_id,scope,assertion_id,assertion_revision)
        REFERENCES atlas.evidence_assertions ON DELETE CASCADE,
    CHECK (NOT isempty(mask) AND mask <@ daterange('2025-01-01','2025-02-01')),
    CHECK (num_nonnulls(start_min,start_max,end_min,end_max) IN (0,4)),
    CHECK (start_min<=start_max AND end_min<=end_max AND start_min<=end_max),
    CHECK (possible IS NULL OR (NOT isempty(possible) AND possible <@ mask)),
    CHECK (certain IS NULL OR (possible IS NOT NULL AND NOT isempty(certain) AND certain <@ possible)),
    CHECK (result<>'fit' OR possible IS NOT NULL),
    CHECK (expires_at>recorded_at)
);
CREATE TABLE atlas.evidence_check_edges (
    case_id uuid NOT NULL,
    scope text NOT NULL,
    assertion_id uuid NOT NULL,
    assertion_revision integer NOT NULL,
    successor uuid NOT NULL,
    successor_revision integer NOT NULL,
    predecessor uuid NOT NULL,
    predecessor_revision integer NOT NULL,
    PRIMARY KEY (case_id,scope,assertion_id,assertion_revision,
                 successor,successor_revision,predecessor,predecessor_revision),
    FOREIGN KEY (case_id,scope,assertion_id,assertion_revision,successor,successor_revision)
        REFERENCES atlas.evidence_checks ON DELETE CASCADE,
    FOREIGN KEY (case_id,scope,assertion_id,assertion_revision,predecessor,predecessor_revision)
        REFERENCES atlas.evidence_checks ON DELETE CASCADE,
    CHECK ((successor,successor_revision)<>(predecessor,predecessor_revision))
);
CREATE INDEX evidence_check_predecessor ON atlas.evidence_check_edges
    (case_id,scope,assertion_id,assertion_revision,predecessor,predecessor_revision);
CREATE TABLE atlas.evidence_approvals (
    id uuid PRIMARY KEY,
    case_id uuid NOT NULL REFERENCES atlas.casework_cases ON DELETE CASCADE,
    scope text NOT NULL REFERENCES atlas.evidence_catalog,
    installation uuid NOT NULL,
    epoch uuid NOT NULL,
    profile text NOT NULL CHECK (profile IN ('themis_dev','themis_demo')),
    version text NOT NULL CHECK (version='1.0.0'),
    plan jsonb NOT NULL,
    digest text NOT NULL,
    expected_checks bigint,
    approver name NOT NULL DEFAULT session_user,
    executor name NOT NULL DEFAULT 'themis_evidence_operator',
    starts_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz,
    applied_at timestamptz,
    CHECK (expires_at>starts_at),
    CHECK (digest=encode(sha256(convert_to(plan::text,'UTF8')),'hex'))
);
CREATE INDEX evidence_approval_case ON atlas.evidence_approvals(case_id);

-- Only a synthetic case that currently names this employer can acquire the scope.
-- An acquired scope is never rebound to the case's current employer.
CREATE FUNCTION atlas.evidence_scope(target uuid, relation text) RETURNS boolean
LANGUAGE plpgsql SET search_path TO pg_catalog AS $$
BEGIN
    INSERT INTO atlas.evidence_scopes(case_id,scope,company_id)
    SELECT c.id,k.scope,c.company_id
    FROM atlas.casework_cases c JOIN atlas.directory_companies d ON d.id=c.company_id
    JOIN atlas.evidence_catalog k ON k.employer=d.tax_id
    WHERE c.id=target AND c.deleted_at IS NULL AND c.dataset_kind='synthetic'
      AND k.scope=relation
    ON CONFLICT (case_id,scope) DO NOTHING;
    RETURN EXISTS (SELECT 1 FROM atlas.evidence_scopes s
        JOIN atlas.casework_cases c ON c.id=s.case_id AND c.company_id=s.company_id
        WHERE s.case_id=target AND s.scope=relation AND c.deleted_at IS NULL
          AND c.dataset_kind='synthetic');
END $$;

-- Heads are based on immutable succession edges, independent of expiry/result.
CREATE FUNCTION atlas.evidence_heads(
    target uuid, relation text, claim uuid, rev integer, day date, as_at timestamptz
)
RETURNS SETOF atlas.evidence_checks LANGUAGE sql STABLE SET search_path TO pg_catalog AS $$
    SELECT c.* FROM atlas.evidence_checks c
    WHERE c.case_id=target AND c.scope=relation AND c.assertion_id=claim
      AND c.assertion_revision=rev AND c.mask @> day AND c.recorded_at<=as_at AND NOT EXISTS (
        SELECT 1 FROM atlas.evidence_check_edges e
        JOIN atlas.evidence_checks s ON
            (s.case_id,s.scope,s.assertion_id,s.assertion_revision,s.id,s.revision)=
            (e.case_id,e.scope,e.assertion_id,e.assertion_revision,e.successor,e.successor_revision)
        WHERE (e.case_id,e.scope,e.assertion_id,e.assertion_revision,
               e.predecessor,e.predecessor_revision)=
              (c.case_id,c.scope,c.assertion_id,c.assertion_revision,c.id,c.revision)
          AND s.mask @> day AND s.recorded_at<=as_at
      )
$$;

CREATE FUNCTION atlas.evidence_check_state(
    target uuid, relation text, claim uuid, rev integer, day date, as_at timestamptz
) RETURNS text LANGUAGE sql STABLE SET search_path TO pg_catalog AS $$
    SELECT CASE
        WHEN count(*)=0 THEN 'unchecked'
        WHEN count(*)>1 THEN 'check_conflict'
        WHEN bool_or(expires_at<=as_at) THEN 'check_expired'
        WHEN min(result)='fit' AND bool_or(certain @> day) THEN 'fit'
        WHEN min(result)='fit' AND bool_or(possible @> day) THEN 'fit_possible'
        WHEN min(result)='fit' THEN 'unchecked'
        ELSE min(result)
    END FROM atlas.evidence_heads(target,relation,claim,rev,day,as_at)
$$;

CREATE FUNCTION atlas.evidence_checkpoint(
    installation uuid, expected_epoch uuid, expected_sequence integer, expected_digest text
) RETURNS boolean LANGUAGE sql STABLE SET search_path TO pg_catalog AS $$
    SELECT EXISTS (SELECT 1 FROM atlas.lifecycle_checkpoint WHERE singleton AND
        (identity,epoch,sequence,digest)=
            (installation,expected_epoch,expected_sequence,expected_digest))
$$;

CREATE FUNCTION atlas.evidence_declare(target uuid, item jsonb,
    installation uuid, epoch uuid, sequence integer, digest text) RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    actor uuid;
    relation text := item->>'scope';
    claim uuid := (item->>'claim')::uuid;
    expected integer := (item->>'expected')::integer;
    prior atlas.evidence_assertions%ROWTYPE;
    root_id uuid;
BEGIN
    IF NOT atlas.evidence_checkpoint(installation,epoch,sequence,digest)
    THEN RETURN false; END IF;
    SELECT c.owner_id INTO actor FROM atlas.casework_cases c
    JOIN atlas.identity_users u ON u.id=c.owner_id AND u.status='active'
    JOIN atlas.identity_user_roles r ON r.user_id=u.id AND r.role='worker'
    WHERE c.id=target AND c.owner_id::text=current_setting('app.user_id',true)
      AND c.deleted_at IS NULL AND c.dataset_kind='synthetic' FOR UPDATE OF c;
    IF actor IS NULL OR expected IS NULL OR expected<0 OR claim IS NULL
       OR jsonb_typeof(item) IS DISTINCT FROM 'object' OR
       item - ARRAY['scope','claim','expected','polarity','start_min','start_max','end_min',
                    'end_max','observed_on','affiliation_start','affiliation_start_max','retired']
                    <> '{}'::jsonb
    THEN RETURN false; END IF;
    SELECT a.* INTO prior FROM atlas.evidence_assertions a
    JOIN atlas.evidence_sources s ON
        (s.case_id,s.scope,s.id,s.revision)=(a.case_id,a.scope,a.source_id,a.source_revision)
    WHERE a.case_id=target AND a.scope=relation AND a.id=claim AND s.kind='declaration'
    ORDER BY a.revision DESC LIMIT 1;
    IF coalesce(prior.revision,0)<>expected OR prior.retired
       OR (expected=0 AND coalesce((item->>'retired')::boolean,false))
    THEN RETURN false; END IF;
    IF expected=0 AND NOT atlas.evidence_scope(target,relation) THEN RETURN false; END IF;
    root_id := coalesce(prior.source_id,gen_random_uuid());
    INSERT INTO atlas.evidence_sources(case_id,scope,id,revision,kind,origin)
    VALUES (target,relation,root_id,expected+1,'declaration','SYN-SELF-REPORT');
    INSERT INTO atlas.evidence_assertions
        (case_id,scope,id,revision,source_id,source_revision,polarity,
         start_min,start_max,end_min,end_max,observed_on,affiliation_start,affiliation_start_max,
         retired)
    VALUES (target,relation,claim,expected+1,root_id,expected+1,item->>'polarity',
         (item->>'start_min')::date,(item->>'start_max')::date,
         (item->>'end_min')::date,(item->>'end_max')::date,
         (item->>'observed_on')::date,(item->>'affiliation_start')::date,
         coalesce(item->>'affiliation_start_max',item->>'affiliation_start')::date,
         coalesce((item->>'retired')::boolean,false));
    INSERT INTO atlas.audit_events(request_id,actor_id,actor_role,action,outcome,target_type,target_id)
    VALUES (gen_random_uuid(),actor,'worker','case.update','success','case',target);
    RETURN true;
EXCEPTION WHEN integrity_constraint_violation OR data_exception THEN
    RETURN false;
END $$;

CREATE FUNCTION atlas.evidence_approve(target uuid, item jsonb, deadline timestamptz,
    expected_installation uuid, expected_epoch uuid, expected_sequence integer, expected_digest text)
RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE
    permission uuid := gen_random_uuid();
    relation text := item->>'scope';
BEGIN
    IF session_user<>'themis_evidence_approver' OR current_database() NOT IN ('themis_dev','themis_demo')
       OR jsonb_typeof(item) IS DISTINCT FROM 'object'
       OR item->>'action' IS NULL OR item->>'action' NOT IN ('document','check','link')
       OR deadline IS NULL OR NOT isfinite(deadline) OR deadline<=clock_timestamp()
    THEN RETURN NULL; END IF;
    IF item - (CASE item->>'action'
        WHEN 'link' THEN ARRAY['action','scope','period','revision']
        WHEN 'document' THEN ARRAY['action','scope','source','claim','revision','polarity',
            'start_min','start_max','end_min','end_max','observed_on','affiliation_start',
            'affiliation_start_max','retired']
        ELSE ARRAY['action','scope','source','source_revision','claim','revision','check',
            'check_revision','mask_start','mask_end','scope_start_min','scope_start_max',
            'scope_end_min','scope_end_max','result','expires_at','predecessors']
    END) <> '{}'::jsonb THEN RETURN NULL; END IF;
    -- Validate every stored value, including fields in a plan that never executes.
    IF EXISTS (
        SELECT 1 FROM jsonb_each_text(item) AS field(key,value)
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
            WHEN key='retired' THEN value IS NULL OR value NOT IN ('true','false')
            WHEN key='expires_at' THEN value IS NOT NULL AND
                value !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?(Z|[+]00:00)$'
            ELSE value IS NOT NULL AND value !~ '^2025-01-(0[1-9]|[12][0-9]|3[01])$'
        END
    ) THEN RETURN NULL; END IF;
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
    PERFORM c.id FROM atlas.casework_cases c
        JOIN atlas.identity_users u ON u.id=c.owner_id AND u.status='active'
        JOIN atlas.directory_companies d ON d.id=c.company_id
        JOIN atlas.evidence_catalog k ON k.employer=d.tax_id AND k.scope=relation
        WHERE c.id=target AND c.deleted_at IS NULL AND c.dataset_kind='synthetic' FOR UPDATE OF c;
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

CREATE FUNCTION atlas.evidence_revoke(permission uuid,
    installation uuid, epoch uuid, sequence integer, digest text) RETURNS boolean
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
DECLARE target uuid;
BEGIN
    IF session_user<>'themis_evidence_approver'
       OR NOT atlas.evidence_checkpoint(installation,epoch,sequence,digest)
    THEN RETURN false; END IF;
    UPDATE atlas.evidence_approvals SET revoked_at=clock_timestamp()
    WHERE id=permission AND revoked_at IS NULL
        AND evidence_approvals.installation=evidence_revoke.installation
        AND evidence_approvals.epoch=evidence_revoke.epoch
    RETURNING case_id INTO target;
    IF NOT FOUND THEN RETURN false; END IF;
    INSERT INTO atlas.audit_events(request_id,actor_role,action,outcome,target_type,target_id)
    VALUES (permission,session_user,'case.update','success','case',target);
    RETURN true;
END $$;

CREATE FUNCTION atlas.evidence_execute(permission uuid, expected_installation uuid,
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
    issued date;
    catalog_digest text;
    source uuid;
    check_id uuid;
    check_rev integer;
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
            JOIN atlas.directory_companies d ON d.id=c.company_id
            JOIN atlas.evidence_catalog k ON k.scope=relation AND k.employer=d.tax_id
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
            INSERT INTO atlas.evidence_work_links(case_id,scope,period_id,revision)
            SELECT target,relation,p.id,p.revision FROM atlas.casework_work_periods p
            JOIN atlas.casework_cases c ON c.id=p.case_id
            WHERE p.case_id=target AND p.id=(item->>'period')::uuid
              AND p.revision=(item->>'revision')::integer AND NOT p.removed
              AND p.recorded_at>=c.updated_at
              AND NOT EXISTS (SELECT 1 FROM atlas.evidence_work_links old
                  WHERE old.case_id=p.case_id AND old.period_id=p.id AND old.scope<>relation)
              AND NOT EXISTS (SELECT 1 FROM atlas.casework_work_periods newer
                  WHERE newer.case_id=p.case_id AND newer.id=p.id AND newer.revision>p.revision);
            IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
        ELSIF action='document' THEN
            source := (item->>'source')::uuid;
            claim := (item->>'claim')::uuid;
            rev := (item->>'revision')::integer;
            SELECT issued_on,manifest_digest INTO STRICT issued,catalog_digest
                FROM atlas.evidence_catalog WHERE scope=relation;
            IF rev>1 AND NOT EXISTS (
                SELECT 1 FROM atlas.evidence_assertions a
                JOIN atlas.evidence_sources s ON
                    (s.case_id,s.scope,s.id,s.revision)=
                    (a.case_id,a.scope,a.source_id,a.source_revision)
                WHERE a.case_id=target AND a.scope=relation AND a.id=claim
                  AND a.revision=rev-1 AND NOT a.retired AND s.id=source
                  AND s.kind='simulated_document'
            ) THEN RAISE EXCEPTION USING ERRCODE='P0002'; END IF;
            INSERT INTO atlas.evidence_sources(case_id,scope,id,revision,kind,origin,root,
                issued_on,digest)
            VALUES (target,relation,source,rev,'simulated_document','SYN-AFFILIATION',relation,
                issued,catalog_digest);
            INSERT INTO atlas.evidence_assertions(case_id,scope,id,revision,source_id,
                source_revision,polarity,start_min,start_max,end_min,end_max,observed_on,
                affiliation_start,affiliation_start_max,retired)
            VALUES (target,relation,claim,rev,source,rev,item->>'polarity',
                (item->>'start_min')::date,(item->>'start_max')::date,
                (item->>'end_min')::date,(item->>'end_max')::date,
                (item->>'observed_on')::date,(item->>'affiliation_start')::date,
                coalesce(item->>'affiliation_start_max',item->>'affiliation_start')::date,
                coalesce((item->>'retired')::boolean,false));
        ELSIF action='check' THEN
            claim := (item->>'claim')::uuid;
            rev := (item->>'revision')::integer;
            check_id := (item->>'check')::uuid;
            check_rev := (item->>'check_revision')::integer;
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
                OR NOT mask <@ daterange('2025-01-01','2025-02-01')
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
                id,revision,result,mask,start_min,start_max,end_min,end_max,possible,certain,expires_at)
            VALUES (target,relation,claim,rev,check_id,check_rev,item->>'result',
                mask,low,start_high,end_low,high,possible,certain,(item->>'expires_at')::timestamptz);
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

REVOKE ALL ON FUNCTION atlas.evidence_scope(uuid,text),
    atlas.evidence_heads(uuid,text,uuid,integer,date,timestamptz),
    atlas.evidence_check_state(uuid,text,uuid,integer,date,timestamptz),
    atlas.evidence_checkpoint(uuid,uuid,integer,text),
    atlas.evidence_declare(uuid,jsonb,uuid,uuid,integer,text),
    atlas.evidence_approve(uuid,jsonb,timestamptz,uuid,uuid,integer,text),
    atlas.evidence_revoke(uuid,uuid,uuid,integer,text),atlas.evidence_execute(uuid,uuid,uuid,integer,text)
    FROM PUBLIC;
GRANT EXECUTE ON FUNCTION atlas.evidence_declare(uuid,jsonb,uuid,uuid,integer,text) TO themis_app;
