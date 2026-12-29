import re
from hashlib import sha256
from secrets import token_urlsafe
from typing import Literal

from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError

# 053 (ADR-0035, Proposed): research_admin signs in only to the private panel (themis.admin); no
# route of the shared API grants it anything.
ROLES = ("worker", "data_admin", "legal_reviewer", "rules_admin", "auditor", "research_admin")
Role = Literal["worker", "data_admin", "legal_reviewer", "rules_admin", "auditor", "research_admin"]
CATALOG = re.compile(rf"(?:{'|'.join(ROLES)})-(?!000)[0-9]{{3}}@example[.]test", re.ASCII)
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}", re.ASCII)
PASSWORDS = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1, type=Type.ID)
DUMMY_HASH = PASSWORDS.hash(token_urlsafe(32))


def catalog_email(value: str) -> str | None:
    normalized = value.strip().lower()
    return normalized if CATALOG.fullmatch(normalized) else None


def token_digest(token: str | None) -> bytes | None:
    return sha256(token.encode("ascii")).digest() if token and TOKEN.fullmatch(token) else None


def password_matches(password: str, stored_hash: str) -> bool:
    try:
        return PASSWORDS.verify(stored_hash, password)
    except (InvalidHashError, VerificationError):
        return False
