"""SQLite-Engine (WAL), Migrationen und Sitzungen."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from alembic import command
from alembic.config import Config as AlembicConfig
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def _set_sqlite_pragmas(dbapi_conn: Any, _record: Any) -> None:
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA foreign_keys=ON")
    cur.execute("PRAGMA busy_timeout=15000")
    cur.execute("PRAGMA synchronous=NORMAL")
    cur.close()
    # pysqlite startet Transaktionen sonst erst vor dem ersten Schreibzugriff – Lesen und Schreiben
    # wären dann nicht atomar. Wir steuern BEGIN selbst (siehe _begin).
    dbapi_conn.isolation_level = None


def _begin(conn: Any) -> None:
    """Jede Transaktion beginnt mit BEGIN IMMEDIATE (Schreibsperre sofort).

    Grund: Eine „deferred“ Transaktion, die erst liest und dann schreibt, bekommt bei paralleler
    Last sofort SQLITE_BUSY (der Busy-Timeout greift beim Hochstufen nicht). Das hat der Test mit
    100 parallelen Kaufversuchen gezeigt. Lesezugriffe sind kurz; die Serialisierung kostet hier nichts.
    """
    conn.exec_driver_sql("BEGIN IMMEDIATE")


def create_engine(db_path: Path) -> AsyncEngine:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}")
    event.listen(engine.sync_engine, "connect", _set_sqlite_pragmas)
    event.listen(engine.sync_engine, "begin", _begin)
    return engine


@asynccontextmanager
async def immediate_transaction(sessions: async_sessionmaker[Any]) -> AsyncIterator[AsyncSession]:
    """Transaktion mit sofortiger Schreibsperre: Lesen + Prüfen + Reservieren ist atomar.

    (Alle Transaktionen sind IMMEDIATE; der Name macht die Absicht an der Aufrufstelle sichtbar.)
    """
    async with sessions() as s, s.begin():
        yield s


def session_factory(engine: AsyncEngine) -> async_sessionmaker[Any]:
    return async_sessionmaker(engine, expire_on_commit=False)


def run_migrations(db_path: Path) -> None:
    """Bringt das Schema auf den neuesten Stand (synchron, vor dem Start der Event-Loop-Arbeit)."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    cfg = AlembicConfig()
    cfg.set_main_option("script_location", str(MIGRATIONS_DIR))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")
    command.upgrade(cfg, "head")
