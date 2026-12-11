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


# ---------------------------------------------------------------- Signer und Live-Ausführung (M10)
SIGNER_ALLOWED_INTERNAL = {"memebot.signer", "memebot.config.hard_limits", "memebot.config",
                           "memebot.monitoring.logging"}


def test_signer_imports_no_bot_logic() -> None:
    bad = []
    for f in modules("signer"):
        for imp in imports(f):
            if imp.startswith("memebot") and not any(imp == a or imp.startswith(a + ".")
                                                     for a in SIGNER_ALLOWED_INTERNAL):
                bad.append(f"{f.relative_to(SRC)} importiert {imp}")
    assert modules("signer") and not bad, bad


def test_only_execution_and_runtime_use_signer() -> None:
    allowed = {"signer", "execution", "runtime", "__main__.py"}       # CLI: live-check (Probelauf)
    bad = [f"{f.relative_to(SRC)} importiert {imp}" for f in SRC.rglob("*.py")
           if f.relative_to(SRC).parts[0] not in allowed
           for imp in imports(f) if imp.startswith("memebot.signer")]
    assert not bad, bad


def test_nothing_sends_transactions_via_rpc() -> None:
    """Kein Code ruft ``sendTransaction``/``sendRawTransaction`` auf. Senden ginge nur über Jupiter /execute."""
    offenders = [str(f.relative_to(SRC)) for f in SRC.rglob("*.py")
                 if any(w in f.read_text(encoding="utf-8") for w in ("sendTransaction", "sendRawTransaction",
                                                                     "send_transaction", "sendBundle"))]
    assert not offenders, offenders


def test_execute_only_called_from_live_executor() -> None:
    offenders = []
    for f in SRC.rglob("*.py"):
        rel = f.relative_to(SRC)
        if rel.as_posix() in ("market_data/jupiter.py", "execution/live.py"):
            continue
        if ".execute(" in f.read_text(encoding="utf-8") and "/execute" in f.read_text(encoding="utf-8"):
            offenders.append(str(rel))
    tree = ast.parse((SRC / "market_data" / "jupiter.py").read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "execute")
    first = fn.body[1] if isinstance(fn.body[0], ast.Expr) else fn.body[0]       # nach dem Docstring
    assert isinstance(first, ast.If) and "LIVE_SUBMISSION_ENABLED" in ast.unparse(first.test), \
        "execute muss als Erstes die Sende-Sperre prüfen"
    assert not offenders, offenders


def test_live_submission_disabled_until_documented_approval() -> None:
    from memebot.config import hard_limits as hl

    approval = SRC.parents[1] / "docs" / "LIVE_FREIGABE.md"
    assert hl.LIVE_SUBMISSION_ENABLED is False or approval.exists(), \
        "Live-Senden nur mit dokumentierter Freigabe (docs/LIVE_FREIGABE.md)"
