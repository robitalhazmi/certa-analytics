"""Swappable storage adapter abstraction for uploads and generated reports.

Per AGENTS.md Section 3, business logic must never call raw `open()` directly on
local disk. Route all file operations through `StorageAdapter` so Coolify's
persistent local Docker volume can swap cleanly to Supabase Storage / S3 / R2 later.
"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from pathlib import Path, PurePosixPath

from app.core.config import Settings


class StorageError(RuntimeError):
    """Base error for storage adapter operations."""


class InvalidStorageKeyError(StorageError):
    """Raised when a storage key attempts path traversal or is empty."""


class StorageObjectNotFoundError(StorageError):
    """Raised when a requested storage object does not exist."""


class StorageAdapter(ABC):
    """Abstract file storage interface."""

    @property
    @abstractmethod
    def backend_name(self) -> str:
        """Identifier of the active storage backend."""

    @abstractmethod
    async def ensure_ready(self) -> None:
        """Ensure underlying storage root or bucket is initialized."""

    @abstractmethod
    async def put_bytes(
        self,
        key: str,
        data: bytes,
        *,
        content_type: str | None = None,
    ) -> str:
        """Persist raw bytes under `key` and return the normalized storage key."""

    @abstractmethod
    async def get_bytes(self, key: str) -> bytes:
        """Read and return raw bytes stored at `key`."""

    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check whether an object exists at `key`."""

    @abstractmethod
    async def delete(self, key: str) -> None:
        """Delete an object at `key` if it exists."""


class LocalStorageAdapter(StorageAdapter):
    """Local filesystem storage adapter backed by a Coolify persistent volume."""

    def __init__(self, base_path: Path) -> None:
        self._base_path = base_path.resolve()

    @property
    def backend_name(self) -> str:
        return "local"

    @property
    def base_path(self) -> Path:
        return self._base_path

    def _normalize_key(self, key: str) -> PurePosixPath:
        cleaned = key.strip().lstrip("/")
        if not cleaned:
            raise InvalidStorageKeyError("Storage key must not be empty")
        pure = PurePosixPath(cleaned)
        if any(part in ("", ".", "..") for part in pure.parts):
            raise InvalidStorageKeyError(f"Unsafe storage key: {key!r}")
        return pure

    def _resolve_path(self, key: str) -> tuple[str, Path]:
        pure = self._normalize_key(key)
        target = (self._base_path / Path(*pure.parts)).resolve()
        if not target.is_relative_to(self._base_path):
            raise InvalidStorageKeyError(f"Storage key escapes base directory: {key!r}")
        return pure.as_posix(), target

    async def ensure_ready(self) -> None:
        await asyncio.to_thread(self._base_path.mkdir, parents=True, exist_ok=True)

    async def put_bytes(
        self,
        key: str,
        data: bytes,
        *,
        content_type: str | None = None,
    ) -> str:
        del content_type  # Local disk does not persist MIME metadata separately.
        normalized_key, target = self._resolve_path(key)

        def _write() -> None:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

        await asyncio.to_thread(_write)
        return normalized_key

    async def get_bytes(self, key: str) -> bytes:
        _, target = self._resolve_path(key)
        if not await asyncio.to_thread(target.is_file):
            raise StorageObjectNotFoundError(f"Storage object not found: {key!r}")
        return await asyncio.to_thread(target.read_bytes)

    async def exists(self, key: str) -> bool:
        _, target = self._resolve_path(key)
        return await asyncio.to_thread(target.is_file)

    async def delete(self, key: str) -> None:
        _, target = self._resolve_path(key)

        def _unlink() -> None:
            if target.is_file():
                target.unlink()

        await asyncio.to_thread(_unlink)


def get_storage_adapter(settings: Settings) -> StorageAdapter:
    """Instantiate the configured storage adapter."""
    if settings.storage_backend == "local":
        return LocalStorageAdapter(settings.storage_path)
    raise NotImplementedError(
        f"Storage backend '{settings.storage_backend}' is not implemented in Phase 0; "
        "use STORAGE_BACKEND=local."
    )
