-- r0008_h11_selector: an S1 campaign may pin the H11 snapshot of real organisations (ADR-0030).
-- R0/S0 pilot only: responses stay synthetic (dataset_kind = 'synthetic', SYN campaigns and
-- versions). Only the code pattern changes; the row keeps the code, the declared format and
-- the SHA-256 of the bytes, never the content. The table stays immutable (no_mutation and the
-- TRUNCATE guard are untouched). No new table, column, role or function.
DO $$
DECLARE
    code_check text;
BEGIN
    SELECT c.conname INTO STRICT code_check
    FROM pg_constraint AS c
    WHERE c.conrelid = 'admission.campaign_selectors'::regclass AND c.contype = 'c'
        AND (SELECT array_agg(a.attname::text)
             FROM pg_attribute AS a
             WHERE a.attrelid = c.conrelid AND a.attnum = ANY (c.conkey)) = ARRAY['code'];
    EXECUTE format('ALTER TABLE admission.campaign_selectors DROP CONSTRAINT %I', code_check);
END
$$;
ALTER TABLE admission.campaign_selectors ADD CONSTRAINT campaign_selectors_code_domain
    CHECK (code ~ '^(SYN|H11)-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+$');
