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
