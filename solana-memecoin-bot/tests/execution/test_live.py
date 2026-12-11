"""Live-Pfad ohne Senden: Order → Signer → (gesperrtes) Execute, Bestätigung, Buchung, Recovery, Abgleich."""

from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from scanner_fakes import Clock, FakePairs, snap
from sqlalchemy import select
from trading_fakes import Prices, no_sleep

from memebot.app import AppContext
from memebot.config import hard_limits as hl
from memebot.database import state
from memebot.database.models import Incident, MarketSnapshot, Order, OrderEvent, Position, Token
from memebot.execution.live import LiveExecutor, confirm
from memebot.execution.orders import create_order, transition
from memebot.execution.paper import EurRates, Fill
from memebot.execution.reconcile import Reconciler, compare, recover_live_orders
from memebot.market_data.jupiter import Jupiter, LiveSubmissionDisabled, OrderTx, parse_order_tx
from memebot.signer import keystore
from memebot.signer.client import Signed, SignerClient, SignerUnavailable
from memebot.signer.policy import SwapIntent
from memebot.trading.engine import EntrySignal, TradingEngine

FIX = Path(__file__).parent.parent / "fixtures"
ORDER = json.loads((FIX / "jupiter_order_tx_metis.json").read_text())
RFQ = json.loads((FIX / "jupiter_order_tx_rfq.json").read_text())
OWNER = ORDER["taker"]
BONK = ORDER["outputMint"]


class FakeOrders:
    def __init__(self, order: dict[str, Any] = ORDER, submit: bool = False) -> None:
        self.order, self.submit = order, submit
        self.executed: list[tuple[str, str]] = []

    async def order_tx(self, input_mint: str, output_mint: str, amount_raw: int, taker: str,
                       slippage_bps: int | None = None) -> OrderTx | None:
        return parse_order_tx(self.order)

    async def execute(self, signed_tx_b64: str, request_id: str) -> dict[str, Any]:
        if not self.submit:
            raise LiveSubmissionDisabled("gesperrt")
        self.executed.append((signed_tx_b64, request_id))
        return {}


class FakeSigner:
    pubkey = OWNER

    def __init__(self, ok: bool = True) -> None:
        self.ok = ok
        self.intents: list[SwapIntent] = []

    async def sign_swap(self, tx_b64: str, intent: SwapIntent) -> Signed:
        self.intents.append(intent)
        if not self.ok:
            return Signed(False, ("Input-Abfluss zu hoch",), None, None, {})
        return Signed(True, (), "c2lnbmVk", "SIG1", {"sol_spent_lamports": 7000})


def meta(owner: str, usdc_out: int, token_in: int, err: Any = None) -> dict[str, Any]:
    def tb(i: int, mint: str, amt: int) -> dict[str, Any]:
        return {"accountIndex": i, "mint": mint, "owner": owner, "uiTokenAmount": {"amount": str(amt)}}
    return {"err": err, "fee": 7000, "preTokenBalances": [tb(1, hl.USDC_MINT, 5_000_000)],
            "postTokenBalances": [tb(1, hl.USDC_MINT, 5_000_000 - usdc_out), tb(2, BONK, token_in)]}


class FakeChain:
    def __init__(self, statuses: list[dict[str, Any] | None], m: dict[str, Any] | None = None) -> None:
        self.statuses, self.m = statuses, m

    async def get_signature_statuses(self, signatures: list[str]) -> list[dict[str, Any] | None]:
        st = self.statuses.pop(0) if len(self.statuses) > 1 else self.statuses[0]
        return [st for _ in signatures]

    async def get_transaction_meta(self, signature: str) -> dict[str, Any] | None:
        return self.m

    async def get_token_balances(self, owner: str) -> dict[str, int]:
        return dict(self.m or {})


def live(ctx: AppContext, orders: FakeOrders | None = None, signer: FakeSigner | None = None,
         chain: FakeChain | None = None) -> LiveExecutor:
    return LiveExecutor(ctx.config, orders or FakeOrders(), signer or FakeSigner(),
                        chain or FakeChain([None]), EurRates(Prices(), Clock()), sleep=no_sleep)


# ------------------------------------------------------------------ Senden ist gesperrt
def test_submission_is_disabled_in_code() -> None:
    assert hl.LIVE_SUBMISSION_ENABLED is False


async def test_jupiter_execute_refuses_without_network() -> None:
    j = Jupiter()
    try:
        with pytest.raises(LiveSubmissionDisabled):
            await j.execute("c2lnbmVk", "req")
    finally:
        await j.aclose()


async def test_swap_signs_but_never_sends(ctx: AppContext) -> None:
    signer = FakeSigner()
    fill = await live(ctx, signer=signer).swap(hl.USDC_MINT, BONK, 1_000_000)
    assert not fill.ok and fill.error == "live_senden_gesperrt" and fill.signature is None
    assert signer.intents == [SwapIntent("buy", BONK, 1_000_000, int(ORDER["otherAmountThreshold"]))]


async def test_rfq_route_and_signer_refusal_and_non_usdc(ctx: AppContext) -> None:
    f1 = await live(ctx, orders=FakeOrders(RFQ)).swap(hl.USDC_MINT, BONK, 1_000_000)
    assert f1.error == "router_nicht_erlaubt:jupiterz"
    f2 = await live(ctx, signer=FakeSigner(ok=False)).swap(hl.USDC_MINT, BONK, 1_000_000)
    assert f2.error is not None and f2.error.startswith("signer_abgelehnt")
    f3 = await live(ctx).swap("So11111111111111111111111111111111111111112", BONK, 1)
    assert f3.error == "nur Swaps gegen USDC erlaubt"


# ------------------------------------------------------------------ Bestätigung (nach Freigabe)
async def test_confirmation_reads_actual_amounts_from_chain(ctx: AppContext) -> None:
    chain = FakeChain([None, {"confirmationStatus": "confirmed", "err": None}], meta(OWNER, 1_000_000, 123))
    orders = FakeOrders(submit=True)
    fill = await live(ctx, orders=orders, chain=chain).swap(hl.USDC_MINT, BONK, 1_000_000)
    assert fill.ok and (fill.in_raw, fill.out_raw, fill.signature) == (1_000_000, 123, "SIG1")
    assert orders.executed == [("c2lnbmVk", ORDER["requestId"])]


async def test_confirmation_failed_and_unknown() -> None:
    failed = await confirm(FakeChain([{"err": {"x": 1}}]), "S", OWNER, hl.USDC_MINT, BONK, sleep=no_sleep)
    assert failed.status == "failed"
    unknown = await confirm(FakeChain([None]), "S", OWNER, hl.USDC_MINT, BONK, sleep=no_sleep, max_wait=4)
    assert unknown.status == "unknown"


# ------------------------------------------------------------------ Buchung in der Engine
class ScriptedExecutor:
    mode = "live"

    def __init__(self, fill: Fill) -> None:
        self.fill = fill

    def fee_lamports(self) -> int:
        return 5000

    async def swap(self, input_mint: str, output_mint: str, amount_raw: int) -> Fill:
        return Fill(self.fill.ok, amount_raw if self.fill.ok else 0, self.fill.out_raw, self.fill.fee_eur,
                    Decimal("0.92"), Decimal("150"), self.fill.error, {}, self.fill.signature)


async def _engine(ctx: AppContext, fill: Fill) -> tuple[TradingEngine, Clock]:
    clock = Clock()
    async with ctx.sessions() as s, s.begin():
        await state.set_trading_enabled(s, True, actor="user")
        s.add(Token(mint="M1", symbol="M1", first_source="t", status="candidate", first_seen_at=clock.t,
                    status_changed_at=clock.t, security_class="SAFE", risk_score=4, decimals=6,
                    roundtrip_loss_pct=3.0, last_score=85.0, last_data_quality=0.9))
        s.add(MarketSnapshot(mint="M1", ts=clock.t, source="dexscreener", pair_address="PM1", price_usd=0.001,
                             liquidity_usd=200_000.0, windows_distinct=True, quality_flags=[]))
    pairs = FakePairs()
    pairs.data["M1"] = [snap("M1", price_usd=0.001)]
    te = TradingEngine(ctx.config, ctx.sessions, executor=ScriptedExecutor(fill),  # type: ignore[arg-type]
                       rates=EurRates(Prices(), clock), pairs=pairs, clock=clock)
    te.regime = "RISK_ON"
    return te, clock


SIG = EntrySignal(mint="M1", strategy="early_momentum", strategy_version="v1", expected_reward_pct=Decimal(60),
                  atr_pct=Decimal(6), reason={})


async def _states(ctx: AppContext) -> list[str]:
    async with ctx.sessions() as s:
        return list((await s.execute(select(OrderEvent.to_state).order_by(OrderEvent.id))).scalars())


async def test_live_fill_goes_through_signed_and_submitted(ctx: AppContext) -> None:
    te, _ = await _engine(ctx, Fill(True, out_raw=11_000_000_000, fee_eur=Decimal("0.001"), signature="SIGX"))
    r = await te.try_entry(SIG)
    assert r.ok, r.error
    assert await _states(ctx) == ["CREATED", "RISK_APPROVED", "QUOTED", "VALIDATED", "SIGNED", "SUBMITTED",
                                  "CONFIRMED", "RECONCILED"]
    async with ctx.sessions() as s:
        o = (await s.execute(select(Order))).scalar_one()
        p = (await s.execute(select(Position))).scalar_one()
    assert o.signature == "SIGX" and o.mode == "live" and p.status == "open"


async def test_unclear_live_order_is_stuck_and_blocks_buys(ctx: AppContext) -> None:
    te, _ = await _engine(ctx, Fill(False, error="tx_unknown: keine Bestätigung", signature="SIGU"))
    r = await te.try_entry(SIG)
    assert not r.ok
    assert (await _states(ctx))[-3:] == ["SUBMITTED", "EXPIRED", "STUCK"]
    async with ctx.sessions() as s:
        st = await state.get_state(s)
        inc = (await s.execute(select(Incident.kind))).scalars().all()
        p = (await s.execute(select(Position))).scalar_one()
    assert st.buys_blocked and "order_unklar" in inc and p.exit_reason == "unklar_manuell_pruefen"


async def test_failed_live_order_is_failed_not_stuck(ctx: AppContext) -> None:
    te, _ = await _engine(ctx, Fill(False, error="tx_failed: InstructionError", signature="SIGF"))
    await te.try_entry(SIG)
    assert (await _states(ctx))[-2:] == ["SUBMITTED", "FAILED"]
    async with ctx.sessions() as s:
        assert not (await state.get_state(s)).buys_blocked


# ------------------------------------------------------------------ Recovery und Abgleich
async def _live_order(ctx: AppContext, key: str, sig: str, st: str = "SUBMITTED") -> int:
    clock = Clock()
    async with ctx.sessions() as s, s.begin():
        o = await create_order(s, key=key, position_id=1, mint="M1", side="buy", stage="entry", mode="live",
                               amount_in_raw=1, now=clock.t)
        assert o is not None
        for nxt in ("RISK_APPROVED", "QUOTED", "VALIDATED", "SIGNED") + (("SUBMITTED",) if st == "SUBMITTED" else ()):
            await transition(s, o, nxt, clock.t)
        o.signature = sig
        return o.id


async def test_recovery_resolves_live_orders_conservatively(ctx: AppContext) -> None:
    ids = [await _live_order(ctx, "a", "S1"), await _live_order(ctx, "b", "S2"),
           await _live_order(ctx, "c", "S3", st="SIGNED")]

    class Chain:
        async def get_signature_statuses(self, sigs: list[str]) -> list[dict[str, Any] | None]:
            table = {"S1": {"err": {"x": 1}}, "S2": {"confirmationStatus": "finalized", "err": None}, "S3": None}
            return [table[x] for x in sigs]

    counts = await recover_live_orders(ctx.sessions, Chain())
    assert counts == {"failed": 1, "confirmed": 1, "stuck": 1}
    async with ctx.sessions() as s:
        got = {o.id: o.state for o in (await s.execute(select(Order))).scalars()}
        assert (await state.get_state(s)).buys_blocked
    assert got == {ids[0]: "FAILED", ids[1]: "CONFIRMED", ids[2]: "STUCK"}


def test_compare_finds_all_kinds() -> None:
    devs = compare({"A": 100, "B": 100, "C": 100}, {"B": 50, "C": 200, "D": 5, hl.USDC_MINT: 9},
                   frozenset({hl.USDC_MINT}))
    assert {(d.mint, d.kind) for d in devs} == {("A", "fehlt"), ("B", "zu_wenig"), ("C", "zu_viel"),
                                                ("D", "unbekannt")}
    assert compare({"A": 100_000}, {"A": 99_950}, frozenset()) == []        # innerhalb 0,1 %


async def test_reconciler_reports_once_and_blocks_on_missing_tokens(ctx: AppContext) -> None:
    clock = Clock()
    async with ctx.sessions() as s, s.begin():
        s.add(Position(mint="M1", symbol="M1", mode="live", status="open", strategy="x", strategy_version="v",
                       decimals=6, qty_initial=1000, qty_remaining=1000, opened_at=clock.t, planned_size_eur=10.0,
                       risk_eur=2.0, stop_pct=18.0, atr_pct=6.0, roundtrip_cost_pct=3.0, regime_at_entry="NEUTRAL",
                       entry_context={}))
    rec = Reconciler(ctx.sessions, FakeChain([None], {"FREMD": 7}), OWNER, clock)
    devs = await rec.tick()
    assert {(d.mint, d.kind) for d in devs} == {("M1", "fehlt"), ("FREMD", "unbekannt")}
    await rec.tick()
    async with ctx.sessions() as s:
        n = (await s.execute(select(Incident).where(Incident.kind == "wallet_abweichung"))).scalars().all()
        assert len(n) == 2 and (await state.get_state(s)).buys_blocked


# ------------------------------------------------------------------ Echter Signer-Prozess
async def test_signer_subprocess_end_to_end(tmp_path: Path) -> None:
    ks = tmp_path / "wallet.json"
    pw = "test-passphrase-subprocess"
    pub = keystore.create(ks, pw, n=2**14)
    client = await SignerClient.start(ks, tmp_path / "state" / "rates.json", pw, rpc_url="http://127.0.0.1:9")
    try:
        assert client.pubkey == pub
        r = await client.sign_swap("bm9wZQ==", SwapIntent("buy", BONK, 1, 1))   # kein Netz nötig: statisch abgelehnt
        assert not r.ok and any("nicht dekodierbar" in v for v in r.violations)
        r2 = await client.sign_swap(ORDER["transaction"], SwapIntent("buy", BONK, 1_000_000, 1))
        assert not r2.ok and any("Gebührenzahler" in v for v in r2.violations)   # fremde Wallet
    finally:
        await client.close()
    log = (tmp_path / "state" / "signer.log").read_text(encoding="utf-8")
    assert pw not in log and "signatur_abgelehnt" in log


async def test_signer_subprocess_wrong_passphrase(tmp_path: Path) -> None:
    ks = tmp_path / "wallet.json"
    keystore.create(ks, "richtige-passphrase-1", n=2**14)
    with pytest.raises(SignerUnavailable, match="Passphrase falsch"):
        await SignerClient.start(ks, tmp_path / "rates.json", "falsche-passphrase-1")
    assert sys.executable


async def test_jupiter_insufficient_funds_is_reported(ctx: AppContext) -> None:
    import httpx

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.url.params["excludeRouters"] == "jupiterz,dflow,okx"
        return httpx.Response(200, json={"router": "metis", "requestId": "r", "transaction": "", "errorCode": 1,
                                         "errorMessage": "Insufficient funds", "error": "Insufficient funds"})

    j = Jupiter(transport=httpx.MockTransport(handler))
    try:
        ex = LiveExecutor(ctx.config, j, FakeSigner(), FakeChain([None]), EurRates(Prices(), Clock()), sleep=no_sleep)
        fill = await ex.swap(hl.USDC_MINT, BONK, 1_000_000)
    finally:
        await j.aclose()
    assert fill.error == "order_abgelehnt: Insufficient funds (errorCode 1)"
