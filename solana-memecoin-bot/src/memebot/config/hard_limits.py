"""Unveränderliche Sicherheitsgrenzen.

Diese Werte sind absichtlich Code-Konstanten und nicht konfigurierbar. Die YAML-Konfiguration
darf nur strenger sein (siehe ``models.py``). Weder der Bot noch sein Lernsystem können diese
Werte zur Laufzeit ändern – eine Änderung erfordert eine Code-Änderung und angepasste Tests.
"""

from __future__ import annotations

from decimal import Decimal
from types import MappingProxyType
from typing import Final

# Obergrenzen (Konfiguration muss <= sein)
MAX_RISK_PER_TRADE_PCT: Final = Decimal("0.5")
MAX_RISK_PER_TRADE_EUR: Final = Decimal("2.50")
MAX_DAILY_LOSS_PCT: Final = Decimal("2.0")
MAX_WEEKLY_LOSS_PCT: Final = Decimal("5.0")
MAX_OPEN_POSITIONS: Final = 3
MAX_POSITION_EUR: Final = Decimal("40")
MAX_TOTAL_INVESTED_PCT: Final = Decimal("60")
MAX_PER_COIN_PCT: Final = Decimal("10")
MAX_SLIPPAGE_BPS: Final = 500
MAX_PRICE_IMPACT_PCT: Final = Decimal("2.0")
MAX_ROUNDTRIP_LOSS_PCT: Final = Decimal("10.0")
MAX_SECURITY_RISK_SCORE: Final = 10
MAX_NEW_TX_PER_INTENT: Final = 3
MAX_STOP_LOSS_PCT: Final = Decimal("30")      # weitester zulässiger Stop-Abstand

# Untergrenzen (Konfiguration muss >= sein)
MIN_REWARD_RISK_RATIO: Final = Decimal("1.5")
MIN_DATA_QUALITY: Final = Decimal("0.7")
MIN_INDEPENDENT_SECURITY_SOURCES: Final = 2
MIN_STOP_LOSS_PCT: Final = Decimal("3")        # engere Stops sind bei Memecoins reines Rauschen

# Feste Regeln ohne Schalter
AVERAGING_DOWN_ALLOWED: Final = False          # keine Nachkäufe in Verlustpositionen
LIVE_REQUIRES_MANUAL_UNLOCK: Final = True      # Live nur nach ausdrücklicher Freigabe
KILL_SWITCH_FORCES_PAPER: Final = True         # nach Notfall nie automatisch zurück zu Live

# Klassifizierungen, die nie automatisch gekauft werden dürfen
NEVER_AUTO_BUY: Final = frozenset({"DANGEROUS", "UNKNOWN", "WARNING"})

# Manuelle Freigabe (Plan K6): nur WARNING, nur bis zu diesem Rug-Risk-Score, Freigabe verfällt.
MANUAL_APPROVAL_CLASSES: Final = frozenset({"WARNING"})
MANUAL_APPROVAL_MAX_RISK_SCORE: Final = 30
MANUAL_APPROVAL_TTL_MIN: Final = 10

ALL: Final = MappingProxyType(
    {k: v for k, v in globals().items() if k.isupper() and k != "ALL"}
)

# ---------------------------------------------------------------- Live-Ausführung / Signer (M10)
# Senden ist im Code abgeschaltet. Umschalten nur per Code-Änderung nach deiner ausdrücklichen
# Freigabe (M12) – ein Test schlägt fehl, solange diese Freigabe nicht dokumentiert ist.
LIVE_SUBMISSION_ENABLED: Final = False

USDC_MINT: Final = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
# Programme, die eine signierte Transaktion auf oberster Ebene aufrufen darf (live verifiziert am
# 11.12.2026 an echten Jupiter-/order-Transaktionen, Router „metis“).
SIGNER_ALLOWED_PROGRAMS: Final = frozenset({
    "ComputeBudget111111111111111111111111111111",
    "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4",   # Jupiter Aggregator v6
    "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",   # SPL Token
    "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb",   # Token-2022
    "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL",  # Associated Token Account
    "11111111111111111111111111111111",              # System (nur Überweisung an eigene Konten)
})
# Jupiter-Router, die ausgeschlossen werden: RFQ/gasless (fremder Gebührenzahler, zweiter Signer)
# und Router, deren Transaktionen nicht geprüft wurden.
JUPITER_EXCLUDED_ROUTERS: Final = ("jupiterz", "dflow", "okx")
SIGNER_MAX_USDC_RAW_PER_TX: Final = 50_000_000            # 50 USDC ≥ 40 € (MAX_POSITION_EUR) bei EURUSD ≤ 1,25
SIGNER_MAX_SOL_SPEND_LAMPORTS: Final = 10_000_000         # 0,01 SOL je Tx: Gebühren + Konto-Miete
SIGNER_MAX_PRIORITY_FEE_LAMPORTS: Final = 2_000_000       # 0,002 SOL
SIGNER_MAX_COMPUTE_UNITS: Final = 1_400_000
SIGNER_MAX_TX_PER_HOUR: Final = 12
SIGNER_MAX_TX_PER_DAY: Final = 60
