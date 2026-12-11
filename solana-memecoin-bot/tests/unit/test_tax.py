from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from memebot.tax.export import TaxEvent, fifo, to_csv

T = datetime(2026, 3, 1, 12, tzinfo=UTC)
D = Decimal


def ev(days: float, side: str, qty: str, eur: str, fee: str = "0.02", mint: str = "M") -> TaxEvent:
    return TaxEvent(T + timedelta(days=days), mint, "TOK", side, D(qty), D(eur), D(fee), "paper", None)


def test_fifo_partial_lots_and_holding_period() -> None:
    rows = fifo([ev(0, "buy", "100", "10"), ev(1, "buy", "100", "20"), ev(2, "sell", "150", "30"),
                 ev(400, "sell", "50", "15")])
    assert [r.qty for r in rows] == [D(100), D(50), D(50)]
    assert rows[0].cost == D(10) and rows[0].proceeds == D(20)               # 100/150 des Erlöses
    assert rows[1].cost == D(10) and rows[1].proceeds == D(10)
    assert rows[2].cost == D(10) and rows[2].holding_days == 399 and not rows[2].within_year
    assert rows[0].within_year and sum(r.gain for r in rows) == D(15)   # 45 Erlös − 30 Kosten


def test_lots_are_per_token_and_unsellable_and_fees() -> None:
    rows = fifo([ev(0, "buy", "10", "5", mint="A"), ev(0, "buy", "10", "7", mint="B"), ev(1, "sell", "10", "9", mint="B"),
                 ev(2, "unsellable", "0", "0", mint="A"), ev(3, "failed_fee", "0", "0.02")])
    b = [r for r in rows if r.mint == "B"][0]
    assert b.cost == D(7) and b.gain == D(2)
    a = [r for r in rows if r.mint == "A"][0]
    assert a.proceeds == 0 and "nicht verkaufbar" in a.note
    assert any("gescheiterten" in r.note for r in rows)


def test_sell_without_buy_is_flagged() -> None:
    (r,) = fifo([ev(0, "sell", "5", "3")])
    assert r.acquired_at is None and "kein Erwerb" in r.note


def test_csv_format_german() -> None:
    text = to_csv(fifo([ev(0, "buy", "100", "10.5"), ev(1, "sell", "100", "12.25")]))
    assert text.startswith("﻿")
    lines = text[1:].split("\r\n")
    assert lines[0].split(";")[0] == "Datum Veräußerung"
    cells = lines[1].split(";")
    assert cells[6] == "10,50" and cells[7] == "12,25" and cells[8] == "1,75" and cells[9] == "ja"
    assert "keine Steuerberatung" in text
