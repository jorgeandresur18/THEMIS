from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from uuid import UUID, uuid4

from sqlalchemy import Connection, Engine, text

from themis.dike.audit import record
from themis.dike.identity.security import DUMMY_HASH, password_matches, token_digest

IDLE = timedelta(minutes=30)
LIFETIME = timedelta(hours=12)


@dataclass(frozen=True)
class User:
    id: UUID
    email: str
    roles: list[str]


@dataclass(frozen=True)
class Session:
    id: UUID
    user: User
    csrf_hash: bytes


def user_roles(db: Connection, user_id: UUID) -> list[str]:
    return list(
        db.execute(
            text("""
        SELECT role FROM atlas.identity_user_roles WHERE user_id=:id ORDER BY role
    """),
            {"id": user_id},
        ).scalars()
    )


def lock_account(db: Connection, email: str) -> None:
    db.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:email, 0))"), {"email": email})


def accept(db: Connection, token: str, request_id: UUID) -> User | None:
    digest = token_digest(token)
    identity = (
        db.execute(
            text(
                "SELECT intended_identity FROM atlas.identity_invitations WHERE token_hash=:digest"
            ),
            {"digest": digest},
        ).scalar_one_or_none()
        if digest is not None
        else None
    )
    if identity is None:
        record(db, request_id, "auth.invitation_accept", "denied")
        return None
    # Serialize against issuing a replacement for the same identity, then recheck the token.
    lock_account(db, identity)
    invitation = (
        db.execute(
            text("""
            SELECT id, intended_identity, intended_role, intended_password_hash
              FROM atlas.identity_invitations
             WHERE token_hash=:digest AND expires_at > clock_timestamp() AND consumed_at IS NULL
               FOR UPDATE
        """),
            {"digest": digest},
        )
        .mappings()
        .one_or_none()
    )
    if invitation is None:
        record(db, request_id, "auth.invitation_accept", "denied")
        return None
    user = User(uuid4(), invitation["intended_identity"], [invitation["intended_role"]])
    inserted = db.execute(
        text("""
        INSERT INTO atlas.identity_users (id, email, password_hash)
        VALUES (:id, :email, :hash) ON CONFLICT (email) DO NOTHING RETURNING id
    """),
        {"id": user.id, "email": user.email, "hash": invitation["intended_password_hash"]},
    )
    if inserted.scalar_one_or_none() is None:
        record(db, request_id, "auth.invitation_accept", "denied")
        return None
    db.execute(
        text("""
        INSERT INTO atlas.identity_user_roles (user_id, role) VALUES (:id, :role)
    """),
        {"id": user.id, "role": user.roles[0]},
    )
    db.execute(
        text("""
        UPDATE atlas.identity_invitations
           SET consumed_at=:now, consumed_by=:user, intended_password_hash=NULL WHERE id=:id
    """),
        {"now": datetime.now(UTC), "user": user.id, "id": invitation["id"]},
    )
    record(
        db,
        request_id,
        "auth.invitation_accept",
        "success",
        actor=user.id,
        target_type="invitation",
        target=invitation["id"],
    )
    record(
        db,
        request_id,
        "user.role_grant",
        "success",
        affected_role=user.roles[0],
        target_type="user",
        target=user.id,
    )
    return user


def reserve_attempt(engine: Engine, email: str | None, now: datetime, request_id: UUID) -> bool:
    window = now.replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
    with engine.begin() as db:
        db.execute(
            text("DELETE FROM atlas.identity_login_attempts WHERE window_start < :cutoff"),
            {"cutoff": now - timedelta(hours=24)},
        )
        for bucket, limit in (("global", 120), (email or "unknown", 5)):
            count = db.execute(
                text("""
                INSERT INTO atlas.identity_login_attempts (bucket_key, window_start, count)
                VALUES (:bucket, :window, 1)
                ON CONFLICT (bucket_key, window_start)
                DO UPDATE SET count = identity_login_attempts.count + 1
                    WHERE identity_login_attempts.count < :limit
                RETURNING count
            """),
                {"bucket": bucket, "window": window, "limit": limit},
            ).scalar_one_or_none()
            if count is None:
                record(db, request_id, "auth.login", "denied")
                return False
    return True


def login(
    db: Connection, email: str | None, password: str, previous: bytes | None, request_id: UUID
) -> tuple[str, str] | None:
    # Credential reissue uses the same transaction lock.
    if email:
        lock_account(db, email)
    account = (
        db.execute(
            text("""
        SELECT id, password_hash FROM atlas.identity_users
         WHERE email=:email AND status='active'
    """),
            {"email": email},
        )
        .mappings()
        .one_or_none()
    )
    matches = password_matches(password, account["password_hash"] if account else DUMMY_HASH)
    if not matches or account is None:
        record(db, request_id, "auth.login", "denied", actor=account["id"] if account else None)
        return None

    now = datetime.now(UTC)
    if previous is not None:
        db.execute(
            text("""
            UPDATE atlas.identity_sessions SET revoked_at=:now
             WHERE token_hash=:previous AND revoked_at IS NULL
        """),
            {"now": now, "previous": previous},
        )
    token, csrf = token_urlsafe(32), token_urlsafe(32)
    session_id = uuid4()
    db.execute(
        text("""
        INSERT INTO atlas.identity_sessions
            (id, user_id, token_hash, csrf_hash, created_at, last_seen_at, expires_at)
        VALUES (:id, :user, :token, :csrf, :now, :now, :expires)
    """),
        {
            "id": session_id,
            "user": account["id"],
            "token": token_digest(token),
            "csrf": token_digest(csrf),
            "now": now,
            "expires": now + LIFETIME,
        },
    )
    record(
        db,
        request_id,
        "auth.login",
        "success",
        actor=account["id"],
        target_type="session",
        target=session_id,
    )
    return token, csrf


def session_for(db: Connection, digest: bytes | None, now: datetime) -> Session | None:
    if digest is None:
        return None
    row = (
        db.execute(
            text("""
        SELECT s.id, s.csrf_hash, u.id AS user_id, u.email
          FROM atlas.identity_sessions s JOIN atlas.identity_users u ON u.id=s.user_id
         WHERE s.token_hash=:digest AND s.revoked_at IS NULL AND s.expires_at > :now
           AND s.last_seen_at > :idle_since AND u.status='active'
         FOR UPDATE OF s
    """),
            {"digest": digest, "now": now, "idle_since": now - IDLE},
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        return None
    db.execute(
        text("SELECT set_config('app.user_id', :user_id, true)"), {"user_id": str(row["user_id"])}
    )
    return Session(
        row["id"],
        User(row["user_id"], row["email"], user_roles(db, row["user_id"])),
        row["csrf_hash"],
    )
