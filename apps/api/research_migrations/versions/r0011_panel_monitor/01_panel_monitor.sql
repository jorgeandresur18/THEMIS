-- r0011_panel_monitor (053, ADR-0035; corrects RR-053-1): aggregates of the private panel.
-- research_monitor (created by the bootstrap with NOINHERIT, read-only by default and no table
-- privilege) only executes these functions. Each returns counts of the whole campaign or of one
-- variable at a time: never a row, an identifier, a code digest, an ORG- reference or a time
-- finer than the campaign. No table changes; every profile gets the same functions.

CREATE SCHEMA monitor AUTHORIZATION research_owner;
REVOKE ALL ON SCHEMA monitor FROM PUBLIC;

CREATE FUNCTION monitor.campaigns()
RETURNS TABLE (code text, status text, opens_on date, deadline date, reason text,
               instruments text[])
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT c.code::text, c.status,
           (c.opens_at AT TIME ZONE 'America/Guayaquil')::date,
           (c.deadline AT TIME ZONE 'America/Guayaquil')::date,
           coalesce(c.pause_reason, c.close_reason),
           array_agg(v.instrument_version::text ORDER BY v.instrument_version)
      FROM admission.campaigns AS c
      JOIN admission.campaign_versions AS v ON v.campaign = c.code
     GROUP BY c.code
     ORDER BY min(c.opens_at), c.code
$$;

CREATE FUNCTION monitor.counters()
RETURNS TABLE (code text, value bigint)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT k.code::text, sum(k.value)::bigint FROM admission.counters AS k GROUP BY k.code
$$;

CREATE FUNCTION monitor.totals()
RETURNS TABLE (stored bigint, with_organisation bigint, organisations bigint,
               withdrawals_pending bigint)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT count(*), count(r.organisation_ref), count(DISTINCT r.organisation_ref),
           (SELECT count(*) FROM withdrawal.codes AS w WHERE w.requested)
      FROM corpus.responses AS r
$$;

-- One variable of a closed list per call; a multiple answer counts once per chosen code.
CREATE FUNCTION monitor.marginal(p_variable text)
RETURNS TABLE (value text, n bigint)
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF p_variable IS NULL OR p_variable NOT IN ('V02', 'V03', 'V18', 'V20') THEN
        RAISE EXCEPTION 'Variable no agregable en el panel' USING ERRCODE = '22023';
    END IF;
    RETURN QUERY
    SELECT a.v, count(*)::bigint
      FROM corpus.responses AS r,
           LATERAL (SELECT CASE jsonb_typeof(r.answers -> p_variable)
                             WHEN 'string' THEN r.answers ->> p_variable
                           END AS v
                    UNION ALL
                    SELECT jsonb_array_elements_text(r.answers -> p_variable)
                     WHERE jsonb_typeof(r.answers -> p_variable) = 'array') AS a
     WHERE a.v IS NOT NULL
     GROUP BY a.v;
END
$$;

REVOKE EXECUTE ON FUNCTION monitor.campaigns(), monitor.counters(), monitor.totals(),
    monitor.marginal(text) FROM PUBLIC;
GRANT USAGE ON SCHEMA monitor, instrument TO research_monitor;
GRANT EXECUTE ON FUNCTION monitor.campaigns(), monitor.counters(), monitor.totals(),
    monitor.marginal(text) TO research_monitor;
-- The panel checks the profile of the cluster first, like every other process (r0010).
GRANT EXECUTE ON FUNCTION instrument.dataset_profile() TO research_monitor;
