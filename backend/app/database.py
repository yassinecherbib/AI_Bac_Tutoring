"""
Lightweight Supabase client using httpx for PostgREST API.
Replaces the supabase-py package to avoid build issues on Python 3.14.
"""

import logging
import re
import time

import httpx

from app.config import settings
from app.utils.request_context import get_request_id


logger = logging.getLogger(__name__)

# Centralized sensitive-table projections. Never use select("*") on users:
# the row contains password_hash, which only the login path may retrieve.
USER_SAFE_SELECT = "id,email,full_name,role,preferred_lang,created_at,updated_at"


class SupabaseTable:
    """Fluent query builder for a single Supabase table via PostgREST."""

    def __init__(self, table_name: str, base_url: str, headers: dict):
        self._table = table_name
        self._url = f"{base_url}/rest/v1/{table_name}"
        self._headers = headers
        self._params: dict = {}
        self._method = "GET"
        self._body = None
        self._count_mode = None

    def select(self, columns: str = "*", count: str = None) -> "SupabaseTable":
        self._method = "GET"
        self._params["select"] = columns
        if count:
            self._count_mode = count
            self._headers = {**self._headers, "Prefer": "count=exact"}
        return self

    def insert(self, data: dict | list, columns: str = None) -> "SupabaseTable":
        self._method = "POST"
        self._body = data
        self._headers = {
            **self._headers,
            "Prefer": "return=representation",
        }
        if columns:
            self._params["select"] = columns
        return self

    def update(self, data: dict, columns: str = None) -> "SupabaseTable":
        self._method = "PATCH"
        self._body = data
        self._headers = {
            **self._headers,
            "Prefer": "return=representation",
        }
        if columns:
            self._params["select"] = columns
        return self

    def delete(self) -> "SupabaseTable":
        self._method = "DELETE"
        self._headers = {
            **self._headers,
            "Prefer": "return=representation",
        }
        return self

    def eq(self, column: str, value) -> "SupabaseTable":
        self._params[column] = f"eq.{value}"
        return self

    def neq(self, column: str, value) -> "SupabaseTable":
        self._params[column] = f"neq.{value}"
        return self

    def in_(self, column: str, values: list | tuple | set) -> "SupabaseTable":
        """Filter a column against a finite set using PostgREST's ``in`` syntax.

        UUIDs and other simple identifiers can be sent without quoting. Values
        containing punctuation are CSV-quoted so commas and parentheses cannot
        change the filter expression. ``httpx`` URL-encodes the final query
        parameter when the request is sent.
        """
        if not values:
            # PostgREST has no useful empty ``in`` expression. Keep the query
            # valid and guaranteed to return no rows.
            self._params[column] = "in.(null)"
            return self

        rendered = []
        for value in values:
            text = str(value)
            if re.fullmatch(r"[A-Za-z0-9_.:-]+", text):
                rendered.append(text)
            else:
                rendered.append('"' + text.replace('"', '\\"') + '"')
        self._params[column] = f"in.({','.join(rendered)})"
        return self

    def order(self, column: str, desc: bool = False) -> "SupabaseTable":
        direction = "desc" if desc else "asc"
        self._params["order"] = f"{column}.{direction}"
        return self

    def limit(self, count: int) -> "SupabaseTable":
        self._headers = {**self._headers, "Range": f"0-{count - 1}"}
        return self

    def _build_response(
        self, resp: httpx.Response, start_db: float
    ) -> "SupabaseResponse":
        """Convert a response and log only safe PostgREST error metadata."""
        duration = time.perf_counter() - start_db
        request_id = get_request_id()

        if resp.is_error:
            payload = {}
            try:
                parsed = resp.json()
                if isinstance(parsed, dict):
                    payload = parsed
            except ValueError:
                pass

            logger.error(
                "supabase_request_failed request_id=%s table=%s method=%s "
                "status=%s code=%s message=%s details=%s hint=%s elapsed=%.4f",
                request_id,
                self._table,
                self._method,
                resp.status_code,
                payload.get("code"),
                payload.get("message"),
                payload.get("details"),
                payload.get("hint"),
                duration,
            )
            resp.raise_for_status()

        logger.info(
            "supabase_request_complete request_id=%s table=%s method=%s "
            "status=%s elapsed=%.4f",
            request_id,
            self._table,
            self._method,
            resp.status_code,
            duration,
        )

        data = resp.json() if resp.text else []
        count = None
        if self._count_mode and "content-range" in resp.headers:
            range_header = resp.headers["content-range"]
            if "/" in range_header:
                count = int(range_header.split("/")[1])

        return SupabaseResponse(data=data, count=count)

    def execute(self) -> "SupabaseResponse":
        start_db = time.perf_counter()

        with httpx.Client(timeout=60.0) as client:
            if self._method == "GET":
                resp = client.get(self._url, headers=self._headers, params=self._params)
            elif self._method == "POST":
                resp = client.post(
                    self._url,
                    headers=self._headers,
                    json=self._body,
                    params=self._params,
                )
            elif self._method == "PATCH":
                resp = client.patch(
                    self._url,
                    headers=self._headers,
                    json=self._body,
                    params=self._params,
                )
            elif self._method == "DELETE":
                resp = client.delete(
                    self._url, headers=self._headers, params=self._params
                )
            else:
                raise ValueError(f"Unknown method: {self._method}")

            return self._build_response(resp, start_db)

    async def execute_async(self) -> "SupabaseResponse":
        start_db = time.perf_counter()

        async with httpx.AsyncClient(timeout=60.0) as client:
            if self._method == "GET":
                resp = await client.get(self._url, headers=self._headers, params=self._params)
            elif self._method == "POST":
                resp = await client.post(
                    self._url,
                    headers=self._headers,
                    json=self._body,
                    params=self._params,
                )
            elif self._method == "PATCH":
                resp = await client.patch(
                    self._url,
                    headers=self._headers,
                    json=self._body,
                    params=self._params,
                )
            elif self._method == "DELETE":
                resp = await client.delete(
                    self._url, headers=self._headers, params=self._params
                )
            else:
                raise ValueError(f"Unknown method: {self._method}")

            return self._build_response(resp, start_db)


class SupabaseResponse:
    """Normalized PostgREST result returned by the fluent table client."""

    """Response wrapper matching supabase-py interface."""

    def __init__(self, data: list | dict, count: int = None):
        self.data = data if isinstance(data, list) else [data]
        self.count = count


class SupabaseClient:
    """Entry point for building requests against the configured Supabase API."""

    """Lightweight Supabase client for PostgREST operations."""

    def __init__(self, url: str, key: str):
        self._base_url = url
        self._headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }

    def table(self, table_name: str) -> SupabaseTable:
        return SupabaseTable(table_name, self._base_url, self._headers.copy())


# Singleton client instance
supabase = SupabaseClient(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)


def validate_supabase_config() -> None:
    """Fail closed at startup when the server-side Supabase config is unusable.

    Logs only whether values are present and which key generation is used;
    never logs prefixes long enough to identify a key.
    """
    url_ok = bool(settings.SUPABASE_URL)
    key_ok = bool(settings.SUPABASE_SERVICE_KEY)
    if not url_ok or not key_ok:
        raise RuntimeError(
            "SUPABASE_URL and SUPABASE_SERVICE_KEY are required for the "
            "server-only Supabase client; refusing to start."
        )
    logger.info(
        "supabase_config_present url_present=%s key_present=%s key_generation=%s",
        url_ok,
        key_ok,
        "legacy_jwt" if settings.SUPABASE_SERVICE_KEY.startswith("eyJ") else "modern",
    )


def get_db() -> SupabaseClient:
    """Dependency injection for Supabase client."""
    return supabase
