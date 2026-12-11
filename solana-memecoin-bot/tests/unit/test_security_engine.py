"""Security Engine: jede harte Regel, Klassifizierungsgrenzen, echter Testkorpus (RugCheck 11.12.2026)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from memebot.market_data.goplus import parse_flags
from memebot.market_data.models import GoPlusFlags, Holder, MintExtension, MintInfo, RugcheckReport
from memebot.market_data.rugcheck import parse_report
from memebot.security.engine import SecurityInputs, assess
from memebot.security.extensions import assess_extension

FIX = Path(__file__).resolve().parents[1] / "fixtures"
M = "Mint1111"


def mint(**kw: object) -> MintInfo:
    base = MintInfo(M, "spl-token-2022", 6, 10**15, None, None, (
        MintExtension("metadataPointer", {"authority": None, "metadataAddress": M}),
        MintExtension("tokenMetadata", {"updateAuthority": None, "mint": M}),
    ))
    return replace(base, **kw)  # type: ignore[arg-type]


def rc(**kw: object) -> RugcheckReport:
    holders = tuple(Holder(f"acc{i}", f"own{i}", 1.0, False) for i in range(10))
    base = RugcheckReport(
        mint=M, score_normalised=1, rugged=False, mint_authority=None, freeze_authority=None,
        total_holders=800, top_holders=(Holder("poolacc", "poolown", 40.0, False), *holders),
        known_accounts={"poolacc": "AMM"}, risks=(), extensions=None, transfer_fee_pct=0.0,
        creator_balance_raw=0, supply_raw=10**15, insiders_detected=0, metadata_mutable=False,
        markets=(("pump_fun_amm", "pool", 100.0),), total_market_liquidity_usd=80_000,
    )
    return replace(base, **kw)  # type: ignore[arg-type]


def gp(**kw: object) -> GoPlusFlags:
    base = GoPlusFlags(M, False, False, False, False, False, False, False, False, False, False, False,
                       False, None)
    return replace(base, **kw)  # type: ignore[arg-type]


def inputs(**kw: object) -> SecurityInputs:
    base = SecurityInputs(mint=M, onchain=mint(), rugcheck=rc(), goplus=gp(), roundtrip_loss_pct=2.0,
                          sellable=True, collapsed=False, age_min=180)
    return replace(base, **kw)  # type: ignore[arg-type]


def test_clean_token_is_safe() -> None:
    r = assess(inputs())
    assert (r.classification, r.risk_score, r.hard_flags) == ("SAFE", 0, [])
    assert r.auto_buy_allowed(10)
    assert r.top10_pct == pytest.approx(10.0)         # Pool (40 %) ausgeschlossen
    assert any("AMM" in n for n in r.notes)


# ------------------------------------------------------------------ jede harte Regel
@pytest.mark.parametrize(("change", "flag"), [
    ({"onchain": mint(mint_authority="Auth")}, "mint_authority_aktiv"),
    ({"onchain": mint(freeze_authority="Auth")}, "freeze_authority_aktiv"),
    ({"goplus": gp(mintable=True)}, "mint_authority_aktiv"),
    ({"goplus": gp(freezable=True)}, "freeze_authority_aktiv"),
    ({"rugcheck": rc(mint_authority="Auth")}, "mint_authority_aktiv"),
    ({"onchain": mint(extensions=(MintExtension("permanentDelegate", {"delegate": "D"}),))}, "permanent_delegate"),
    ({"onchain": mint(extensions=(MintExtension("transferHook", {"programId": "P", "authority": None}),))},
     "transfer_hook"),
    ({"onchain": mint(extensions=(MintExtension("transferFeeConfig", {
        "newerTransferFee": {"transferFeeBasisPoints": 100}, "olderTransferFee": {"transferFeeBasisPoints": 0},
    }),))}, "transfer_fee_100bps"),
    ({"onchain": mint(extensions=(MintExtension("defaultAccountState", {"accountState": "frozen"}),))},
     "default_frozen"),
    ({"onchain": mint(extensions=(MintExtension("nonTransferable", {}),))}, "non_transferable"),
    ({"onchain": mint(extensions=(MintExtension("mintCloseAuthority", {"closeAuthority": "C"}),))},
     "mint_schliessbar"),
    ({"onchain": mint(extensions=(MintExtension("pausableConfig", {"authority": "A", "paused": False}),))},
     "pausierbar"),
    ({"goplus": gp(transfer_hook_present=True)}, "transfer_hook"),
    ({"goplus": gp(balance_mutable=True)}, "saldo_aenderbar"),
    ({"goplus": gp(default_account_state_frozen=True)}, "default_frozen"),
    ({"rugcheck": rc(transfer_fee_pct=5.0)}, "transfer_fee"),
    ({"rugcheck": rc(rugged=True)}, "rugcheck:rugged"),
    ({"rugcheck": rc(risks=(("danger", "Large Amount of LP Unlocked"),))}, "rugcheck:Large Amount of LP Unlocked"),
    ({"sellable": False, "roundtrip_loss_pct": None}, "nicht_verkaufbar"),
    ({"roundtrip_loss_pct": 9.0}, "roundtrip_verlust_ueber_limit"),
    ({"collapsed": True}, "liquiditaet_oder_preis_eingebrochen"),
])
def test_hard_rules(change: dict[str, object], flag: str) -> None:
    r = assess(inputs(**change))
    assert flag in r.hard_flags
    assert (r.classification, r.risk_score) == ("DANGEROUS", 100)
    assert not r.auto_buy_allowed(10)


def test_hard_rule_wins_even_with_missing_sources() -> None:
    r = assess(inputs(rugcheck=None, goplus=None, onchain=mint(freeze_authority="F")))
    assert r.classification == "DANGEROUS"


# ------------------------------------------------------------------ fehlende Daten
def test_missing_onchain_is_unknown() -> None:
    assert assess(inputs(onchain=None)).classification == "UNKNOWN"


def test_single_source_is_unknown() -> None:
    assert assess(inputs(rugcheck=None, goplus=None)).classification == "UNKNOWN"


def test_missing_holders_is_warning_not_safe() -> None:
    r = assess(inputs(rugcheck=None))
    assert r.classification == "WARNING" and "holder_verteilung" in r.missing


def test_unknown_sellability_is_not_safe() -> None:
    r = assess(inputs(sellable=None, roundtrip_loss_pct=None))
    assert r.classification == "WARNING" and not r.data_complete


# ------------------------------------------------------------------ weiche Faktoren / Grenzen
def test_concentration_scores() -> None:
    whales = (Holder("w1", "o1", 30.0, False), Holder("w2", "o2", 25.0, False))
    r = assess(inputs(rugcheck=rc(top_holders=whales)))
    names = {f.name for f in r.factors}
    assert {"top10_konzentration", "einzelholder"} <= names
    assert r.risk_score == 55 and r.classification == "DANGEROUS"


def test_insider_network_makes_warning() -> None:
    r = assess(inputs(rugcheck=rc(insiders_detected=4)))
    assert r.risk_score == 25 and r.classification == "WARNING"


def test_unlocked_lp_on_normal_amm() -> None:
    r = assess(inputs(rugcheck=rc(markets=(("raydium", "pool", 0.0),))))
    assert any(f.name == "lp_nicht_gesperrt" for f in r.factors)
    assert r.classification == "WARNING"


def test_source_disagreement_is_penalised_and_strictest_wins() -> None:
    r = assess(inputs(goplus=gp(mintable=True)))
    assert "mint_authority_aktiv" in r.hard_flags


def test_unknown_extension_is_warning() -> None:
    r = assess(inputs(onchain=mint(extensions=(MintExtension("someNewThing", {}),))))
    assert r.classification == "WARNING"
    assert any("unbekannte_erweiterung" in f.detail for f in r.factors)


@pytest.mark.parametrize(("name", "state", "hard"), [
    ("permanentDelegate", {"delegate": None}, None),
    ("transferHook", {"programId": None, "authority": None}, None),
    ("transferFeeConfig", {"newerTransferFee": {"transferFeeBasisPoints": 0}}, None),
    ("transferFeeConfig", {}, "transfer_fee_unbekannt"),
    ("defaultAccountState", {"accountState": "initialized"}, None),
    ("mintCloseAuthority", {"closeAuthority": "11111111111111111111111111111111"}, None),
    ("confidentialTransferMint", {}, "vertrauliche_transfers"),
])
def test_extension_states(name: str, state: dict[str, object], hard: str | None) -> None:
    assert assess_extension(name, state)[0] == hard


def test_safe_boundary() -> None:
    # 10 Punkte = noch SAFE, 11 = WARNING
    r10 = assess(inputs(age_min=20, rugcheck=rc(top_holders=(Holder("a", "o", 6.0, False),))))
    assert r10.risk_score == 10 and r10.classification == "SAFE"
    r11 = assess(inputs(age_min=20, rugcheck=rc(top_holders=(Holder("a", "o", 6.0, False),),
                                               total_holders=99)))
    assert r11.classification == "WARNING"


# ------------------------------------------------------------------ echter Korpus
def _real(name: str) -> RugcheckReport:
    d = json.loads((FIX / f"rugcheck_report_{name}.json").read_text())
    return parse_report(d["mint"], d)


def test_corpus_pumpamm_low_liquidity_is_dangerous() -> None:
    # PQC: Kandidat am 10.12., einen Tag später Liquidität ~1.400 $ -> RugCheck "danger"
    r = assess(inputs(rugcheck=_real("pumpamm")))
    assert r.classification == "DANGEROUS" and "rugcheck:Low Liquidity" in r.hard_flags


def test_corpus_meteora_pool_is_excluded_from_concentration() -> None:
    rep = _real("meteora")
    assert rep.top_holders[0].pct == pytest.approx(65.0, abs=0.1)
    r = assess(inputs(rugcheck=rep))
    assert r.top10_pct is not None and r.top10_pct < 35          # 65 %-Pool nicht mitgezählt
    assert r.classification == "WARNING"                          # Low Liquidity (warn) + Verteilung


def test_corpus_bonding_curve_few_holders() -> None:
    rep = _real("bondingcurve")
    assert rep.total_holders == 5 and rep.extensions is not None
    r = assess(inputs(rugcheck=rep, age_min=5))
    assert r.classification == "WARNING"
    assert {"wenige_holder", "alter"} <= {f.name for f in r.factors}


def test_corpus_goplus_fixture_parses_clean() -> None:
    d = json.loads((FIX / "goplus_token_security.json").read_text())
    mint_addr, entry = next(iter(d["result"].items()))
    flags = parse_flags(mint_addr, entry)
    assert flags.mintable is False and flags.freezable is False
