"""Start-Ablauf (Bootstrap) der Anwendung.

Reihenfolge: Pfade → Konfiguration validieren → Logging → Migrationen → Konfigurationsversion
speichern → Sitzungsstart vorbereiten (Handel aus, kein automatisches Live).
Recovery, Datenquellen und Dashboard werden in späteren Meilensteinen angeschlossen.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from memebot import __version__
from memebot.config import AppConfig, load_config
from memebot.database import state
from memebot.database.engine import create_engine, run_migrations, session_factory
from memebot.database.models import ConfigVersion
from memebot.monitoring.health import HealthReport, check_database
from memebot.monitoring.logging import configure_logging, get_logger

PROJECT_DIR = Path(__file__).resolve().parents[2]


def default_data_dir() -> Path:
    if env := os.environ.get("MEMEBOT_DATA_DIR"):
        return Path(env)
    if sys.platform == "win32" and (local := os.environ.get("LOCALAPPDATA")):
        return Path(local) / "memebot"
    return Path.home() / ".local" / "share" / "memebot"


@dataclass
class AppContext:
    config: AppConfig
    engine: AsyncEngine
    sessions: async_sessionmaker[Any]
    data_dir: Path
    state: state.StateView


async def bootstrap(config_dir: Path | None = None, data_dir: Path | None = None) -> AppContext:
    config_dir = config_dir or Path(os.environ.get("MEMEBOT_CONFIG_DIR", PROJECT_DIR / "config"))
    data_dir = data_dir or default_data_dir()

    config = load_config(config_dir)  # wirft ConfigError -> kein Start
    configure_logging(data_dir / "logs")
    log = get_logger("app")
    log.info("bootstrap", version=__version__, config_hash=config.config_hash[:12], data_dir=str(data_dir))

    db_path = data_dir / "memebot.sqlite3"
    run_migrations(db_path)
    engine = create_engine(db_path)
    sessions = session_factory(engine)

    async with sessions() as s, s.begin():
        exists = (
            await s.execute(select(ConfigVersion.id).where(ConfigVersion.config_hash == config.config_hash))
        ).scalar_one_or_none()
        if exists is None:
            s.add(ConfigVersion(config_hash=config.config_hash, content=config.model_dump(mode="json")))
            await state.audit(s, "system", "config_loaded", config_hash=config.config_hash)
        view = await state.prepare_session_start(s)

    log.info("session_prepared", mode=view.mode, kill_switch=view.kill_switch)
    return AppContext(config=config, engine=engine, sessions=sessions, data_dir=data_dir, state=view)


async def health(ctx: AppContext) -> HealthReport:
    report = HealthReport()
    report.checks["config"] = "ok"
    report.checks["database"] = await check_database(ctx.engine)
    return report
