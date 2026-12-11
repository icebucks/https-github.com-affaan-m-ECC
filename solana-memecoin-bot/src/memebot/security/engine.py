"""Bewertung eines Tokens aus mehreren unabhängigen Quellen (reine Funktion, ohne I/O).

Quellen: On-Chain (Solana-RPC), RugCheck (Bericht), GoPlus. Dazu kommen eigene Messwerte des
Scanners (Verkaufbarkeit, Liquiditätseinbruch, Alter).

Klassifizierung (Plan 7.2):
- UNKNOWN:   On-Chain-Kernprüfung fehlt oder weniger als ``min_sources`` Quellen erfolgreich.
- DANGEROUS: harter Ausschluss oder Risk-Score ≥ 50.
- WARNING:   Risk-Score 11–49 oder unvollständige Daten.
- SAFE:      Risk-Score ≤ 10, vollständige Daten, keine kritischen Flags.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from memebot.market_data.models import GoPlusFlags, MintInfo, RugcheckReport
from memebot.security.extensions import assess_extensions, assess_rugcheck_extensions

Classification = Literal["SAFE", "WARNING", "DANGEROUS", "UNKNOWN"]

SAFE_MAX = 10
DANGEROUS_MIN = 50
# Konten, die keine handelnden Holder sind (Pools, Bonding Curves, gesperrte Bestände).
NON_HOLDER_TYPES = frozenset({"AMM", "LOCKER"})
# Diese Markttypen verwalten ihre Liquidität programmatisch (Bonding Curve / pump AMM).
PROGRAMMATIC_MARKETS = frozenset({"pump_fun", "pump_fun_amm"})


@dataclass(frozen=True)
class SecurityInputs:
    mint: str
    onchain: MintInfo | None
    rugcheck: RugcheckReport | None
    goplus: GoPlusFlags | None
    roundtrip_loss_pct: float | None = None   # aus dem Verkaufbarkeitstest; None = unbekannt
    sellable: bool | None = None
    collapsed: bool = False
    age_min: float | None = None
    max_roundtrip_loss_pct: float = 8.0


@dataclass(frozen=True)
class Factor:
    name: str
    points: int
    detail: str


@dataclass(frozen=True)
class SecurityReport:
    mint: str
    classification: Classification
    risk_score: int
    hard_flags: list[str]
    factors: list[Factor]
    sources: dict[str, str]                 # Quelle -> ok | fehlt
    data_complete: bool
    missing: list[str]
    top10_pct: float | None = None
    total_holders: int | None = None
    notes: list[str] = field(default_factory=list)

    def auto_buy_allowed(self, max_risk_score: int) -> bool:
        return self.classification == "SAFE" and self.risk_score <= max_risk_score

    def to_json(self) -> dict[str, Any]:
        d = asdict(self)
        d["factors"] = [asdict(f) for f in self.factors]
        return d


def _top10(rc: RugcheckReport) -> tuple[float, float, list[str]]:
    """Anteil der Top-10-Holder ohne Pools/Locker, größter Einzelholder, ausgeschlossene Konten."""
    excluded: list[str] = []
    holders: list[float] = []
    for h in rc.top_holders:
        t_acc = rc.known_accounts.get(h.token_account)
        t_own = rc.known_accounts.get(h.owner or "")
        if t_acc in NON_HOLDER_TYPES or t_own in NON_HOLDER_TYPES:
            excluded.append(f"{h.token_account[:6]}:{t_acc or t_own}")
            continue
        holders.append(h.pct)
    top = sorted(holders, reverse=True)[:10]
    return sum(top), (top[0] if top else 0.0), excluded


def assess(inp: SecurityInputs, min_sources: int = 2) -> SecurityReport:  # noqa: C901 - bewusst linear
    hard: list[str] = []
    factors: list[Factor] = []
    missing: list[str] = []
    notes: list[str] = []
    oc, rc, gp = inp.onchain, inp.rugcheck, inp.goplus
    sources = {"onchain": "ok" if oc else "fehlt", "rugcheck": "ok" if rc else "fehlt",
               "goplus": "ok" if gp else "fehlt"}

    def add(name: str, points: int, detail: str) -> None:
        factors.append(Factor(name, points, detail))

    # ---------------------------------------------------------------- harte Regeln: Authorities
    if (oc and oc.mint_authority) or (rc and rc.mint_authority) or (gp and gp.mintable):
        hard.append("mint_authority_aktiv")
    if (oc and oc.freeze_authority) or (rc and rc.freeze_authority) or (gp and gp.freezable):
        hard.append("freeze_authority_aktiv")

    # ---------------------------------------------------------------- Token-2022-Erweiterungen
    verdicts = []
    if oc:
        verdicts.append(assess_extensions(oc.extensions))
    if rc:
        verdicts.append(assess_rugcheck_extensions(rc.extensions))
        if rc.transfer_fee_pct is not None and rc.transfer_fee_pct > 0:
            hard.append("transfer_fee")
    for v in verdicts:
        hard.extend(h for h in v.hard if h not in hard)
    soft_ext = sorted({s for v in verdicts for s in v.soft})
    if gp:
        for flag, name in (
            (gp.transfer_hook_present, "transfer_hook"), (gp.non_transferable, "non_transferable"),
            (gp.balance_mutable, "saldo_aenderbar"), (gp.default_account_state_frozen, "default_frozen"),
            (gp.closable, "mint_schliessbar"),
        ):
            if flag and name not in hard:
                hard.append(name)
        if gp.transfer_fee_present and "transfer_fee" not in hard:
            hard.append("transfer_fee")
        if gp.transfer_fee_upgradable or gp.transfer_hook_upgradable or gp.default_account_state_upgradable:
            soft_ext.append("goplus:aufruestbare_erweiterung")
    for s in soft_ext:
        if s.endswith("metadaten_aenderbar"):
            continue  # separat bewertet
        add("erweiterung", 15, s)  # > SAFE-Grenze: unbekannt/aufrüstbar ist nie SAFE

    # ---------------------------------------------------------------- eigene Messungen
    if inp.sellable is False:
        hard.append("nicht_verkaufbar")
    elif inp.sellable is None:
        missing.append("verkaufbarkeit")
    if inp.roundtrip_loss_pct is not None:
        if inp.roundtrip_loss_pct > inp.max_roundtrip_loss_pct:
            hard.append("roundtrip_verlust_ueber_limit")
        elif inp.roundtrip_loss_pct > inp.max_roundtrip_loss_pct / 2:
            add("roundtrip", 5, f"Roundtrip-Verlust {inp.roundtrip_loss_pct:.1f} %")
    if inp.collapsed:
        hard.append("liquiditaet_oder_preis_eingebrochen")
    if inp.age_min is not None:
        if inp.age_min < 30:
            add("alter", 5, f"Paar erst {inp.age_min:.0f} min alt")
        elif inp.age_min < 60:
            add("alter", 3, f"Paar erst {inp.age_min:.0f} min alt")

    # ---------------------------------------------------------------- RugCheck-Bericht
    top10 = None
    if rc:
        if rc.rugged:
            hard.append("rugcheck:rugged")
        for level, name in rc.risks:
            if level.lower() == "danger":
                hard.append(f"rugcheck:{name}")
        warns = [n for lv, n in rc.risks if lv.lower() == "warn"]
        if warns:
            add("rugcheck_warnungen", min(12, 3 * len(warns)), ", ".join(warns))
        if rc.top_holders:
            top10, largest, excluded = _top10(rc)
            if excluded:
                notes.append("ausgeschlossen (Pool/Locker): " + ", ".join(excluded))
            for limit, pts in ((50, 40), (30, 25), (20, 12), (15, 6)):
                if top10 > limit:
                    add("top10_konzentration", pts, f"Top-10-Holder halten {top10:.1f} %")
                    break
            if largest > 10:
                add("einzelholder", 15, f"größter Holder {largest:.1f} %")
            elif largest > 5:
                add("einzelholder", 5, f"größter Holder {largest:.1f} %")
            if any(h.insider for h in rc.top_holders):
                add("insider_holder", 20, "RugCheck markiert Top-Holder als Insider")
        else:
            missing.append("holder_verteilung")
        if rc.insiders_detected:
            add("insider_netzwerk", 25, f"{rc.insiders_detected} Insider-Wallets erkannt")
        if rc.creator_balance_raw and rc.supply_raw:
            pct = rc.creator_balance_raw / rc.supply_raw * 100
            if pct > 5:
                add("creator_bestand", 10, f"Creator hält {pct:.1f} %")
        if rc.total_holders is not None and rc.total_holders < 100:
            add("wenige_holder", 8, f"nur {rc.total_holders} Holder")
        for mtype, pool, locked in rc.markets[:1]:  # Hauptmarkt
            if mtype not in PROGRAMMATIC_MARKETS and (locked is None or locked < 90):
                shown = "?" if locked is None else f"{locked:.0f}"
                add("lp_nicht_gesperrt", 15, f"{mtype} {pool[:6]}: LP gesperrt {shown} %")
        if rc.metadata_mutable:
            add("metadaten_aenderbar", 5, "Metadaten können geändert werden")
    else:
        missing.append("holder_verteilung")
    if not rc or rc.metadata_mutable is None:
        if any(s.endswith("metadaten_aenderbar") for s in soft_ext) or (gp and gp.metadata_mutable):
            add("metadaten_aenderbar", 5, "Metadaten können geändert werden")

    # ---------------------------------------------------------------- Quellen-Abgleich
    if oc and rc and (bool(oc.mint_authority) != bool(rc.mint_authority)
                      or bool(oc.freeze_authority) != bool(rc.freeze_authority)):
        add("quellen_abweichung", 10, "On-Chain und RugCheck widersprechen sich bei Authorities")
    if oc and gp and gp.mintable is not None and bool(oc.mint_authority) != gp.mintable:
        add("quellen_abweichung", 10, "On-Chain und GoPlus widersprechen sich (mintable)")

    # ---------------------------------------------------------------- Ergebnis
    ok_sources = sum(1 for v in sources.values() if v == "ok")
    if not oc:
        missing.append("onchain")
    data_complete = not missing
    score = 100 if hard else min(99, sum(f.points for f in factors))
    cls: Classification
    if hard:
        cls = "DANGEROUS"          # ein harter Befund reicht – auch bei lückenhaften Daten
    elif oc is None or ok_sources < min_sources:
        cls = "UNKNOWN"
    elif score >= DANGEROUS_MIN:
        cls = "DANGEROUS"
    elif score > SAFE_MAX or not data_complete:
        cls = "WARNING"
    else:
        cls = "SAFE"
    return SecurityReport(
        mint=inp.mint, classification=cls, risk_score=score, hard_flags=hard, factors=factors,
        sources=sources, data_complete=data_complete, missing=missing, top10_pct=top10,
        total_holders=rc.total_holders if rc else None, notes=notes,
    )
