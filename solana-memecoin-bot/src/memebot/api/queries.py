"""Lesende Abfragen fürs Dashboard. Liefert JSON-fähige Dicts."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from memebot.backtest.engine import Trade
from memebot.backtest.metrics import metrics
from memebot.database import state
from memebot.database.models import (
    ApprovalRequest,
    AuditLog,
    BacktestRun,
    EquitySnapshot,
    Incident,
    Order,
    OrderEvent,
    Position,
    RiskDecisionRow,
    SecurityReportRow,
    StrategyVersion,
    Token,
)
from memebot.portfolio.manager import Portfolio, day_start, position_value_eur
from memebot.scanner.filters import as_utc


def _iso(dt: datetime | None) -> str | None:
    return as_utc(dt).isoformat() if dt else None


def _f(x: Decimal | float | None, nd: int = 2) -> float | None:
    return None if x is None else round(float(x), nd)


def position_json(p: Position, usdc_eur: Decimal | None = None) -> dict[str, Any]:
    d: dict[str, Any] = {
        "id": p.id, "mint": p.mint, "symbol": p.symbol, "mode": p.mode, "status": p.status, "strategy": p.strategy,
        "strategy_version": p.strategy_version, "opened_at": _iso(p.opened_at), "closed_at": _iso(p.closed_at),
        "entry_price_usd": p.entry_price_usd, "last_price_usd": p.last_price_usd, "stop_price_usd": p.stop_price_usd,
        "high_water_usd": p.high_water_usd, "stop_pct": p.stop_pct, "tp_stage": p.tp_stage,
        "trailing_active": p.trailing_active, "cost_eur": _f(p.cost_eur),
        "cost_remaining_eur": _f(p.cost_remaining_eur),
        "proceeds_eur": _f(p.proceeds_eur), "fees_eur": _f(p.fees_eur), "realized_pnl_eur": _f(p.realized_pnl_eur),
        "planned_size_eur": _f(p.planned_size_eur), "risk_eur": _f(p.risk_eur), "regime": p.regime_at_entry,
        "exit_reason": p.exit_reason, "mae_pct": _f(p.mae_pct), "mfe_pct": _f(p.mfe_pct),
        "remaining_share": (p.qty_remaining / p.qty_initial) if p.qty_initial else 0,
    }
    if usdc_eur is not None and p.status == "open":
        value = position_value_eur(p, usdc_eur)
        d["value_eur"] = _f(value)
        d["unrealized_eur"] = _f(value - Decimal(str(p.cost_remaining_eur)))
        if p.entry_price_usd and p.last_price_usd:
            d["change_pct"] = _f((p.last_price_usd / p.entry_price_usd - 1) * 100)
    return d


async def overview(s: AsyncSession, pf: Portfolio, usdc_eur: Decimal | None, now: datetime) -> dict[str, Any]:
    st = await state.get_state(s)
    out: dict[str, Any] = {"mode": st.mode, "trading_enabled": st.trading_enabled, "buys_blocked": st.buys_blocked,
                           "kill_switch": st.kill_switch, "kill_reason": st.kill_reason,
                           "live_unlock_required": st.live_unlock_required, "now": _iso(now)}
    positions = await pf.open_positions(s)
    out["open_positions"] = [position_json(p, usdc_eur) for p in positions]
    if usdc_eur is not None:
        cash, value, equity = await pf.equity(s, usdc_eur)
        out.update(cash_eur=_f(cash), positions_eur=_f(value), equity_eur=_f(equity))
    else:
        out.update(cash_eur=None, positions_eur=None, equity_eur=None, rates_error="EUR-Kurs nicht verfügbar")
    out["realized_total_eur"] = _f(await pf.realized_total(s))
    today = day_start(now)
    closed_today = (await s.execute(select(Position).where(Position.closed_at >= today))).scalars().all()
    out["realized_today_eur"] = _f(sum(p.realized_pnl_eur for p in closed_today))
    out["pending_approvals"] = len((await s.execute(select(ApprovalRequest.id).where(
        ApprovalRequest.status == "pending"))).all())
    out["open_incidents"] = len((await s.execute(select(Incident.id).where(
        Incident.acknowledged.is_(False), Incident.ts >= now - timedelta(hours=24)))).all())
    return out


async def scanner(s: AsyncSession, limit: int = 150) -> list[dict[str, Any]]:
    rows = (await s.execute(select(Token).where(Token.status.in_(("candidate", "tracking")))
                            .order_by(Token.last_score.desc().nulls_last()).limit(limit))).scalars()
    return [{"mint": t.mint, "symbol": t.symbol, "status": t.status, "score": _f(t.last_score, 1),
             "data_quality": _f(t.last_data_quality), "security_class": t.security_class, "risk_score": t.risk_score,
             "roundtrip_loss_pct": _f(t.roundtrip_loss_pct), "first_seen_at": _iso(t.first_seen_at),
             "pair_created_at": _iso(t.pair_created_at), "status_reason": t.status_reason} for t in rows]


async def positions(s: AsyncSession, status: str, usdc_eur: Decimal | None, limit: int = 200) -> list[dict[str, Any]]:
    q = select(Position).order_by(Position.opened_at.desc()).limit(limit)
    if status == "open":
        q = q.where(Position.status.in_(("open", "pending")))
    elif status == "closed":
        q = q.where(Position.status.in_(("closed", "unsellable", "failed")))
    return [position_json(p, usdc_eur) for p in (await s.execute(q)).scalars()]


async def trade_detail(s: AsyncSession, pos_id: int) -> dict[str, Any] | None:
    p = await s.get(Position, pos_id)
    if p is None:
        return None
    orders = (await s.execute(select(Order).where(Order.position_id == pos_id).order_by(Order.id))).scalars().all()
    ids = [o.id for o in orders]
    evs = (await s.execute(select(OrderEvent).where(OrderEvent.order_id.in_(ids)).order_by(OrderEvent.id))
           ).scalars().all() if ids else []
    decision = (await s.execute(select(RiskDecisionRow).where(RiskDecisionRow.mint == p.mint,
                                                              RiskDecisionRow.ts <= p.opened_at)
                                .order_by(RiskDecisionRow.ts.desc()).limit(1))).scalar_one_or_none()
    return {
        "position": position_json(p), "entry_context": p.entry_context, "analysis": await trade_analysis(s, pos_id),
        "orders": [{"id": o.id, "side": o.side, "stage": o.stage, "state": o.state, "value_eur": _f(o.value_eur),
                    "fee_eur": _f(o.fee_eur, 4), "error": o.error, "created_at": _iso(o.created_at),
                    "signature": o.signature} for o in orders],
        "events": [{"order_id": e.order_id, "ts": _iso(e.ts), "from": e.from_state, "to": e.to_state,
                    "detail": e.detail} for e in evs],
        "risk_decision": None if decision is None else {"approved": decision.approved, "reasons": decision.reasons,
                                                        "size_eur": decision.size_eur, "detail": decision.detail},
    }


def _as_trade(p: Position) -> Trade:
    opened = as_utc(p.opened_at)
    closed = as_utc(p.closed_at) if p.closed_at else opened
    cost = p.cost_eur or 1.0
    return Trade(p.mint, p.strategy, p.strategy_version, opened, closed, p.entry_price_usd or 0.0, p.cost_eur,
                 p.realized_pnl_eur, p.realized_pnl_eur / cost * 100, (p.exit_reason or "",), p.regime_at_entry,
                 p.mae_pct, p.mfe_pct)


def _mjson(trades: list[Trade], capital: float) -> dict[str, Any]:
    m = metrics(trades, capital)
    return {"trades": m.trades, "win_rate": round(m.win_rate, 3), "profit_factor": _f(m.profit_factor),
            "expectancy_eur": _f(m.expectancy_eur, 3), "total_pnl_eur": _f(m.total_pnl_eur),
            "max_drawdown_pct": _f(m.max_drawdown_pct), "avg_win_pct": _f(m.avg_win_pct),
            "avg_loss_pct": _f(m.avg_loss_pct), "avg_mae_pct": _f(m.avg_mae_pct), "avg_mfe_pct": _f(m.avg_mfe_pct)}


async def analytics(s: AsyncSession, capital: float, mode: str) -> dict[str, Any]:
    closed = (await s.execute(select(Position).where(
        Position.mode == mode, Position.status.in_(("closed", "unsellable"))).order_by(Position.closed_at))
    ).scalars().all()
    trades = [_as_trade(p) for p in closed]
    groups: dict[str, dict[str, list[Trade]]] = {"strategie": defaultdict(list), "regime": defaultdict(list),
                                                 "ausstieg": defaultdict(list)}
    for t in trades:
        groups["strategie"][t.strategy].append(t)
        groups["regime"][t.regime].append(t)
        groups["ausstieg"][t.exit_reasons[0].split(":")[0] or "?"].append(t)
    eq = (await s.execute(select(EquitySnapshot).where(EquitySnapshot.mode == mode)
                          .order_by(EquitySnapshot.ts))).scalars().all()
    step = max(1, len(eq) // 500)
    return {
        "gesamt": _mjson(trades, capital),
        "gruppen": {g: {k: _mjson(v, capital) for k, v in d.items()} for g, d in groups.items()},
        "equity": [{"ts": _iso(e.ts), "equity_eur": _f(e.equity_eur)} for e in eq[::step]],
        "paper_hinweis": mode == "paper",
    }


async def security(s: AsyncSession, limit: int = 100) -> list[dict[str, Any]]:
    rows = (await s.execute(select(SecurityReportRow).order_by(SecurityReportRow.ts.desc()).limit(limit))).scalars()
    return [{"mint": r.mint, "ts": _iso(r.ts), "classification": r.classification, "risk_score": r.risk_score,
             "data_complete": r.data_complete, "total_holders": r.total_holders, "top10_pct": _f(r.top10_pct),
             "factors": r.report.get("factors", []), "hard_flags": r.report.get("hard_flags", []),
             "sources": r.report.get("sources", {}), "missing": r.report.get("missing", []),
             "notes": r.report.get("notes", [])} for r in rows]


async def approvals(s: AsyncSession, limit: int = 50) -> list[dict[str, Any]]:
    rows = (await s.execute(select(ApprovalRequest).order_by(ApprovalRequest.created_at.desc()).limit(limit))
            ).scalars()
    return [{"id": r.id, "mint": r.mint, "symbol": r.symbol, "strategy": r.strategy, "status": r.status,
             "security_class": r.security_class, "risk_score": r.risk_score, "created_at": _iso(r.created_at),
             "expires_at": _iso(r.expires_at), "decided_by": r.decided_by, "position_id": r.position_id,
             "note": r.note, "signal": r.signal} for r in rows]


async def risk_decisions(s: AsyncSession, limit: int = 100) -> list[dict[str, Any]]:
    rows = (await s.execute(select(RiskDecisionRow).order_by(RiskDecisionRow.ts.desc()).limit(limit))).scalars()
    return [{"ts": _iso(r.ts), "mint": r.mint, "strategy": r.strategy, "approved": r.approved,
             "size_eur": _f(r.size_eur), "reasons": r.reasons} for r in rows]


async def strategies(s: AsyncSession) -> dict[str, Any]:
    vs = (await s.execute(select(StrategyVersion).order_by(StrategyVersion.created_at.desc()))).scalars().all()
    bt = (await s.execute(select(BacktestRun).order_by(BacktestRun.ts.desc()).limit(20))).scalars().all()
    return {"versions": [{"name": v.name, "version": v.version, "status": v.status, "created_by": v.created_by,
                          "created_at": _iso(v.created_at), "parent": v.parent_version, "params": v.params,
                          "notes": v.notes} for v in vs],
            "backtests": [{"ts": _iso(b.ts), "versions": b.versions, "gate_passed": b.gate_passed,
                           "gate_reasons": b.gate_reasons, "metrics": b.metrics, "report_path": b.report_path}
                          for b in bt]}


async def incidents(s: AsyncSession, limit: int = 100) -> dict[str, Any]:
    inc = (await s.execute(select(Incident).order_by(Incident.ts.desc()).limit(limit))).scalars()
    aud = (await s.execute(select(AuditLog).order_by(AuditLog.ts.desc()).limit(limit))).scalars()
    return {"incidents": [{"ts": _iso(i.ts), "severity": i.severity, "kind": i.kind, "message": i.message}
                          for i in inc],
            "audit": [{"ts": _iso(a.ts), "actor": a.actor, "action": a.action, "details": a.details} for a in aud]}


async def smart_money(s: AsyncSession, limit: int = 100) -> dict[str, Any]:
    from memebot.database.models import WalletStat, WalletTrade
    stats = (await s.execute(select(WalletStat).where(WalletStat.is_bot.is_(False))
                             .order_by(WalletStat.score.desc(), WalletStat.tokens.desc()).limit(limit))).scalars().all()
    n_wallets = len((await s.execute(select(WalletStat.wallet))).all())
    n_bots = len((await s.execute(select(WalletStat.wallet).where(WalletStat.is_bot.is_(True)))).all())
    n_trades = len((await s.execute(select(WalletTrade.id))).all())
    top = {w.wallet for w in stats}
    recent = (await s.execute(select(WalletTrade).where(WalletTrade.wallet.in_(top))
                              .order_by(WalletTrade.ts.desc()).limit(50))).scalars().all() if top else []
    return {
        "wallets_gesamt": n_wallets, "bots": n_bots, "trades_gesamt": n_trades,
        "top": [{"wallet": w.wallet, "score": w.score, "tokens": w.tokens, "hits": w.hits, "misses": w.misses,
                 "median_fwd_pct": _f(w.median_fwd_pct), "trades_per_day": w.trades_per_day} for w in stats],
        "aktivitaet": [{"ts": _iso(t.ts), "wallet": t.wallet, "mint": t.mint, "kind": t.kind, "usd": _f(t.usd)}
                       for t in recent],
    }


async def trade_analysis(s: AsyncSession, pos_id: int) -> dict[str, Any] | None:
    from memebot.database.models import TradeAnalysis
    a = await s.get(TradeAnalysis, pos_id)
    return None if a is None else {"categories": a.categories, "metrics": a.metrics, "explanation": a.explanation}
