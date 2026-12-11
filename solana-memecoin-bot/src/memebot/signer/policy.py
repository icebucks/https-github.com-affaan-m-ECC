"""Prüfregeln des Signers. Reine Funktionen, keine Netzwerkzugriffe.

Grundsatz: Was nicht ausdrücklich erlaubt und eindeutig prüfbar ist, wird abgelehnt.
Programme, die Jupiter intern aufruft (CPI), prüft die Simulation über die Salden der eigenen
Wallet, nicht die statische Prüfung.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Literal

from solders.message import MessageV0
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction

from memebot.config import hard_limits as hl

COMPUTE_BUDGET = "ComputeBudget111111111111111111111111111111"
JUPITER = "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4"
TOKEN = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"  # noqa: S105 (Program-ID)
TOKEN_2022 = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"  # noqa: S105 (Program-ID)
ATA_PROGRAM = "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL"
SYSTEM = "11111111111111111111111111111111"
WSOL = "So11111111111111111111111111111111111111112"
DEFAULT_CU_LIMIT = 200_000

# SPL-Token: nur WSOL-Verwaltung auf oberster Ebene. Transfer (3/12), Approve (4/13), SetAuthority (6),
# MintTo, Burn, Freeze … sind verboten.
TOKEN_SYNC_NATIVE, TOKEN_CLOSE_ACCOUNT = 17, 9
ATA_CREATE, ATA_CREATE_IDEMPOTENT = 0, 1
SYSTEM_TRANSFER = 2
CB_SET_LIMIT, CB_SET_PRICE, CB_SET_LOADED_DATA = 2, 3, 4


@dataclass(frozen=True)
class SwapIntent:
    """Was der Bot tun will. Kauf: USDC → Token. Verkauf: Token → USDC (E3: freies Kapital in USDC)."""

    side: Literal["buy", "sell"]
    mint: str
    in_amount: int          # kleinste Einheit des Input-Tokens
    min_out: int            # kleinste Einheit des Output-Tokens (Jupiter otherAmountThreshold)

    @property
    def input_mint(self) -> str:
        return hl.USDC_MINT if self.side == "buy" else self.mint

    @property
    def output_mint(self) -> str:
        return self.mint if self.side == "buy" else hl.USDC_MINT

    @classmethod
    def from_json(cls, d: dict[str, Any]) -> SwapIntent:
        side = d.get("side")
        if side not in ("buy", "sell"):
            raise ValueError("side muss buy oder sell sein")
        return cls(side, str(d["mint"]), int(d["in_amount"]), int(d["min_out"]))

    def to_json(self) -> dict[str, Any]:
        return {"side": self.side, "mint": self.mint, "in_amount": self.in_amount, "min_out": self.min_out}


def check_intent(intent: SwapIntent) -> list[str]:
    v: list[str] = []
    if intent.mint in (hl.USDC_MINT, WSOL):
        v.append("intent: Token darf nicht USDC/SOL sein")
    if intent.in_amount <= 0 or intent.min_out <= 0:
        v.append("intent: Beträge müssen > 0 sein")
    if intent.side == "buy" and intent.in_amount > hl.SIGNER_MAX_USDC_RAW_PER_TX:
        v.append(f"intent: Kaufbetrag {intent.in_amount} > Grenze {hl.SIGNER_MAX_USDC_RAW_PER_TX} (USDC-Rohwert)")
    try:
        Pubkey.from_string(intent.mint)
    except ValueError:
        v.append("intent: Mint ungültig")
    return v


def ata(owner: Pubkey, mint: Pubkey, token_program: str = TOKEN) -> Pubkey:
    return Pubkey.find_program_address(
        [bytes(owner), bytes(Pubkey.from_string(token_program)), bytes(mint)], Pubkey.from_string(ATA_PROGRAM))[0]


def static_check(tx: VersionedTransaction, owner: Pubkey) -> list[str]:
    """Prüfungen, die ohne Lookup-Tabellen möglich sind (Programm-IDs liegen immer in den statischen Keys)."""
    v: list[str] = []
    m = tx.message
    if not isinstance(m, MessageV0):
        v.append("nur Versioned (v0) Transaktionen von Jupiter werden akzeptiert")
    keys = [str(k) for k in m.account_keys]
    if m.header.num_required_signatures != 1:
        v.append(f"genau ein Signer erlaubt (gefunden: {m.header.num_required_signatures})")
    if not keys or keys[0] != str(owner):
        v.append("Gebührenzahler muss die eigene Wallet sein")
    cu_limit: int | None = None
    cu_price = 0
    for i, ix in enumerate(m.instructions):
        prog = keys[ix.program_id_index] if ix.program_id_index < len(keys) else "?"
        if prog not in hl.SIGNER_ALLOWED_PROGRAMS:
            v.append(f"ix{i}: Programm {prog} nicht erlaubt")
            continue
        data = bytes(ix.data)
        if prog == COMPUTE_BUDGET:
            if not data:
                v.append(f"ix{i}: leere ComputeBudget-Anweisung")
            elif data[0] == CB_SET_LIMIT and len(data) >= 5:
                cu_limit = int.from_bytes(data[1:5], "little")
            elif data[0] == CB_SET_PRICE and len(data) >= 9:
                cu_price = int.from_bytes(data[1:9], "little")
            elif data[0] == CB_SET_LOADED_DATA and len(data) >= 5:
                pass
            else:
                v.append(f"ix{i}: ComputeBudget-Anweisung {data[0]} nicht erlaubt")
    limit = cu_limit if cu_limit is not None else hl.SIGNER_MAX_COMPUTE_UNITS
    if limit > hl.SIGNER_MAX_COMPUTE_UNITS:
        v.append(f"Compute-Limit {limit} > {hl.SIGNER_MAX_COMPUTE_UNITS}")
    prio = math.ceil(cu_price * limit / 1_000_000)
    if prio > hl.SIGNER_MAX_PRIORITY_FEE_LAMPORTS:
        v.append(f"Priority-Fee {prio} Lamports > {hl.SIGNER_MAX_PRIORITY_FEE_LAMPORTS}")
    return v


def resolve_keys(tx: VersionedTransaction, loaded: dict[str, Any] | None) -> list[str] | None:
    """Vollständige Account-Liste: statisch + geladen (schreibbar, dann nur-lesend), wie die Laufzeit sie bildet."""
    keys = [str(k) for k in tx.message.account_keys]
    lookups = getattr(tx.message, "address_table_lookups", [])
    if not lookups:
        return keys
    if not loaded or "writable" not in loaded or "readonly" not in loaded:
        return None
    n_w = sum(len(lu.writable_indexes) for lu in lookups)
    n_r = sum(len(lu.readonly_indexes) for lu in lookups)
    if len(loaded["writable"]) != n_w or len(loaded["readonly"]) != n_r:
        return None
    return keys + [str(a) for a in loaded["writable"]] + [str(a) for a in loaded["readonly"]]


def account_check(tx: VersionedTransaction, owner: Pubkey, keys: list[str]) -> list[str]:
    """Regeln für System-/Token-/ATA-Anweisungen auf Account-Ebene (braucht aufgelöste Lookup-Tabellen)."""
    v: list[str] = []
    me = str(owner)
    own_wsol = {str(ata(owner, Pubkey.from_string(WSOL), TOKEN)), str(ata(owner, Pubkey.from_string(WSOL), TOKEN_2022))}

    def acc(ix_accounts: bytes, j: int) -> str | None:
        if j >= len(ix_accounts) or ix_accounts[j] >= len(keys):
            return None
        return keys[ix_accounts[j]]

    for i, ix in enumerate(tx.message.instructions):
        prog = keys[ix.program_id_index]
        data, accs = bytes(ix.data), bytes(ix.accounts)
        if prog == ATA_PROGRAM:
            kind = data[0] if data else ATA_CREATE
            if kind not in (ATA_CREATE, ATA_CREATE_IDEMPOTENT):
                v.append(f"ix{i}: ATA-Anweisung {kind} nicht erlaubt")
            elif acc(accs, 0) != me or acc(accs, 2) != me:
                v.append(f"ix{i}: Token-Konto muss für und von der eigenen Wallet angelegt werden")
        elif prog in (TOKEN, TOKEN_2022):
            kind = data[0] if data else -1
            if kind == TOKEN_SYNC_NATIVE:
                if acc(accs, 0) not in own_wsol:
                    v.append(f"ix{i}: SyncNative nur für das eigene WSOL-Konto")
            elif kind == TOKEN_CLOSE_ACCOUNT:
                if acc(accs, 1) != me or acc(accs, 2) != me:
                    v.append(f"ix{i}: CloseAccount nur mit Guthaben-Rückfluss an die eigene Wallet")
            else:
                v.append(f"ix{i}: Token-Anweisung {kind} nicht erlaubt (z. B. Transfer/Approve/SetAuthority)")
        elif prog == SYSTEM:
            kind = int.from_bytes(data[:4], "little") if len(data) >= 4 else -1
            if kind != SYSTEM_TRANSFER or len(data) < 12:
                v.append(f"ix{i}: System-Anweisung {kind} nicht erlaubt")
            elif acc(accs, 0) != me or acc(accs, 1) not in own_wsol:
                v.append(f"ix{i}: SOL-Überweisung nur an das eigene WSOL-Konto")
            elif int.from_bytes(data[4:12], "little") > hl.SIGNER_MAX_SOL_SPEND_LAMPORTS:
                v.append(f"ix{i}: SOL-Überweisung zu groß")
    return v


def _token_map(entries: list[dict[str, Any]]) -> dict[int, tuple[str, str, int]]:
    out: dict[int, tuple[str, str, int]] = {}
    for e in entries:
        out[int(e["accountIndex"])] = (str(e.get("owner")), str(e["mint"]), int(e["uiTokenAmount"]["amount"]))
    return out


def owner_deltas(pre_entries: list[dict[str, Any]], post_entries: list[dict[str, Any]],
                 owner: str) -> tuple[dict[str, int], list[int]]:
    """Änderung der Token-Bestände von ``owner`` je Mint und Konten, die ihm danach nicht mehr gehören."""
    pre, post = _token_map(pre_entries), _token_map(post_entries)
    deltas: dict[str, int] = {}
    moved: list[int] = []
    for idx in sorted(set(pre) | set(post)):
        p_owner, p_mint, p_amt = pre.get(idx, ("", "", 0))
        q_owner, q_mint, q_amt = post.get(idx, (p_owner, p_mint, 0))
        if p_owner == owner and idx in post and q_owner != owner:
            moved.append(idx)
        if owner in (p_owner, q_owner):
            mint = q_mint or p_mint
            delta = (q_amt if q_owner == owner else 0) - (p_amt if p_owner == owner else 0)
            deltas[mint] = deltas.get(mint, 0) + delta
    return deltas, moved


@dataclass(frozen=True)
class SimSummary:
    sol_spent_lamports: int
    deltas: dict[str, int]         # Mint -> Änderung der eigenen Bestände (Rohwert)
    units: int | None

    def to_json(self) -> dict[str, Any]:
        return {"sol_spent_lamports": self.sol_spent_lamports, "deltas": self.deltas, "units": self.units}


def simulation_check(value: dict[str, Any], owner: Pubkey, intent: SwapIntent,
                     keys: list[str]) -> tuple[list[str], SimSummary | None]:
    """Prüft das Simulationsergebnis gegen die Absicht. Fehlende Felder führen zur Ablehnung."""
    me = str(owner)
    if value.get("err") is not None:
        return [f"Simulation fehlgeschlagen: {value['err']}"], None
    need = ("preBalances", "postBalances", "preTokenBalances", "postTokenBalances", "accounts")
    if any(value.get(k) is None for k in need):
        return ["Simulation ohne Saldenangaben – Prüfung nicht möglich"], None
    v: list[str] = []
    if keys[0] != me:
        v.append("Gebührenzahler ist nicht die eigene Wallet")
    sol_spent = int(value["preBalances"][0]) - int(value["postBalances"][0])
    if sol_spent > hl.SIGNER_MAX_SOL_SPEND_LAMPORTS:
        v.append(f"SOL-Abfluss {sol_spent} Lamports > {hl.SIGNER_MAX_SOL_SPEND_LAMPORTS}")
    acc0 = value["accounts"][0] if value["accounts"] else None
    if not acc0 or acc0.get("owner") != SYSTEM or (acc0.get("data") or ["", ""])[0] not in ("", None):
        v.append("eigene Wallet wäre nach der Transaktion verändert (Owner/Daten)")
    deltas, moved = owner_deltas(value["preTokenBalances"], value["postTokenBalances"], me)
    for idx in moved:
        v.append(f"Token-Konto {keys[idx] if idx < len(keys) else idx} wechselt den Besitzer")
    spent_in = -deltas.get(intent.input_mint, 0)
    got_out = deltas.get(intent.output_mint, 0)
    if spent_in > intent.in_amount:
        v.append(f"Input-Abfluss {spent_in} > geplant {intent.in_amount}")
    if got_out < intent.min_out:
        v.append(f"Output-Zufluss {got_out} < Minimum {intent.min_out}")
    for mint, d in deltas.items():
        if d < 0 and mint != intent.input_mint:
            v.append(f"unerwarteter Abfluss von {mint}: {d}")
    return v, SimSummary(sol_spent, deltas, value.get("unitsConsumed"))
