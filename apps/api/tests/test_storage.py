"""Unit tests for the swappable `StorageAdapter` and `LocalStorageAdapter`."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.core.config import Settings
from app.services.storage import (
    InvalidStorageKeyError,
    LocalStorageAdapter,
    StorageObjectNotFoundError,
    get_storage_adapter,
)


async def test_local_storage_roundtrip(tmp_path: Path) -> None:
    adapter = LocalStorageAdapter(tmp_path / "files")
    await adapter.ensure_ready()

    stored_key = await adapter.put_bytes("workspace-1/catalog.csv", b"sku,price\nA1,150000\n")
    assert stored_key == "workspace-1/catalog.csv"
    assert await adapter.exists(stored_key) is True
    assert await adapter.get_bytes(stored_key) == b"sku,price\nA1,150000\n"

    await adapter.delete(stored_key)
    assert await adapter.exists(stored_key) is False


async def test_local_storage_rejects_path_traversal(tmp_path: Path) -> None:
    adapter = LocalStorageAdapter(tmp_path / "files")
    await adapter.ensure_ready()

    with pytest.raises(InvalidStorageKeyError):
        await adapter.put_bytes("../escape.txt", b"nope")

    with pytest.raises(InvalidStorageKeyError):
        await adapter.put_bytes("", b"nope")


async def test_local_storage_missing_object_raises(tmp_path: Path) -> None:
    adapter = LocalStorageAdapter(tmp_path / "files")
    await adapter.ensure_ready()

    with pytest.raises(StorageObjectNotFoundError):
        await adapter.get_bytes("missing/file.xlsx")


def test_storage_factory_returns_local_by_default(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, storage_path=tmp_path / "files")
    adapter = get_storage_adapter(settings)
    assert adapter.backend_name == "local"
