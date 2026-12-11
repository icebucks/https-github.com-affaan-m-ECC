"""Architekturregeln (Import-Verbote), statisch per AST geprüft.

- Die Risk Engine ist unabhängig: kein Import von Strategien, Scoring, Ausführung, Handel.
- Strategien erzeugen nur Signale: kein Import von Ausführung, Handels-Engine, Signer.
- Nur die Handels-Engine und das Paper-/Live-Execution-Modul dürfen Orders anlegen.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "memebot"


def imports(path: Path) -> set[str]:
    out: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module)
    return out


def modules(pkg: str) -> list[Path]:
    d = SRC / pkg
    return sorted(d.rglob("*.py")) if d.exists() else []


RULES = {
    "risk": ("memebot.strategies", "memebot.scoring", "memebot.execution", "memebot.trading", "memebot.signer",
             "memebot.learning"),
    "strategies": ("memebot.execution", "memebot.trading", "memebot.signer", "memebot.risk"),
    "learning": ("memebot.execution", "memebot.trading", "memebot.signer", "memebot.config.hard_limits"),
    "scoring": ("memebot.execution", "memebot.trading", "memebot.signer"),
    "security": ("memebot.execution", "memebot.trading", "memebot.signer"),
    "backtest": ("memebot.execution", "memebot.trading", "memebot.signer", "memebot.market_data"),
    # Telegram und Dashboard steuern nur über runtime.control / orchestrator – nie direkt Ausführung oder Signer
    "notify": ("memebot.execution", "memebot.trading", "memebot.signer", "memebot.risk", "memebot.database"),
    "api": ("memebot.execution", "memebot.signer", "memebot.market_data"),
    "tax": ("memebot.execution", "memebot.trading", "memebot.signer"),
    "smartmoney": ("memebot.execution", "memebot.trading", "memebot.signer", "memebot.risk"),
    "analysis": ("memebot.execution", "memebot.trading", "memebot.signer", "memebot.risk"),
}


@pytest.mark.parametrize("pkg", sorted(RULES))
def test_forbidden_imports(pkg: str) -> None:
    bad = []
    for f in modules(pkg):
        for imp in imports(f):
            if any(imp == b or imp.startswith(b + ".") for b in RULES[pkg]):
                bad.append(f"{f.relative_to(SRC)} importiert {imp}")
    assert not bad, bad


def test_risk_package_exists() -> None:
    assert modules("risk"), "Risk Engine fehlt"


def test_orders_only_created_by_trading_and_execution() -> None:
    allowed = {"trading", "execution"}
    offenders = []
    for f in SRC.rglob("*.py"):
        rel = f.relative_to(SRC)
        if rel.parts[0] in allowed:
            continue
        if "create_order" in f.read_text(encoding="utf-8"):
            offenders.append(str(rel))
    assert not offenders, offenders
