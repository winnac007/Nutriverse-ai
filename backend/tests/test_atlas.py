import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import HTTPException

from app import main


def test_readiness(monkeypatch):
    db = MagicMock()
    monkeypatch.setattr(main, "db", db)
    db.professionals.find_one = AsyncMock(return_value=None)
    assert asyncio.run(main.ready()) == {"ready": True}
    db.professionals.find_one.side_effect = RuntimeError("private")
    with pytest.raises(HTTPException) as error:
        asyncio.run(main.ready())
    assert error.value.status_code == 503
    assert "private" not in error.value.detail


def test_vercel_requires_indexes(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    db = MagicMock()
    monkeypatch.setattr(main, "db", db)
    db.professionals.create_index = AsyncMock(side_effect=RuntimeError("private"))
    with pytest.raises(RuntimeError, match="index initialization failed"):
        asyncio.run(main.startup_event())
