from __future__ import annotations

import shutil
from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from memebot.app import AppContext, bootstrap

CONFIG_DIR = Path(__file__).resolve().parents[1] / "config"


@pytest.fixture
def config_dir(tmp_path: Path) -> Path:
    """Kopie der echten Konfiguration, die ein Test gefahrlos verändern kann."""
    d = tmp_path / "config"
    shutil.copytree(CONFIG_DIR, d)
    return d


@pytest.fixture
async def ctx(tmp_path: Path, config_dir: Path) -> AsyncIterator[AppContext]:
    c = await bootstrap(config_dir=config_dir, data_dir=tmp_path / "data")
    yield c
    await c.engine.dispose()
