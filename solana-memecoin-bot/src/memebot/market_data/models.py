"""Normalisierte Datenmodelle. ``None`` bedeutet immer „unbekannt“ – niemals „0“ oder „sicher“."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class WindowStats:
    buys: int | None = None
    sells: int | None = None
    volume_usd: float | None = None
    price_change_pct: float | None = None
    buyers: int | None = None
    sellers: int | None = None


@dataclass(frozen=True)
class PairSnapshot:
    """Marktdaten eines Handelspaares zu einem Zeitpunkt."""

    source: str
    chain: str
    mint: str
    symbol: str | None
    name: str | None
    pair_address: str
    dex: str | None
    quote_mint: str | None
    price_usd: float | None
    price_native: float | None
    liquidity_usd: float | None      # None bei Bonding-Curve-Paaren (keine Angabe der Anbieter)
    market_cap_usd: float | None
    fdv_usd: float | None
    pair_created_at: datetime | None
    windows: dict[str, WindowStats] = field(default_factory=dict)  # "m5", "h1", …
    windows_distinct: bool = True    # False, wenn alle Fenster identisch sind (sehr junges Paar)


@dataclass(frozen=True)
class Candle:
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class PoolTrade:
    """Ein Swap in einem Pool (GeckoTerminal ``/pools/{pool}/trades``). Token = Nicht-Quote-Seite."""

    ts: datetime
    tx: str
    wallet: str
    kind: str              # buy | sell (aus Sicht des Tokens)
    mint: str              # gehandeltes Token
    token_amount: float
    usd: float
    price_usd: float       # Preis des Tokens in USD


@dataclass(frozen=True)
class SwapQuote:
    input_mint: str
    output_mint: str
    in_amount: int
    out_amount: int
    price_impact_pct: float | None
    slippage_bps: int | None
    fee_bps: int | None
    prioritization_fee_lamports: int | None
    rent_fee_lamports: int | None
    signature_fee_lamports: int | None
    router: str | None
    route_labels: tuple[str, ...]
    request_id: str | None
    in_usd: float | None
    out_usd: float | None


@dataclass(frozen=True)
class MintExtension:
    name: str
    state: dict[str, object]


@dataclass(frozen=True)
class MintInfo:
    mint: str
    program: str                  # "spl-token" | "spl-token-2022"
    decimals: int
    supply_raw: int
    mint_authority: str | None
    freeze_authority: str | None
    extensions: tuple[MintExtension, ...]


@dataclass(frozen=True)
class TokenHolding:
    address: str                  # Token-Account
    amount_raw: int


@dataclass(frozen=True)
class RugcheckSummary:
    mint: str
    score: int | None
    score_normalised: int | None
    risks: tuple[tuple[str, str], ...]   # (level, name)
    lp_locked_pct: float | None
    token_program: str | None


@dataclass(frozen=True)
class GoPlusFlags:
    """Sicherheitsflags von GoPlus. ``None`` = Feld fehlt / unbekannt."""

    mint: str
    mintable: bool | None
    freezable: bool | None
    closable: bool | None
    balance_mutable: bool | None
    metadata_mutable: bool | None
    non_transferable: bool | None
    transfer_fee_present: bool | None
    transfer_fee_upgradable: bool | None
    transfer_hook_present: bool | None
    transfer_hook_upgradable: bool | None
    default_account_state_frozen: bool | None
    default_account_state_upgradable: bool | None
    trusted_token: bool | None


@dataclass(frozen=True)
class Holder:
    token_account: str
    owner: str | None
    pct: float
    insider: bool


@dataclass(frozen=True)
class RugcheckReport:
    """Vollständiger RugCheck-Bericht (``/tokens/{mint}/report``)."""

    mint: str
    score_normalised: int | None
    rugged: bool | None
    mint_authority: str | None
    freeze_authority: str | None
    total_holders: int | None
    top_holders: tuple[Holder, ...]
    known_accounts: dict[str, str]            # Adresse -> Typ (AMM, LOCKER, CREATOR, …)
    risks: tuple[tuple[str, str], ...]        # (level, name)
    extensions: dict[str, object] | None      # token_extensions, None = klassisches SPL-Token
    transfer_fee_pct: float | None
    creator_balance_raw: int | None
    supply_raw: int | None
    insiders_detected: int | None
    metadata_mutable: bool | None
    markets: tuple[tuple[str, str, float | None], ...]   # (Typ, Pool, LP gesperrt %)
    total_market_liquidity_usd: float | None
