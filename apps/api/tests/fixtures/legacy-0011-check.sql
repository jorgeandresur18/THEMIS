-- After 0011: legacy rows keep their uncertainty; nothing is invented. Prints t on success.
SELECT
    (SELECT bool_and(
        issued_state = CASE kind WHEN 'declaration' THEN 'not_applicable' ELSE 'known' END
        AND validity_state = CASE kind WHEN 'declaration' THEN 'not_applicable' ELSE 'unknown' END
        AND recorded_by = CASE kind WHEN 'declaration' THEN 'worker' ELSE 'evidence_operator' END
        AND validity IS NULL AND emission_of IS NULL AND approval_id IS NULL)
     FROM atlas.evidence_sources WHERE case_id='5e000000-0000-4000-8000-0000000c0010')
    AND (SELECT array_agg(observed_state || ':' || change_kind || ':' ||
                          coalesce(observation_of::text, '-') ORDER BY id, revision)
         FROM atlas.evidence_assertions WHERE case_id='5e000000-0000-4000-8000-0000000c0010')
        = ARRAY['unknown:initial:-', 'known:initial:-', 'known:retirement:-']
    AND (SELECT bool_and(checked_at = recorded_at AND approval_id IS NULL)
         FROM atlas.evidence_checks WHERE case_id='5e000000-0000-4000-8000-0000000c0010')
    AND (SELECT array_agg(provenance || ':' || company_id)
         FROM atlas.casework_employer_history
         WHERE case_id='5e000000-0000-4000-8000-0000000c0010')
        = ARRAY['baseline:00000000-0000-4000-8000-000000000001']
    -- The legacy period predates every known employer state: it remains unattributed.
    AND (SELECT atlas.employer_at(case_id, recorded_at) IS NULL
         FROM atlas.casework_work_periods WHERE id='5e000000-0000-4000-8000-00000000a001');
