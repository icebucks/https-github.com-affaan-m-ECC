"""Token-2022-Erweiterungen: Allowlist und Bewertung.

pump.fun-Tokens sind Token-2022 mit ``metadataPointer`` und ``tokenMetadata`` (verifiziert in M2).
Jede Erweiterung, die hier nicht ausdrücklich als harmlos gilt, wird mindestens als Warnung
bewertet. Erweiterungen, mit denen ein Ersteller Bestände einfrieren, einziehen, besteuern oder
Transfers blockieren kann, sind ein harter Ausschluss.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from memebot.market_data.models import MintExtension

# Rein beschreibende Erweiterungen (Metadaten, Gruppen) – kein Einfluss auf Transfers.
HARMLESS = frozenset({
    "metadataPointer", "tokenMetadata", "groupPointer", "groupMemberPointer",
    "tokenGroup", "tokenGroupMember", "immutableOwner",
})

NULL_ADDRESSES = frozenset({None, "", "11111111111111111111111111111111"})


@dataclass(frozen=True)
class ExtensionVerdict:
    hard: list[str]       # harte Ausschlüsse
    soft: list[str]       # Warnungen (fließen in den Risk-Score)


def _addr(state: dict[str, Any], *keys: str) -> str | None:
    for k in keys:
        v = state.get(k)
        if v not in NULL_ADDRESSES:
            return str(v)
    return None


def _fee_bps(state: dict[str, Any]) -> int | None:
    vals: list[int] = []
    for k in ("newerTransferFee", "olderTransferFee"):
        fee = state.get(k)
        if isinstance(fee, dict) and fee.get("transferFeeBasisPoints") is not None:
            vals.append(int(fee["transferFeeBasisPoints"]))
    return max(vals) if vals else None


def assess_extension(name: str, state: dict[str, Any]) -> tuple[str | None, str | None]:
    """Liefert (harter Grund, weicher Grund) für eine Erweiterung."""
    if name in HARMLESS:
        if name in ("metadataPointer", "tokenMetadata") and _addr(state, "authority", "updateAuthority"):
            return None, f"{name}:metadaten_aenderbar"
        return None, None
    if name == "permanentDelegate":
        return ("permanent_delegate", None) if _addr(state, "delegate") else (None, None)
    if name == "transferHook":
        if _addr(state, "programId"):
            return "transfer_hook", None
        return (None, "transfer_hook_aktivierbar") if _addr(state, "authority") else (None, None)
    if name == "transferFeeConfig":
        bps = _fee_bps(state)
        if bps is None:
            return "transfer_fee_unbekannt", None
        if bps > 0:
            return f"transfer_fee_{bps}bps", None
        auth = _addr(state, "transferFeeConfigAuthority")
        return (None, "transfer_fee_erhoehbar") if auth else (None, None)
    if name == "defaultAccountState":
        st = str(state.get("accountState", "")).lower()
        return ("default_frozen", None) if st != "initialized" else (None, None)
    if name == "nonTransferable":
        return "non_transferable", None
    if name == "mintCloseAuthority":
        return ("mint_schliessbar", None) if _addr(state, "closeAuthority") else (None, None)
    if name == "pausableConfig":
        return ("pausierbar", None) if _addr(state, "authority") or state.get("paused") else (None, None)
    if name in ("confidentialTransferMint", "confidentialTransferFeeConfig"):
        return "vertrauliche_transfers", None
    return None, f"unbekannte_erweiterung:{name}"


def assess_extensions(exts: tuple[MintExtension, ...]) -> ExtensionVerdict:
    hard: list[str] = []
    soft: list[str] = []
    for e in exts:
        h, s = assess_extension(e.name, dict(e.state))
        if h:
            hard.append(h)
        if s:
            soft.append(s)
    return ExtensionVerdict(hard=hard, soft=soft)


def assess_rugcheck_extensions(exts: dict[str, object] | None) -> ExtensionVerdict:
    """RugCheck liefert alle Erweiterungen als Schlüssel; ``None``/``False`` = nicht gesetzt."""
    if not exts:
        return ExtensionVerdict([], [])
    present: list[MintExtension] = []
    for name, val in exts.items():
        if val in (None, False):
            continue
        state = val if isinstance(val, dict) else {}
        present.append(MintExtension(name, state))
    return assess_extensions(tuple(present))
