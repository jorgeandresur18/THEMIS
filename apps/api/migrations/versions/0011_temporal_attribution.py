"""Common daily domain, temporal evidence attributes, historical attribution, registry boundary."""

import re
from pathlib import Path

from alembic import op

revision = "0011_temporal_attribution"
down_revision = "0010_versioned_rules"
branch_labels = None
depends_on = None

HERE = Path(__file__).parent
QUARTERS = (
    "'2024-01-01','2024-04-01','2024-07-01','2024-10-01',"
    "'2025-01-01','2025-04-01','2025-07-01','2025-10-01'"
)


def escaped(sql: str) -> str:
    # SQLAlchemy would otherwise read ":name" inside literals and PL/pgSQL bodies as binds.
    return re.sub(r"(?<!:):(?=\w)", r"\\:", sql)


def section(name: str, marker: str) -> str:
    """Definitions from an earlier, immutable migration, made replaceable for the rollback."""
    sql = (HERE / name).read_text(encoding="utf-8")
    return sql[sql.index(marker) :].replace("CREATE FUNCTION", "CREATE OR REPLACE FUNCTION")


def upgrade() -> None:
    op.execute(escaped((HERE / "0011_temporal_attribution.sql").read_text(encoding="utf-8")))


def downgrade() -> None:
    # Fail closed: never truncate or reinterpret daily-domain data to fit the old catalog.
    op.execute(f"""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM atlas.casework_work_periods
                       WHERE start_date NOT IN ({QUARTERS}) OR end_date NOT IN ({QUARTERS}))
            OR EXISTS (SELECT 1 FROM atlas.casework_affiliation_periods
                       WHERE start_date NOT IN ({QUARTERS}) OR end_date NOT IN ({QUARTERS}))
            OR EXISTS (SELECT 1 FROM atlas.evidence_checks
                       WHERE NOT mask <@ daterange('2025-01-01','2025-02-01'))
            OR EXISTS (SELECT 1 FROM atlas.evidence_assertions WHERE EXISTS (
                SELECT 1 FROM unnest(ARRAY[start_min,start_max,end_min,end_max,observed_on,
                    affiliation_start,affiliation_start_max]::date[]) d
                WHERE d NOT BETWEEN DATE '2025-01-01' AND DATE '2025-01-31'))
            THEN
                RAISE EXCEPTION 'Rollback blocked: daily-domain data outside the 0010 catalog';
            END IF;
        END $$;
    """)
    op.execute("""
        DROP TRIGGER rule_version_append_only ON atlas.legal_rule_versions;
        DROP TRIGGER policy_version_append_only ON atlas.evidence_policy_versions;
        DROP TRIGGER rule_reviews_append_only ON atlas.rule_reviews;
        DROP TRIGGER legal_rules_append_only ON atlas.legal_rules;
        DROP FUNCTION atlas.reject_rule_mutation();
        CREATE OR REPLACE FUNCTION atlas.guard_rule_version() RETURNS trigger LANGUAGE plpgsql
        SET search_path TO pg_catalog AS $$
        BEGIN
            IF (to_jsonb(NEW) - ARRAY['lifecycle','activated_by','activated_at',
                                      'manifest_sha256','check_key'])
                IS DISTINCT FROM
                (to_jsonb(OLD) - ARRAY['lifecycle','activated_by','activated_at',
                                       'manifest_sha256','check_key'])
            THEN RAISE EXCEPTION 'Rule and policy versions are immutable' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
    """)
    op.execute(escaped(section("0010_versioned_rules.sql", "-- Only a live session")))
    op.execute("""
        DROP FUNCTION atlas.evidence_declare(uuid,jsonb,uuid,uuid,uuid,integer,text);
        ALTER TABLE atlas.evidence_checks DROP CONSTRAINT evidence_checks_checked_at,
            DROP COLUMN checked_at, DROP COLUMN approval_id;
        ALTER TABLE atlas.evidence_assertions
            DROP CONSTRAINT evidence_assertions_observation_act,
            DROP COLUMN observed_state, DROP COLUMN observation_of, DROP COLUMN change_kind;
        ALTER TABLE atlas.evidence_sources DROP CONSTRAINT evidence_sources_emission_act,
            DROP COLUMN issued_state, DROP COLUMN validity_state, DROP COLUMN validity,
            DROP COLUMN emission_of, DROP COLUMN recorded_by, DROP COLUMN approval_id;
        ALTER TABLE atlas.evidence_catalog DROP COLUMN validity_rule;
    """)
    op.execute(section("0009_affiliation_evidence.sql", "-- Only a synthetic case"))
    op.execute(f"""
        DROP TRIGGER casework_employer_history ON atlas.casework_cases;
        DROP FUNCTION atlas.employer_at(uuid,timestamptz);
        DROP FUNCTION atlas.record_employer();
        DROP TABLE atlas.casework_employer_history;
        ALTER TABLE atlas.evidence_checks DROP CONSTRAINT evidence_checks_mask_domain,
            ADD CHECK (NOT isempty(mask) AND mask <@ daterange('2025-01-01','2025-02-01'));
        ALTER TABLE atlas.casework_work_periods DROP CONSTRAINT work_periods_day_domain,
            ADD CHECK (start_date IN ({QUARTERS})), ADD CHECK (end_date IN ({QUARTERS}));
        ALTER TABLE atlas.casework_affiliation_periods
            DROP CONSTRAINT affiliation_periods_day_domain,
            ADD CHECK (start_date IN ({QUARTERS})), ADD CHECK (end_date IN ({QUARTERS}));
        ALTER DOMAIN atlas.evidence_date DROP CONSTRAINT evidence_date_check;
        ALTER DOMAIN atlas.evidence_date ADD CONSTRAINT evidence_date_check
            CHECK (VALUE BETWEEN DATE '2025-01-01' AND DATE '2025-01-31');
    """)
