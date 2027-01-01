-- r0012_panel_distributions (056): every closed question of S1 in the private panel, one variable
-- at a time, and the class counts of the configurations CD-3, CD-4 and CD-5 (protocol §7.3).
-- research_monitor keeps executing functions only: no table, no row, no identifier, no code
-- digest, no ORG- reference and no cross of two variables leaves the database. No table changes.
--
-- 1. monitor.marginal(variable): the closed list grows to the closed items of S1 (V16, the canton,
--    stays out: too fine for the panel) and their provenance codes. Same result shape as r0011.
-- 2. monitor.shape(variable): how many responses hold the item as one code, as a set of codes
--    (V13) or not at all, so the panel has the denominator of a multiple answer.
-- 3. monitor.indicator(code): counts of the four classes (V, F, NAp, I) of one configuration, the
--    indeterminate ones split by whether an input was omitted (OM, AB) or only unknown (NS, PNR).
--    The classes are those of themis.research.domain.rules.derive (class R derivations), computed
--    by monitor.cd_class, which is not granted to anybody: it reads no table and is verified
--    against the Python derivation by scripts/research/check_postgres_extended.py.

CREATE OR REPLACE FUNCTION monitor.marginal(p_variable text)
RETURNS TABLE (value text, n bigint)
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF p_variable IS NULL OR p_variable NOT IN (
        'V17', 'V02', 'V03', 'V21', 'V04', 'V10', 'V11', 'V07', 'V08', 'V05', 'V06a', 'V06a_P',
        'V06b', 'V06c', 'V09', 'V12', 'V13', 'V14_01', 'V14_02', 'V14_03', 'V14_04', 'V18', 'P18',
        'V20', 'PAR') THEN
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

CREATE FUNCTION monitor.shape(p_variable text)
RETURNS TABLE (kind text, n bigint)
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF p_variable IS NULL OR p_variable NOT IN ('V13') THEN
        RAISE EXCEPTION 'Variable sin forma agregable en el panel' USING ERRCODE = '22023';
    END IF;
    RETURN QUERY
    SELECT coalesce(jsonb_typeof(r.answers -> p_variable), 'absent'), count(*)::bigint
      FROM corpus.responses AS r
     GROUP BY 1;
END
$$;

-- The class of one response for one configuration, as rules.derive computes it:
--   _binary(value, true, false): the true code V, a false code F, NA or SE NAp, anything else I;
--   l_and: F before NAp before I before V; l_or: V if any, F if both, NAp if any, I otherwise.
-- The indeterminate class is reported as I_OMIT when an input of the configuration (CD-3: V04 and
-- V05; CD-4: V06a, V06b and V06c; CD-5: V13 and V06a) was omitted, not reached or absent (OM, AB),
-- and as I_UNK otherwise (only NS or PNR).
CREATE FUNCTION monitor.cd_class(p_code text, p_answers jsonb)
RETURNS text
LANGUAGE plpgsql IMMUTABLE SET search_path = pg_catalog AS $$
DECLARE
    states CONSTANT text[] := ARRAY['NS', 'PNR', 'OM', 'AB', 'NA', 'SE'];
    v04 text := p_answers ->> 'V04';
    v05 text := p_answers ->> 'V05';
    v06a text := p_answers ->> 'V06a';
    v06b text := p_answers ->> 'V06b';
    v06c text := p_answers ->> 'V06c';
    dep text;
    e1 text;
    e2 text;
    e3 text;
    e4 text;
    d13 text;
    result text;
    omitted boolean;
BEGIN
    -- dep = _binary(V04, dependent_contract, every other code of the version); the validator
    -- admits only listed codes, so any other value that is not a state is a false code.
    dep := CASE WHEN v04 = 'dependent_contract' THEN 'V'
                WHEN v04 IN ('NA', 'SE') THEN 'NAP'
                WHEN v04 IS NOT NULL AND NOT v04 = ANY (states) THEN 'F'
                ELSE 'I' END;
    e1 := CASE WHEN v05 = 'no' THEN 'V' WHEN v05 = 'yes' THEN 'F'
               WHEN v05 IN ('NA', 'SE') THEN 'NAP' ELSE 'I' END;
    e2 := CASE WHEN v06a = 'no' THEN 'V' WHEN v06a = 'yes' THEN 'F'
               WHEN v06a IN ('NA', 'SE') THEN 'NAP' ELSE 'I' END;
    e3 := CASE WHEN v06b = 'after_start' THEN 'V' WHEN v06b = 'from_start' THEN 'F'
               WHEN v06b IN ('NA', 'SE') THEN 'NAP' ELSE 'I' END;
    e4 := CASE WHEN v06c = 'yes' THEN 'V' WHEN v06c = 'no' THEN 'F'
               WHEN v06c IN ('NA', 'SE') THEN 'NAP' ELSE 'I' END;
    IF p_code = 'CD-3' THEN
        -- CD-3 = dep AND E1
        result := CASE WHEN 'F' IN (dep, e1) THEN 'F' WHEN 'NAP' IN (dep, e1) THEN 'NAP'
                       WHEN 'I' IN (dep, e1) THEN 'I' ELSE 'V' END;
        omitted := coalesce(v04, 'OM') IN ('OM', 'AB') OR coalesce(v05, 'OM') IN ('OM', 'AB');
    ELSIF p_code = 'CD-4' THEN
        -- CD-4 = E3 OR E4 with the applicability rule of §7.3.2 (V06a = No: NAp).
        IF v06a = 'no' THEN
            result := 'NAP';
        ELSIF v06a IN ('NS', 'PNR', 'OM', 'AB') THEN
            result := 'I';
        ELSE
            result := CASE WHEN 'V' IN (e3, e4) THEN 'V' WHEN e3 = 'F' AND e4 = 'F' THEN 'F'
                           WHEN 'NAP' IN (e3, e4) THEN 'NAP' ELSE 'I' END;
        END IF;
        omitted := coalesce(v06a, 'OM') IN ('OM', 'AB') OR coalesce(v06b, 'OM') IN ('OM', 'AB')
                   OR coalesce(v06c, 'OM') IN ('OM', 'AB');
    ELSIF p_code = 'CD-5' THEN
        -- CD-5 = D13 AND E2; D13 is V when the set of V13 includes the contribution, F for any
        -- other set and I for a state (V13 is never NA or SE).
        d13 := CASE WHEN jsonb_typeof(p_answers -> 'V13') = 'array'
                    THEN CASE WHEN p_answers -> 'V13' ? 'ss_contribution' THEN 'V' ELSE 'F' END
                    ELSE 'I' END;
        result := CASE WHEN 'F' IN (d13, e2) THEN 'F' WHEN 'NAP' IN (d13, e2) THEN 'NAP'
                       WHEN 'I' IN (d13, e2) THEN 'I' ELSE 'V' END;
        omitted := coalesce(p_answers ->> 'V13', 'OM') IN ('OM', 'AB')
                   OR coalesce(v06a, 'OM') IN ('OM', 'AB');
    ELSE
        RAISE EXCEPTION 'Configuración no agregable en el panel' USING ERRCODE = '22023';
    END IF;
    IF result = 'I' THEN
        RETURN CASE WHEN omitted THEN 'I_OMIT' ELSE 'I_UNK' END;
    END IF;
    RETURN result;
END
$$;

CREATE FUNCTION monitor.indicator(p_code text)
RETURNS TABLE (class text, n bigint)
LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF p_code IS NULL OR p_code NOT IN ('CD-3', 'CD-4', 'CD-5') THEN
        RAISE EXCEPTION 'Configuración no agregable en el panel' USING ERRCODE = '22023';
    END IF;
    RETURN QUERY
    SELECT monitor.cd_class(p_code, r.answers), count(*)::bigint
      FROM corpus.responses AS r
     GROUP BY 1;
END
$$;

REVOKE EXECUTE ON FUNCTION monitor.shape(text), monitor.cd_class(text, jsonb),
    monitor.indicator(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION monitor.shape(text), monitor.indicator(text) TO research_monitor;
