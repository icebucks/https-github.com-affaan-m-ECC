"""Der Signer lehnt alles ab, was kein geprüfter Swap der eigenen Wallet ist.

Grundlage ist eine ECHTE Jupiter-Transaktion (Fixture, Router „metis“) mit der echten Mainnet-
Simulation dazu. Davon ausgehend werden Angriffe konstruiert: fremde Überweisung, SetAuthority,
Approve, fremdes Programm, zu hoher Betrag, manipulierte Simulation.
"""

from __future__ import annotations

import base64
import copy
import json
import logging
from pathlib import Path
from typing import Any

import pytest
from solders.hash import Hash
from solders.instruction import AccountMeta, Instruction
from solders.keypair import Keypair
from solders.message import Message, MessageV0
from solders.null_signer import NullSigner
from solders.pubkey import Pubkey
from solders.system_program import TransferParams, transfer
from solders.transaction import Transaction, VersionedTransaction

from memebot.config import hard_limits as hl
from memebot.signer import keystore
from memebot.signer import policy as pol
from memebot.signer.process import OPS, handle
from memebot.signer.service import RateBook, Signer, check_transaction

FIX = Path(__file__).parent.parent / "fixtures"
ORDER = json.loads((FIX / "jupiter_order_tx_metis.json").read_text())
SIM = json.loads((FIX / "rpc_simulate_metis.json").read_text())
RFQ = json.loads((FIX / "jupiter_order_tx_rfq.json").read_text())
TAKER = Pubkey.from_string(ORDER["taker"])
BONK = ORDER["outputMint"]
INTENT = pol.SwapIntent("buy", BONK, int(ORDER["inAmount"]), int(ORDER["otherAmountThreshold"]))


class FakeSim:
    def __init__(self, value: dict[str, Any]) -> None:
        self.value, self.calls = value, 0

    async def simulate(self, tx_b64: str, accounts: list[str]) -> dict[str, Any]:
        self.calls += 1
        return self.value


def b64(tx: VersionedTransaction) -> str:
    return base64.b64encode(bytes(tx)).decode()


def unsigned(msg: MessageV0) -> VersionedTransaction:
    return VersionedTransaction(msg, [NullSigner(k) for k in msg.account_keys[: msg.header.num_required_signatures]])


def with_extra_ix(ix: Instruction, payer: Pubkey = TAKER) -> str:
    """Transaktion mit einer Angriffs-Anweisung (vom eigenen Gebührenzahler, unsigniert)."""
    msg = MessageV0.try_compile(payer, [ix], [], Hash.default())
    return b64(unsigned(msg))


async def run(tx_b64: str, intent: pol.SwapIntent = INTENT, sim: dict[str, Any] | None = None,
              owner: Pubkey = TAKER) -> tuple[str, ...]:
    res = await check_transaction(tx_b64, intent, owner, FakeSim(sim if sim is not None else SIM))
    return res.violations


# ------------------------------------------------------------------ Grundfall
async def test_real_jupiter_transaction_passes() -> None:
    assert await run(ORDER["transaction"]) == ()


async def test_rfq_gasless_transaction_is_rejected() -> None:
    v = await run(RFQ["transaction"], pol.SwapIntent("sell", "So11111111111111111111111111111111111111112", 1, 1),
                  owner=Pubkey.from_string(RFQ["taker"]))
    assert any("genau ein Signer" in x for x in v) and any("Gebührenzahler" in x for x in v)
    assert any("nicht erlaubt" in x for x in v)           # RFQ-Programm 61DFfe… nicht in der Allowlist


# ------------------------------------------------------------------ Angriffe (statisch)
async def test_foreign_sol_transfer_rejected() -> None:
    thief = Keypair().pubkey()
    v = await run(with_extra_ix(transfer(TransferParams(from_pubkey=TAKER, to_pubkey=thief, lamports=1))))
    assert any("SOL-Überweisung nur an das eigene WSOL-Konto" in x for x in v)


@pytest.mark.parametrize(("kind", "name"), [(3, "Transfer"), (4, "Approve"), (6, "SetAuthority"),
                                            (12, "TransferChecked"), (13, "ApproveChecked"), (7, "MintTo"),
                                            (8, "Burn"), (10, "Freeze")])
async def test_dangerous_token_instructions_rejected(kind: int, name: str) -> None:
    acc = pol.ata(TAKER, Pubkey.from_string(hl.USDC_MINT))
    ix = Instruction(Pubkey.from_string(pol.TOKEN), bytes([kind]) + (1).to_bytes(8, "little"),
                     [AccountMeta(acc, False, True), AccountMeta(Keypair().pubkey(), False, True),
                      AccountMeta(TAKER, True, False)])
    v = await run(with_extra_ix(ix))
    assert any(f"Token-Anweisung {kind} nicht erlaubt" in x for x in v), name


async def test_close_account_to_foreign_destination_rejected() -> None:
    acc = pol.ata(TAKER, Pubkey.from_string(hl.USDC_MINT))
    ix = Instruction(Pubkey.from_string(pol.TOKEN), bytes([pol.TOKEN_CLOSE_ACCOUNT]),
                     [AccountMeta(acc, False, True), AccountMeta(Keypair().pubkey(), False, True),
                      AccountMeta(TAKER, True, False)])
    assert any("CloseAccount" in x for x in await run(with_extra_ix(ix)))


async def test_unknown_program_rejected() -> None:
    evil = Keypair().pubkey()
    v = await run(with_extra_ix(Instruction(evil, b"\x00", [AccountMeta(TAKER, True, True)])))
    assert any(f"Programm {evil} nicht erlaubt" in x for x in v)


async def test_system_assign_rejected() -> None:
    data = (1).to_bytes(4, "little") + bytes(Keypair().pubkey())            # Assign: Wallet an fremdes Programm
    ix = Instruction(Pubkey.from_string(pol.SYSTEM), data, [AccountMeta(TAKER, True, True)])
    assert any("System-Anweisung 1 nicht erlaubt" in x for x in await run(with_extra_ix(ix)))


async def test_second_signer_and_foreign_fee_payer_rejected() -> None:
    other = Keypair().pubkey()
    ix = transfer(TransferParams(from_pubkey=other, to_pubkey=TAKER, lamports=1))
    v = await run(with_extra_ix(ix, payer=other))
    assert any("Gebührenzahler" in x for x in v)


async def test_priority_fee_cap() -> None:
    cb = Pubkey.from_string(pol.COMPUTE_BUDGET)
    ixs = [Instruction(cb, bytes([pol.CB_SET_LIMIT]) + (1_400_000).to_bytes(4, "little"), []),
           Instruction(cb, bytes([pol.CB_SET_PRICE]) + (10_000_000).to_bytes(8, "little"), [])]
    msg = MessageV0.try_compile(TAKER, ixs, [], Hash.default())
    assert any("Priority-Fee" in x for x in await run(b64(unsigned(msg))))


async def test_legacy_transaction_rejected() -> None:
    msg = Message.new_with_blockhash([transfer(TransferParams(from_pubkey=TAKER, to_pubkey=TAKER, lamports=1))],
                                     TAKER, Hash.default())
    tx = VersionedTransaction.from_legacy(Transaction.new_unsigned(msg))
    assert any("v0" in x for x in await run(b64(tx)))


async def test_garbage_rejected() -> None:
    assert any("nicht dekodierbar" in x for x in await run("bm9wZQ=="))


# ------------------------------------------------------------------ Beträge und Simulation
async def test_buy_amount_over_hard_limit_rejected() -> None:
    big = pol.SwapIntent("buy", BONK, hl.SIGNER_MAX_USDC_RAW_PER_TX + 1, 1)
    assert any("Kaufbetrag" in x for x in await run(ORDER["transaction"], big))


async def test_simulation_spending_more_than_planned_rejected() -> None:
    less = pol.SwapIntent("buy", BONK, INTENT.in_amount - 1, INTENT.min_out)
    assert any("Input-Abfluss" in x for x in await run(ORDER["transaction"], less))


async def test_simulation_receiving_less_than_minimum_rejected() -> None:
    more = pol.SwapIntent("buy", BONK, INTENT.in_amount, INTENT.min_out * 2)
    assert any("Output-Zufluss" in x for x in await run(ORDER["transaction"], more))


async def test_unexpected_outflow_of_other_token_rejected() -> None:
    sim = copy.deepcopy(SIM)
    me = str(TAKER)
    extra = {"accountIndex": 1, "mint": "So11111111111111111111111111111111111111112", "owner": me,
             "programId": pol.TOKEN, "uiTokenAmount": {"amount": "1000"}}
    sim["preTokenBalances"].append(extra)
    sim["postTokenBalances"].append({**extra, "uiTokenAmount": {"amount": "0"}})
    assert any("unerwarteter Abfluss" in x for x in await run(ORDER["transaction"], sim=sim))


async def test_token_account_changing_owner_rejected() -> None:
    sim = copy.deepcopy(SIM)
    for e in sim["postTokenBalances"]:
        if e["owner"] == str(TAKER) and e["mint"] == hl.USDC_MINT:
            e["owner"] = str(Keypair().pubkey())
    assert any("wechselt den Besitzer" in x for x in await run(ORDER["transaction"], sim=sim))


async def test_sol_drain_rejected() -> None:
    sim = copy.deepcopy(SIM)
    sim["postBalances"][0] = sim["preBalances"][0] - hl.SIGNER_MAX_SOL_SPEND_LAMPORTS - 1
    assert any("SOL-Abfluss" in x for x in await run(ORDER["transaction"], sim=sim))


async def test_wallet_reassigned_rejected() -> None:
    sim = copy.deepcopy(SIM)
    sim["accounts"][0]["owner"] = str(Keypair().pubkey())
    assert any("eigene Wallet wäre" in x for x in await run(ORDER["transaction"], sim=sim))


@pytest.mark.parametrize("field", ["preTokenBalances", "postTokenBalances", "preBalances", "accounts"])
async def test_missing_simulation_data_is_not_safe(field: str) -> None:
    sim = copy.deepcopy(SIM)
    sim.pop(field)
    assert any("ohne Saldenangaben" in x for x in await run(ORDER["transaction"], sim=sim))


async def test_failed_simulation_rejected() -> None:
    sim = {**SIM, "err": {"InstructionError": [3, {"Custom": 1}]}}
    assert any("Simulation fehlgeschlagen" in x for x in await run(ORDER["transaction"], sim=sim))


async def test_unresolvable_lookup_tables_rejected() -> None:
    sim = {**SIM, "loadedAddresses": None}
    assert any("Lookup-Tabellen" in x for x in await run(ORDER["transaction"], sim=sim))


# ------------------------------------------------------------------ Signieren
async def test_signer_rejects_transaction_of_foreign_wallet(tmp_path: Path) -> None:
    kp = Keypair()                     # Transaktion gehört einer fremden Wallet
    signer = Signer(kp, FakeSim(SIM), RateBook(tmp_path / "rates.json"))
    res = await signer.sign_swap(ORDER["transaction"], INTENT)
    assert not res.ok and res.signed_tx_b64 is None
    assert any("Gebührenzahler" in x for x in res.violations)


async def test_signer_signs_valid_own_swap_and_limits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    kp = Keypair()
    tx = VersionedTransaction.from_bytes(base64.b64decode(ORDER["transaction"]))
    keys = list(tx.message.account_keys)
    keys[0] = kp.pubkey()
    m = tx.message
    patched = MessageV0(m.header, keys, m.recent_blockhash, list(m.instructions), list(m.address_table_lookups))
    me, old = str(kp.pubkey()), str(TAKER)
    sim = json.loads(json.dumps(SIM).replace(old, me))
    # Token-Konten des alten Takers sind abgeleitete Adressen – ATA-Anweisungen verweisen auf die Wallet.
    tx_b64 = b64(unsigned(patched))
    monkeypatch.setattr(hl, "SIGNER_MAX_TX_PER_HOUR", 2)
    rates = RateBook(tmp_path / "rates.json")
    signer = Signer(kp, FakeSim(sim), rates)
    r1 = await signer.sign_swap(tx_b64, INTENT)
    assert r1.ok, r1.violations
    signed = VersionedTransaction.from_bytes(base64.b64decode(r1.signed_tx_b64 or ""))
    assert str(signed.signatures[0]) == r1.signature
    assert signed.verify_with_results() == [True]
    assert (await signer.sign_swap(tx_b64, INTENT)).ok
    r3 = await signer.sign_swap(tx_b64, INTENT)
    assert not r3.ok and "Signaturen/Stunde" in r3.violations[0]
    assert len(RateBook(tmp_path / "rates.json").stamps) == 2          # überlebt Neustart


def test_signer_never_exposes_key() -> None:
    kp = Keypair()
    signer = Signer(kp, FakeSim(SIM), RateBook(None))
    secret = str(kp)
    assert secret not in repr(signer) and secret not in str(signer)
    with pytest.raises(TypeError):
        import pickle

        pickle.dumps(signer)
    public = {n for n in dir(signer) if not n.startswith("_")}
    assert public == {"pubkey", "sign_swap"}


async def test_process_offers_only_pubkey_and_sign_swap() -> None:
    assert frozenset({"pubkey", "sign_swap"}) == OPS
    signer = Signer(Keypair(), FakeSim(SIM), RateBook(None))
    for op in ("export", "transfer", "sign", "sign_message", "secret", None):
        r = await handle(signer, {"id": 1, "op": op})
        assert r == {"id": 1, "ok": False, "error": "unbekannte Operation"}


# ------------------------------------------------------------------ Keystore
def test_keystore_roundtrip_and_wrong_passphrase(tmp_path: Path) -> None:
    path = tmp_path / "wallet.json"
    pub = keystore.create(path, "korrekt-pferd-batterie", n=2**14)
    raw = path.read_text()
    assert pub in raw
    kp = keystore.load(path, "korrekt-pferd-batterie")
    assert str(kp.pubkey()) == pub and str(kp) not in raw
    with pytest.raises(keystore.KeystoreError, match="Passphrase falsch"):
        keystore.load(path, "falsche-passphrase-x")
    with pytest.raises(keystore.KeystoreError, match="existiert bereits"):
        keystore.create(path, "korrekt-pferd-batterie", n=2**14)
    assert keystore.public_key(path) == pub


def test_keystore_rejects_short_passphrase_and_tampering(tmp_path: Path) -> None:
    with pytest.raises(keystore.KeystoreError, match="zu kurz"):
        keystore.create(tmp_path / "a.json", "kurz")
    path = tmp_path / "b.json"
    keystore.create(path, "lange-passphrase-123", n=2**14)
    doc = json.loads(path.read_text())
    doc["pubkey"] = str(Keypair().pubkey())                       # vertauschte Adresse
    path.write_text(json.dumps(doc))
    with pytest.raises(keystore.KeystoreError):
        keystore.load(path, "lange-passphrase-123")


def test_keystore_errors_and_logs_never_contain_secrets(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    path = tmp_path / "c.json"
    pw = "geheime-passphrase-777"
    keystore.create(path, pw, n=2**14)
    kp = keystore.load(path, pw)
    with caplog.at_level(logging.DEBUG):
        try:
            keystore.load(path, pw + "x")
        except keystore.KeystoreError as e:
            msg = str(e)
    assert pw not in msg and str(kp) not in msg
    assert pw not in caplog.text and str(kp) not in caplog.text
