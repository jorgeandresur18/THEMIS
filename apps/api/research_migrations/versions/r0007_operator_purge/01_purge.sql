-- r0007_operator_purge: the operator's time-based purges (027; R-E2-2 and the D-24 proposal).
-- Synthetic tests only (R0/S0). No table, column or role is added; two functions for the
-- operator and one audit action. The retention terms themselves are D-24's: the operator runs
-- these functions when the approved term expires; nothing here runs on a timer.

-- 1. Hourly counts of unknown withdrawal codes (R-E2-2). Same window that withdrawal.request
-- already keeps (the current hour and the previous day), now also applied without a new
-- failure. Aggregates only: no IP, device, code or participant.
CREATE FUNCTION withdrawal.purge_failed_attempts() RETURNS integer
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    removed integer;
BEGIN
    DELETE FROM withdrawal.failed_attempts
    WHERE window_start < date_trunc('hour', clock_timestamp()) - interval '1 day';
    GET DIAGNOSTICS removed = ROW_COUNT;
    RETURN removed;
END
$$;

-- 2. End of the withdrawal term of a campaign (D-24 proposal: withdrawal digests are kept
-- until the term closes). Only for a closed campaign with no requested withdrawal pending, so
-- no request is ever lost. Deletes the code digests, the only pseudonymous link to a response
-- (ERS §1); responses, counters and frozen snapshots are untouched. Afterwards a code of that
-- campaign is unknown: withdrawal.request answers the same 'received' and counts it (U2).
-- Idempotent: a second run removes nothing.
CREATE FUNCTION withdrawal.close_campaign(p_campaign text) RETURNS integer
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    removed integer;
BEGIN
    -- Same lock as admission, intake, withdrawal requests and freeze.
    PERFORM 1 FROM admission.campaigns AS c
    WHERE c.code = p_campaign AND c.status = 'closed' FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Solo se cierra el retiro de una campaña existente y cerrada';
    END IF;
    IF EXISTS (
        SELECT 1 FROM withdrawal.codes AS w JOIN corpus.responses AS r
            ON r.response_id = w.response_id
        WHERE w.requested AND r.campaign = p_campaign
    ) THEN
        RAISE EXCEPTION 'Hay retiros solicitados sin aplicar: se aplican antes de cerrar el plazo';
    END IF;
    DELETE FROM withdrawal.codes AS w
    USING corpus.responses AS r
    WHERE r.response_id = w.response_id AND r.campaign = p_campaign;
    GET DIAGNOSTICS removed = ROW_COUNT;
    INSERT INTO audit.events (action, object_code) VALUES ('close_withdrawals', p_campaign);
    RETURN removed;
END
$$;

-- 3. Audit action.
ALTER TABLE audit.events DROP CONSTRAINT events_action_domain;
ALTER TABLE audit.events ADD CONSTRAINT events_action_domain CHECK (action IN (
    'register_algorithm', 'register_retired_code', 'register_version',
    'approve_version', 'retire_version', 'approve_campaign', 'configure_campaign',
    'request_campaign_transition', 'transition_campaign', 'correct_campaign',
    'admit_batch', 'reject_batch_closed', 'reject_batch_capacity', 'reject_batch_invalid',
    'freeze_snapshot', 'apply_withdrawal', 'record_publication', 'register_selector',
    'close_withdrawals'
));

-- 4. Privileges: the operator only (ADR-0021 §7.2).
REVOKE EXECUTE ON FUNCTION
    withdrawal.purge_failed_attempts(),
    withdrawal.close_campaign(text)
FROM PUBLIC;
GRANT EXECUTE ON FUNCTION
    withdrawal.purge_failed_attempts(),
    withdrawal.close_campaign(text)
TO research_operator;
