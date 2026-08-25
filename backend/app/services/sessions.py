"""Opaque, rotating refresh sessions stored server-side."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.config import settings


def new_refresh_secret() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_secret(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()


def refresh_expiry() -> str:
    return (datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_REFRESH_TOKEN_EXPIRE_MINUTES)).isoformat()


async def create_refresh_session(db, user_id: str, family_id: str | None = None) -> tuple[str, str]:
    secret = new_refresh_secret()
    family_id = family_id or uuid4().hex
    row = {
        "user_id": user_id,
        "token_hash": hash_refresh_secret(secret),
        "family_id": family_id,
        "expires_at": refresh_expiry(),
    }
    result = await db.table("refresh_sessions").insert(row).execute_async()
    return secret, result.data[0]["id"]


async def rotate_refresh_session(db, secret: str) -> tuple[dict | None, str | None, bool]:
    """Rotate once through the locking database function.

    The successor secret is generated in the API and only its digest crosses
    the database boundary.  The function locks, creates, and revokes in one
    transaction, preventing concurrent refreshes from creating orphan rows.
    """
    successor = new_refresh_secret()
    result = await db.rpc_async("rotate_refresh_session", {
        "p_token_hash": hash_refresh_secret(secret),
        "p_successor_token_hash": hash_refresh_secret(successor),
        "p_successor_expires_at": refresh_expiry(),
    })
    if not result.data:
        return None, None, False
    row = result.data[0]
    if not row.get("successor_created"):
        return None, None, bool(row.get("reuse_detected"))
    return {"user_id": row["user_id"]}, successor, False


async def revoke_refresh_session(db, secret: str) -> None:
    sessions = await db.table("refresh_sessions").select("family_id").eq("token_hash", hash_refresh_secret(secret)).execute_async()
    if sessions.data:
        await db.table("refresh_sessions").update({"revoked_at": datetime.now(timezone.utc).isoformat()}).eq("family_id", sessions.data[0]["family_id"]).is_("revoked_at", "null").execute_async()
