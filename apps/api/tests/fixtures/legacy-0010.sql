-- Synthetic evidence recorded under 0010_versioned_rules, used to test the 0011 backfill and
-- rollback (scripts/test-dike.ps1). Fixed SYN identifiers; no real data.
\set ON_ERROR_STOP on
BEGIN;
INSERT INTO atlas.identity_users(id,email,password_hash)
VALUES ('5e000000-0000-4000-8000-000000000899','worker-899@example.test','$argon2id$SYN-LEGACY');
INSERT INTO atlas.identity_user_roles(user_id,role)
VALUES ('5e000000-0000-4000-8000-000000000899','worker');
INSERT INTO atlas.casework_cases(id,owner_id,company_id)
VALUES ('5e000000-0000-4000-8000-0000000c0010','5e000000-0000-4000-8000-000000000899',
        '00000000-0000-4000-8000-000000000001');
INSERT INTO atlas.casework_work_periods(case_id,id,revision,start_date,end_date)
VALUES ('5e000000-0000-4000-8000-0000000c0010','5e000000-0000-4000-8000-00000000a001',1,
        '2025-01-01','2025-04-01');
INSERT INTO atlas.evidence_scopes(case_id,scope,company_id)
VALUES ('5e000000-0000-4000-8000-0000000c0010','SYN-REL-A','00000000-0000-4000-8000-000000000001');
-- Declaration with an unknown observation date.
INSERT INTO atlas.evidence_sources(case_id,scope,id,revision,kind,origin)
VALUES ('5e000000-0000-4000-8000-0000000c0010','SYN-REL-A',
        '5e000000-0000-4000-8000-00000000d001',1,'declaration','SYN-SELF-REPORT');
INSERT INTO atlas.evidence_assertions(case_id,scope,id,revision,source_id,source_revision,
    polarity,start_min,start_max,end_min,end_max)
VALUES ('5e000000-0000-4000-8000-0000000c0010','SYN-REL-A',
        '5e000000-0000-4000-8000-00000000c0d1',1,'5e000000-0000-4000-8000-00000000d001',1,
        'affiliation_present','2025-01-01','2025-01-01','2025-01-31','2025-01-31');
-- Simulated document, then a legacy retirement revision.
INSERT INTO atlas.evidence_sources(case_id,scope,id,revision,kind,origin,root,issued_on,digest)
SELECT '5e000000-0000-4000-8000-0000000c0010','SYN-REL-A','5e000000-0000-4000-8000-00000000d002',
       n,'simulated_document','SYN-AFFILIATION','SYN-REL-A',issued_on,manifest_digest
FROM atlas.evidence_catalog, generate_series(1,2) n WHERE scope='SYN-REL-A';
INSERT INTO atlas.evidence_assertions(case_id,scope,id,revision,source_id,source_revision,
    polarity,start_min,start_max,end_min,end_max,observed_on,retired)
SELECT '5e000000-0000-4000-8000-0000000c0010','SYN-REL-A','5e000000-0000-4000-8000-00000000c0d2',
       n,'5e000000-0000-4000-8000-00000000d002',n,'affiliation_present','2025-01-01','2025-01-01',
       '2025-01-20','2025-01-20','2025-01-10',n=2
FROM generate_series(1,2) n;
INSERT INTO atlas.evidence_checks(case_id,scope,assertion_id,assertion_revision,id,revision,
    result,mask)
VALUES ('5e000000-0000-4000-8000-0000000c0010','SYN-REL-A',
        '5e000000-0000-4000-8000-00000000c0d2',1,'5e000000-0000-4000-8000-00000000e001',1,
        'pending',daterange('2025-01-01','2025-01-06'));
COMMIT;
