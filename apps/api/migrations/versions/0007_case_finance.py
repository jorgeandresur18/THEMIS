"""Private synthetic obligations, payments and atomic allocation replacement."""

from alembic import op

revision = "0007_case_finance"
down_revision = "0006_deletion_recovery"
branch_labels = None
depends_on = None

ACTIONS = """
'auth.invitation_issue','auth.invitation_accept','auth.login','auth.logout',
'auth.credential_reissue','user.role_grant','user.role_revoke','audit.read',
'source.create','import.dry_run','import.commit','import.reject',
'case.create','case.read','case.update','case.delete','user.delete','case.purge',
'account.purge','backup.restore','tombstones.reapply'
"""
TARGETS = "'user','invitation','session','audit','source','import','case','backup'"
AMOUNTS = "0,.01,10,25,50,60,75,90,100,110,125,150,160,190,200,250,300,310,500,600,9999999999.99"
DATES = """
DATE '2024-01-01', DATE '2024-04-01', DATE '2024-04-10', DATE '2024-04-20',
DATE '2024-07-01', DATE '2024-07-10', DATE '2024-07-20', DATE '2024-10-01',
DATE '2025-01-01', DATE '2025-04-01', DATE '2025-07-01', DATE '2025-10-01'
"""
METADATA = """
    verification_level text NOT NULL DEFAULT 'declared' CHECK (verification_level='declared'),
    catalog_version text NOT NULL DEFAULT '1.0.0' CHECK (catalog_version='1.0.0'),
    revision integer NOT NULL DEFAULT 1 CHECK (revision>0),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (case_id,id)
"""


def audit_constraints(actions: str, targets: str, suffix: str = "") -> None:
    for column, values in (("action", actions), ("target_type", targets)):
        op.execute(f"ALTER TABLE atlas.audit_events DROP CONSTRAINT audit_events_{column}_check")
        op.execute(
            f"ALTER TABLE atlas.audit_events ADD CONSTRAINT audit_events_{column}_check "
            f"CHECK ({column} IN ({values})) {suffix}"
        )


def upgrade() -> None:
    audit_constraints(
        ACTIONS + ",'obligation.create','obligation.read','obligation.update','obligation.delete',"
        "'payment.create','payment.read','payment.update','payment.void','allocation.replace'",
        TARGETS + ",'obligation','payment'",
    )
    op.execute(f"""
        CREATE TABLE atlas.casework_obligations (
            id uuid PRIMARY KEY,
            case_id uuid NOT NULL REFERENCES atlas.casework_cases ON DELETE CASCADE,
            concept text NOT NULL CHECK (concept IN ('agreed_remuneration','other_agreed_payment')),
            period_start date CHECK (period_start IN ({DATES})),
            period_end date CHECK (period_end IN ({DATES})),
            due_date date CHECK (due_date IN ({DATES})),
            amount numeric(12,2) NOT NULL CHECK (amount IN ({AMOUNTS})),
            currency char(3) NOT NULL DEFAULT 'USD' CHECK (currency='USD'),
            CHECK (period_start IS NULL OR period_end IS NULL OR period_start<=period_end),
            {METADATA}
        );
        CREATE TABLE atlas.casework_payments (
            id uuid PRIMARY KEY,
            case_id uuid NOT NULL REFERENCES atlas.casework_cases ON DELETE CASCADE,
            amount numeric(12,2) NOT NULL CHECK (amount>0 AND amount IN ({AMOUNTS})),
            currency char(3) NOT NULL DEFAULT 'USD' CHECK (currency='USD'),
            paid_on date CHECK (paid_on IN ({DATES})),
            allocated_amount numeric(12,2) NOT NULL DEFAULT 0
                CHECK (allocated_amount BETWEEN 0 AND amount),
            voided_at timestamptz,
            void_reason text CHECK (void_reason IN ('duplicate','entry_error')),
            CHECK ((voided_at IS NULL)=(void_reason IS NULL)),
            {METADATA}
        );
        CREATE TABLE atlas.casework_allocations (
            case_id uuid NOT NULL,
            payment_id uuid NOT NULL,
            obligation_id uuid NOT NULL,
            amount numeric(12,2) NOT NULL CHECK (amount>0 AND amount IN ({AMOUNTS})),
            PRIMARY KEY (payment_id,obligation_id),
            FOREIGN KEY (case_id,payment_id)
                REFERENCES atlas.casework_payments (case_id,id) ON DELETE CASCADE,
            FOREIGN KEY (case_id,obligation_id)
                REFERENCES atlas.casework_obligations (case_id,id) ON DELETE CASCADE
        );
        CREATE INDEX allocations_obligation ON atlas.casework_allocations (case_id,obligation_id);
        CREATE FUNCTION atlas.finance_revision() RETURNS trigger
            LANGUAGE plpgsql SET search_path TO pg_catalog AS $$
        BEGIN
            IF TG_TABLE_NAME='casework_payments' THEN
                IF OLD.voided_at IS NOT NULL THEN
                    RAISE EXCEPTION 'Immutable voided payment';
                END IF;
            END IF;
            NEW.revision := OLD.revision+1;
            NEW.updated_at := greatest(OLD.updated_at,clock_timestamp());
            RETURN NEW;
        END;
        $$;
    """)
    for name in ("obligations", "payments", "allocations"):
        table = f"casework_{name}"
        visible = f"""EXISTS (
            SELECT 1 FROM atlas.casework_cases c WHERE c.id={table}.case_id
              AND c.owner_id::text=current_setting('app.user_id', true)
              AND c.deleted_at IS NULL
        )"""
        op.execute(f"""
            CREATE POLICY finance_owner ON atlas.{table} TO themis_app
                USING ({visible}) WITH CHECK ({visible});
            CREATE POLICY finance_operator ON atlas.{table} TO themis_migrator
                USING (true) WITH CHECK (true);
            GRANT SELECT ON atlas.{table} TO themis_app;
        """)
        if name != "allocations":
            op.execute(f"""
                CREATE TRIGGER finance_revision BEFORE UPDATE ON atlas.{table}
                FOR EACH ROW EXECUTE FUNCTION atlas.finance_revision();
            """)
    op.execute("""
        GRANT INSERT (id,case_id,concept,period_start,period_end,due_date,amount,currency),
              UPDATE (concept,period_start,period_end,due_date,amount)
            ON atlas.casework_obligations TO themis_app;
        GRANT INSERT (id,case_id,amount,currency,paid_on),
              UPDATE (amount,paid_on,voided_at,void_reason)
            ON atlas.casework_payments TO themis_app;

        CREATE FUNCTION atlas.lock_finance_case(target uuid) RETURNS boolean
            LANGUAGE plpgsql SET search_path TO pg_catalog AS $$
        BEGIN
            PERFORM c.id FROM atlas.casework_cases c
            JOIN atlas.identity_users u ON u.id=c.owner_id AND u.status='active'
            JOIN atlas.identity_user_roles r ON r.user_id=c.owner_id AND r.role='worker'
            WHERE c.id=target AND c.deleted_at IS NULL
              AND c.owner_id::text=current_setting('app.user_id', true) FOR UPDATE OF c;
            RETURN FOUND;
        END;
        $$;
        REVOKE ALL ON FUNCTION atlas.lock_finance_case(uuid) FROM PUBLIC;

        CREATE FUNCTION atlas.replace_finance_allocations(target uuid, payment uuid, items jsonb)
            RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
        DECLARE parent atlas.casework_payments%ROWTYPE;
        DECLARE total numeric;
        BEGIN
            IF NOT atlas.lock_finance_case(target) THEN RETURN 'not_found'; END IF;
            SELECT * INTO parent FROM atlas.casework_payments
            WHERE case_id=target AND id=payment FOR UPDATE;
            IF NOT FOUND THEN RETURN 'not_found'; END IF;
            IF EXISTS (
                SELECT 1 FROM jsonb_to_recordset(items) i(obligation_id uuid)
                LEFT JOIN atlas.casework_obligations o
                    ON o.id=i.obligation_id AND o.case_id=target
                WHERE o.id IS NULL
            ) THEN RETURN 'not_found'; END IF;
            IF parent.voided_at IS NOT NULL THEN RETURN 'conflict'; END IF;
            IF EXISTS (
                SELECT 1 FROM jsonb_to_recordset(items) i(amount numeric)
                WHERE i.amount IS NULL OR i.amount<=0 OR i.amount<>round(i.amount,2)
            ) THEN RETURN 'invalid'; END IF;
            SELECT coalesce(sum(i.amount),0) INTO total
            FROM jsonb_to_recordset(items) i(amount numeric);
            IF total>parent.amount THEN RETURN 'conflict'; END IF;
            UPDATE atlas.casework_payments SET allocated_amount=total WHERE id=payment;
            DELETE FROM atlas.casework_allocations WHERE payment_id=payment;
            INSERT INTO atlas.casework_allocations(case_id,payment_id,obligation_id,amount)
            SELECT target,payment,i.obligation_id,i.amount
            FROM jsonb_to_recordset(items) i(obligation_id uuid, amount numeric);
            RETURN 'ok';
        END;
        $$;
        REVOKE ALL ON FUNCTION atlas.replace_finance_allocations(uuid,uuid,jsonb) FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION atlas.replace_finance_allocations(uuid,uuid,jsonb) TO themis_app;

        CREATE FUNCTION atlas.delete_finance_obligation(target uuid, obligation uuid)
            RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog AS $$
        BEGIN
            IF NOT atlas.lock_finance_case(target) THEN RETURN 'not_found'; END IF;
            PERFORM p.id FROM atlas.casework_payments p
            JOIN atlas.casework_allocations a ON a.payment_id=p.id
            WHERE a.case_id=target AND a.obligation_id=obligation ORDER BY p.id FOR UPDATE OF p;
            IF FOUND THEN RETURN 'conflict'; END IF;
            DELETE FROM atlas.casework_obligations WHERE case_id=target AND id=obligation;
            IF NOT FOUND THEN RETURN 'not_found'; END IF;
            RETURN 'ok';
        END;
        $$;
        REVOKE ALL ON FUNCTION atlas.delete_finance_obligation(uuid,uuid) FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION atlas.delete_finance_obligation(uuid,uuid) TO themis_app;
    """)


def downgrade() -> None:
    op.execute("""
        DROP FUNCTION atlas.delete_finance_obligation(uuid,uuid);
        DROP FUNCTION atlas.replace_finance_allocations(uuid,uuid,jsonb);
        DROP FUNCTION atlas.lock_finance_case(uuid);
        DROP TABLE atlas.casework_allocations, atlas.casework_payments, atlas.casework_obligations;
        DROP FUNCTION atlas.finance_revision();
    """)
    audit_constraints(ACTIONS, TARGETS, "NOT VALID")
