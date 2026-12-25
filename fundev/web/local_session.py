"""One-use console pairing for an interactive, loopback-only CLI server."""

import os
import secrets
import time
from threading import Lock

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class LocalSession:
    def __init__(self) -> None:
        self._lock = Lock()
        self._origin = ""
        self._ticket = ""
        self._expires = 0.0
        self._key = ""

    def start(self, host: str, port: int) -> str:
        with self._lock:
            self._key = self._ticket = self._origin = ""
            if host not in {"127.0.0.1", "localhost", "::1"} or os.getenv("FUNDEV_API_KEY"):
                return ""
            authority = "[::1]" if host == "::1" else host
            self._origin = f"http://{authority}:{port}"
            self._ticket = secrets.token_urlsafe(24)
            self._expires = time.monotonic() + 300
            return f"{self._origin}/#pair={self._ticket}"

    def stop(self) -> None:
        with self._lock:
            self._key = self._ticket = self._origin = ""

    def exchange(self, request: Request) -> JSONResponse:
        ticket = request.headers.get("X-Fundev-Pair", "")
        with self._lock:
            if (
                not self._ticket
                or os.getenv("FUNDEV_API_KEY")
                or time.monotonic() >= self._expires
                or not request.client
                or request.client.host not in {"127.0.0.1", "::1"}
                or request.headers.get("origin") != self._origin
                or f"http://{request.headers.get('host')}" != self._origin
                or not secrets.compare_digest(self._ticket.encode(), ticket.encode())
            ):
                raise HTTPException(401, "本机授权链接无效、已使用或已过期。")
            self._ticket = ""
            self._key = secrets.token_urlsafe(32)
            return JSONResponse({"key": self._key}, headers={"Cache-Control": "no-store"})

    def authorized(self, key: str | None) -> bool:
        expected = os.getenv("FUNDEV_API_KEY") or self._key
        return bool(expected and key and secrets.compare_digest(key.encode(), expected.encode()))

    @property
    def mode(self) -> str:
        if os.getenv("FUNDEV_API_KEY"):
            return "key"
        return "local" if self._origin else "unconfigured"


local_session = LocalSession()
