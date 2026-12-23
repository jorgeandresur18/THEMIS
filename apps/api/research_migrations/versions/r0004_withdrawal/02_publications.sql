-- r0004_withdrawal (2/2): immutable registry of publications (MNE-11, LIM-M10-2).
-- ADR-0026 (Proposed) and ADR-0025 (CM-07). Synthetic data only, R0/S0. No downgrade.
--
-- A publication is the canonical JSON document of one snapshot (and its derived Markdown).
-- The registry replaces the operator's declaration of unpublished snapshots: a snapshot is
-- published if and only if it is registered here. A new publication is accepted only if it
-- was audited together with every publication already registered for the campaign, in their
-- order; the analysis command refuses to run if a registered publication is not supplied.
--
-- At most two publications per campaign (024-E.10.6, ADR-0026 D11-10): the joint audit of a
-- third one lacks the inequality wd(a,b) + wd(b,c) >= wd(a,c) (finding B-1 of 024-E.10.5).
-- Enforced twice: the function refuses a third one under the campaign lock, and the CHECK on
-- ``position`` (with UNIQUE (campaign, position)) refuses any third row whatever the writer.

CREATE TABLE snapshot.publications (
    snapshot instrument.synthetic_code PRIMARY KEY REFERENCES snapshot.snapshots,
    campaign instrument.synthetic_code NOT NULL REFERENCES admission.campaigns,
    position integer NOT NULL CHECK (position BETWEEN 1 AND 2),
    document_fingerprint instrument.sha256_hex NOT NULL UNIQUE,
    markdown_fingerprint instrument.sha256_hex NOT NULL,
    previous_fingerprints text[] NOT NULL,
    recorded_on date NOT NULL,
    actor name NOT NULL DEFAULT session_user,
    dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic'),
    UNIQUE (campaign, position),
    CHECK (cardinality(previous_fingerprints) = position - 1)
);
CREATE TRIGGER publications_immutable BEFORE UPDATE OR DELETE ON snapshot.publications
    FOR EACH ROW EXECUTE FUNCTION instrument.no_mutation();

CREATE FUNCTION snapshot.record_publication(
    p_snapshot text, p_document text, p_markdown text, p_previous text[]
) RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    snap snapshot.snapshots%ROWTYPE;
    registered text[];
BEGIN
    IF p_document IS NULL OR p_document !~ '^[0-9a-f]{64}$'
        OR p_markdown IS NULL OR p_markdown !~ '^[0-9a-f]{64}$'
        OR p_previous IS NULL
        OR EXISTS (SELECT 1 FROM unnest(p_previous) AS p(f) WHERE f IS NULL OR f !~ '^[0-9a-f]{64}$')
    THEN
        RAISE EXCEPTION 'Publicación no válida';
    END IF;
    SELECT * INTO snap FROM snapshot.snapshots AS s WHERE s.code = p_snapshot;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Instantánea inexistente';
    END IF;
    -- One publication at a time per campaign: the check below cannot race another one.
    PERFORM 1 FROM admission.campaigns AS c WHERE c.code = snap.campaign FOR UPDATE;
    IF EXISTS (SELECT 1 FROM snapshot.publications AS p WHERE p.snapshot = p_snapshot) THEN
        RAISE EXCEPTION 'La instantánea ya está publicada';
    END IF;
    SELECT coalesce(array_agg(p.document_fingerprint::text ORDER BY p.position), '{}')
    INTO registered
    FROM snapshot.publications AS p WHERE p.campaign = snap.campaign;
    IF cardinality(registered) >= 2 THEN
        RAISE EXCEPTION 'MNE-11 (R0/S0): como máximo dos publicaciones por campaña';
    END IF;
    IF registered IS DISTINCT FROM p_previous THEN
        RAISE EXCEPTION 'La publicación no se auditó con todas las publicaciones registradas';
    END IF;
    INSERT INTO snapshot.publications (
        snapshot, campaign, position, document_fingerprint, markdown_fingerprint,
        previous_fingerprints, recorded_on
    ) VALUES (
        p_snapshot, snap.campaign, cardinality(registered) + 1, p_document, p_markdown,
        p_previous, (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date
    );
    INSERT INTO audit.events (action, object_code) VALUES ('record_publication', p_snapshot);
    RETURN cardinality(registered) + 1;
END
$$;

REVOKE EXECUTE ON FUNCTION snapshot.record_publication(text, text, text, text[]) FROM PUBLIC;
GRANT SELECT ON snapshot.publications TO research_analyst;
GRANT EXECUTE ON FUNCTION snapshot.record_publication(text, text, text, text[])
TO research_analyst;
