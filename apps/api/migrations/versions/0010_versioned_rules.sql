CREATE TABLE atlas.rule_registry (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    generation bigint NOT NULL DEFAULT 0
);
INSERT INTO atlas.rule_registry DEFAULT VALUES;

CREATE TABLE atlas.legal_rules (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code text UNIQUE NOT NULL CHECK (code ~ '^(AFF-001|SYN-[A-Z0-9-]{1,32})$'),
    dimension text NOT NULL CHECK (dimension IN ('D1','D2','D3','D4')),
    title text NOT NULL,
    purpose text NOT NULL
);

CREATE TABLE atlas.evidence_policy_versions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code text NOT NULL CHECK (code='SYN-AFFILIATION'),
    version text NOT NULL CHECK (version ~ '^(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}$'),
    check_key text GENERATED ALWAYS AS (code || '-' || version) STORED UNIQUE,
    lifecycle text NOT NULL DEFAULT 'draft' CHECK (lifecycle IN ('draft','reviewed','active','retired')),
    validity daterange NOT NULL CHECK (NOT isempty(validity) AND NOT lower_inf(validity)),
    manifest bytea NOT NULL CHECK (octet_length(manifest)<=16384),
    manifest_sha256 bytea GENERATED ALWAYS AS (sha256(manifest)) STORED,
    activated_by uuid,
    activated_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (code,version),
    EXCLUDE USING gist (validity WITH &&) WHERE (lifecycle='active')
);

CREATE TABLE atlas.legal_rule_versions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    rule_id bigint NOT NULL REFERENCES atlas.legal_rules,
    version text NOT NULL CHECK (version ~ '^(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}$'),
    jurisdiction text NOT NULL CHECK (jurisdiction='EC'),
    maturity text NOT NULL CHECK (maturity='experimental'),
    lifecycle text NOT NULL DEFAULT 'draft' CHECK (lifecycle IN ('draft','reviewed','active','retired')),
    validity daterange NOT NULL CHECK (NOT isempty(validity) AND NOT lower_inf(validity)),
    policy_id uuid NOT NULL REFERENCES atlas.evidence_policy_versions,
    logic_ref text,
    logic_sha256 bytea,
    manifest bytea NOT NULL CHECK (octet_length(manifest)<=16384),
    manifest_sha256 bytea GENERATED ALWAYS AS (sha256(manifest)) STORED,
    activated_by uuid,
    activated_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (rule_id,version),
    CHECK ((logic_ref IS NULL)=(logic_sha256 IS NULL) AND octet_length(logic_sha256)=32),
    CHECK (lifecycle NOT IN ('active','retired') OR logic_sha256 IS NOT NULL),
    EXCLUDE USING gist (int8range(rule_id,rule_id,'[]') WITH &&, validity WITH &&)
        WHERE (lifecycle='active')
);
CREATE INDEX rule_versions_policy ON atlas.legal_rule_versions(policy_id);

CREATE TABLE atlas.rule_reviews (
    rule_version_id uuid PRIMARY KEY REFERENCES atlas.legal_rule_versions,
    reviewer_id uuid NOT NULL,
    manifest_sha256 bytea NOT NULL CHECK (octet_length(manifest_sha256)=32),
    reviewed_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE FUNCTION atlas.guard_rule_version() RETURNS trigger LANGUAGE plpgsql
SET search_path TO pg_catalog AS $$
BEGIN
    IF (to_jsonb(NEW) - ARRAY['lifecycle','activated_by','activated_at','manifest_sha256','check_key'])
        IS DISTINCT FROM
        (to_jsonb(OLD) - ARRAY['lifecycle','activated_by','activated_at','manifest_sha256','check_key'])
    THEN RAISE EXCEPTION 'Rule and policy versions are immutable' USING ERRCODE='23514'; END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER rule_version_immutable BEFORE UPDATE ON atlas.legal_rule_versions
    FOR EACH ROW EXECUTE FUNCTION atlas.guard_rule_version();
CREATE TRIGGER policy_version_immutable BEFORE UPDATE ON atlas.evidence_policy_versions
    FOR EACH ROW EXECUTE FUNCTION atlas.guard_rule_version();

-- The seeded policy reflects the established 0009 key. No retrospective exception is seeded.
WITH catalog AS (
    SELECT string_agg(to_json(scope)::text || ':"' || manifest_digest || '"',',' ORDER BY scope COLLATE "C")
        AS entries FROM atlas.evidence_catalog
)
INSERT INTO atlas.evidence_policy_versions(code,version,lifecycle,validity,manifest)
SELECT 'SYN-AFFILIATION','1.0.0','active',daterange('2025-01-01',NULL),
    convert_to('{"catalog":{' || entries ||
        '},"code":"SYN-AFFILIATION","format":1,"kind":"policy","parameters":' ||
        '{"allow_unknown_declaration":true,"retrospective":"deny_later"},' ||
        '"procedures":["SYN-MANIFEST"],"purposes":["affiliation_support"],' ||
        '"scope":"synthetic","valid_from":"2025-01-01","valid_to":null,"version":"1.0.0"}','UTF8')
FROM catalog;
ALTER TABLE atlas.evidence_checks ADD CONSTRAINT evidence_checks_policy_version
    FOREIGN KEY (policy) REFERENCES atlas.evidence_policy_versions(check_key);

INSERT INTO atlas.legal_rules(code,dimension,title,purpose)
VALUES ('AFF-001','D2','Afiliación a la seguridad social','Comparar períodos trabajados y cobertura de afiliación');

INSERT INTO atlas.legal_rule_versions(rule_id,version,jurisdiction,maturity,validity,policy_id,manifest)
SELECT r.id,'0.1.0','EC','experimental',daterange('2025-01-01',NULL),p.id,
    convert_to('{"code":"AFF-001","dependencies":{},"dimension":"D2","engine":"dike-rules/1",' ||
        '"format":1,"jurisdiction":"EC","kind":"rule","logic":null,"maturity":"experimental",' ||
        '"policy":{"code":"SYN-AFFILIATION","sha256":"' || encode(p.manifest_sha256,'hex') ||
        '","version":"1.0.0"},"references":{' ||
        '"acceptance:R2":"49dc123334583bea6e7a1ecaca73e75b060863bc17503c19565ddcbeb702b853",' ||
        '"approval:OBS-01+OBS-02":"70c70c1c7873373e91f4debcadd07c3a2aba6603da06279cf86131855f868b2f",' ||
        '"controls:R2":"fa34c8e3c446b82d68b8b18c24bb2998518a6033c2ab9e842ca6072ffb3ab25b",' ||
        '"spec:R2":"697410ee37a4d543ee024acfc1abe66cc0416d6f06f8850c71c568a472d34043"},' ||
        '"scope":"synthetic","valid_from":"2025-01-01","valid_to":null,"version":"0.1.0"}','UTF8')
FROM atlas.legal_rules r CROSS JOIN atlas.evidence_policy_versions p;

-- Only a live session is accepted, not a user ID or a role asserted by a caller.
CREATE FUNCTION atlas.rule_actor(session_digest bytea, required_role text) RETURNS uuid
LANGUAGE sql VOLATILE SET search_path TO pg_catalog AS $$
    SELECT u.id FROM atlas.identity_sessions s
    JOIN atlas.identity_users u ON u.id=s.user_id
    JOIN atlas.identity_user_roles r ON r.user_id=u.id AND r.role=required_role
    WHERE s.token_hash=session_digest AND s.revoked_at IS NULL AND u.status='active'
        AND s.expires_at>clock_timestamp()
        AND s.last_seen_at>clock_timestamp()-interval '30 minutes'
    FOR SHARE OF s,u,r
$$;

CREATE FUNCTION atlas.rule_register(session_digest bytea, payload bytea) RETURNS uuid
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
    actor := atlas.rule_actor(session_digest,'rules_admin');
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
            ELSIF data->>'kind'='rule' AND data->>'code' LIKE 'SYN-%' THEN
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

CREATE FUNCTION atlas.rule_change(session_digest bytea, object_id uuid, action text, expected bytea)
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
    actor := atlas.rule_actor(session_digest,role_name);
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

REVOKE ALL ON FUNCTION atlas.rule_actor(bytea,text),atlas.rule_register(bytea,bytea),
    atlas.rule_change(bytea,uuid,text,bytea) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION atlas.rule_register(bytea,bytea),
    atlas.rule_change(bytea,uuid,text,bytea) TO themis_app;
GRANT SELECT ON atlas.legal_rules,atlas.legal_rule_versions,atlas.evidence_policy_versions,
    atlas.rule_registry,atlas.evidence_catalog TO themis_app;
