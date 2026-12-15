import hashlib
import time

from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.supabase_auth import get_user_from_token
from data.db import get_authed_client

bearer_scheme = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> str:
    """
    FastAPI dependency: extracts the bearer token from the Authorization
    header, validates it against Supabase, and returns the real user id.
    Add this as a parameter to any route that needs to know who's calling —
    FastAPI runs it before the route body, and it raises on a missing or
    invalid token, so a route using it can assume the id it receives is real.
    """
    user = get_user_from_token(credentials.credentials)
    return user.id


def get_db_client(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    """
    FastAPI dependency: builds a Supabase client authenticated as the
    calling user (via data.db.get_authed_client), for routes to pass into
    data/db.py functions. FastAPI caches a dependency's result per request,
    so this builds exactly one client per incoming request, not one per
    database call. Required for Postgres Row Level Security policies
    (keyed off auth.uid()) to recognize who's making each query — a query
    made with the shared anon-key client would have no user identity RLS
    could check.
    """
    return get_authed_client(credentials.credentials)


# A short memory of tokens that Supabase just confirmed, for the two routes
# the app calls in quick bursts (suggested translations, speaker audio). It
# skips a Supabase round trip per call. The trade-off: a token that is revoked
# (logout, ban, deleted account) still works here for up to CACHE_SECONDS.
# Routes that change or delete data keep using get_current_user_id.
CACHE_SECONDS = 30
_MAX_CACHED = 1000
_verified: dict[str, tuple[str, float]] = {}


def get_current_user_id_cached(request: Request, credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> str:
    """Like get_current_user_id, but trusts a Supabase check for CACHE_SECONDS.
    Only a hash of the token is kept, and only successful checks are stored."""
    now = time.monotonic()
    key = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    hit = _verified.get(key)
    if hit and now - hit[1] < CACHE_SECONDS:
        request.state.auth_note = "hit"  # for the TRANSLATE_TIMING log
        return hit[0]
    user_id = get_user_from_token(credentials.credentials).id
    request.state.auth_note = f"miss {time.monotonic() - now:.2f}s"
    if len(_verified) >= _MAX_CACHED:
        for k in [k for k, (_, t) in _verified.items() if now - t >= CACHE_SECONDS] or [next(iter(_verified))]:
            _verified.pop(k, None)
    _verified[key] = (user_id, now)
    return user_id
