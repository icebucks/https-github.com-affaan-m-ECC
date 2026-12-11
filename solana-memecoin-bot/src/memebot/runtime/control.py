"""Gemeinsame Steuerbefehle für Dashboard und Telegram. Jede Änderung wird im Audit-Log festgehalten.

Bewusst NICHT hier: Wechsel in den Live-Modus, Änderung von Limits, Quittieren des Notfall-Stopps per
Telegram. Das geht nur im Dashboard mit Bestätigungstext (Quittieren) bzw. gar nicht (Live vor M12).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from memebot.database import state
from memebot.runtime.events import Event
from memebot.runtime.orchestrator import Bot

ACTIONS = ("pause", "resume", "block_buys", "unblock_buys", "kill_switch")
# Vom Handy nur Aktionen, die das Risiko nicht erhöhen – plus Fortsetzen nach eigener Pause.
# Nicht vom Handy: Käufe wieder freigeben (hebt auch Sperren nach unklaren Orders auf),
# Notfall-Stopp quittieren, Lernsystem, Beenden.
MOBILE_ACTIONS = ("pause", "resume", "block_buys", "kill_switch")


@dataclass
class Control:
    bot: Bot

    async def act(self, action: str, actor: str, reason: str = "") -> dict[str, Any]:
        if actor not in ("user", "telegram", "mobile"):
            raise PermissionError("unbekannter Auslöser")
        if actor == "mobile" and action not in MOBILE_ACTIONS:
            raise PermissionError("Diese Aktion ist nur am PC möglich")
        s_actor = actor
        async with self.bot.sessions() as s, s.begin():
            if action == "pause":
                v = await state.set_trading_enabled(s, False, actor=s_actor)
            elif action == "resume":
                v = await state.set_trading_enabled(s, True, actor=s_actor)
            elif action == "block_buys":
                v = await state.set_buys_blocked(s, True, actor=s_actor, reason=reason or "manuell")
            elif action == "unblock_buys":
                v = await state.set_buys_blocked(s, False, actor=s_actor)
            elif action == "kill_switch":
                v = await state.trigger_kill_switch(s, reason or f"manuell ({actor})", actor=s_actor)
            else:
                raise ValueError(f"unbekannte Aktion {action}")
        text = {"pause": "Handel pausiert", "resume": "Handel fortgesetzt", "block_buys": "Käufe blockiert",
                "unblock_buys": "Käufe wieder erlaubt", "kill_switch": "NOTFALL-STOPP ausgelöst"}[action]
        self.bot.bus.publish(Event("kill_switch" if action == "kill_switch" else "status", f"{text} ({actor})"))
        return {"mode": v.mode, "trading_enabled": v.trading_enabled, "buys_blocked": v.buys_blocked,
                "kill_switch": v.kill_switch}

    async def acknowledge_kill_switch(self, confirmation: str) -> dict[str, Any]:
        async with self.bot.sessions() as s, s.begin():
            v = await state.acknowledge_kill_switch(s, "user", confirmation)
        self.bot.bus.publish(Event("status", "Notfall-Stopp quittiert. Handel bleibt pausiert, bis du ihn startest."))
        return {"kill_switch": v.kill_switch, "trading_enabled": v.trading_enabled}

    async def decide_approval(self, req_id: int, approve: bool, actor: str) -> dict[str, Any]:
        source = {"telegram": "telegram", "mobile": "mobile"}.get(actor, "dashboard")
        r = await self.bot.approvals.decide(req_id, approve, source, self.bot.clock())
        self.bot.bus.publish(Event("approval_decided", f"Freigabe {r.symbol or r.mint[:6]}: "
                                   f"{'freigegeben' if approve else 'abgelehnt'} ({actor})", {"id": r.id}))
        return {"id": r.id, "status": r.status}
