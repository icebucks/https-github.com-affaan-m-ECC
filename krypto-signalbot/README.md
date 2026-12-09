# Krypto-Signalbot (für Revolut X)

Der Bot analysiert die Charts und schickt dir **Kauf- und Verkaufssignale per Telegram**.
Er **handelt nicht selbst** und braucht keinen Zugang zu deinem Revolut-Konto.
Du entscheidest und kaufst oder verkaufst selbst in Revolut X.

- **Daytrading** (1-Stunden-Kerzen): EMA 9/21, RSI, Ausbruch über das 20-Stunden-Hoch, MACD, Volumen, Trendfilter EMA 200. Jedes Kaufsignal enthält Stop-Loss und Kursziel.
- **Langfristig** (Tageskerzen): Golden Cross/Death Cross (SMA 50/200), Rückeroberung bzw. Bruch der 200-Tage-Linie, RSI. Jedes Kaufsignal enthält einen Stop-Loss; verkauft wird beim Verkaufssignal.
- **Scalping** (15-Minuten-Kerzen): ist vorbereitet, aber ausgeschaltet (`"aktiv": false`), weil es sehr viele Fehlsignale liefert.

Kursdaten kommen kostenlos von Kraken (EUR-Paare). Die Preise liegen sehr nah an denen von Revolut X.

## Beispielnachricht
```
🟢 KAUF-Signal · ETH/EUR
Daytrading (1 Std)
Preis: 1.401 €
Auslöser: Ausbruch über das 20-Kerzen-Hoch
Bestätigt (4/5): MACD-Momentum positiv, über EMA 200 (Aufwärtstrend), EMA 9 über EMA 21, Volumen 3,4× Durchschnitt
Stop-Loss: 1.375 € (-1,8 %)
Kursziel: 1.452 € (+3,6 %)
Kerze geschlossen: 09.12.2026 16:00 · Chart
```
Nach einem Kaufsignal behält der Bot die Position im Blick und meldet sich mit 🔴 **VERKAUF**, 🛑 **STOP-LOSS erreicht** oder 🎯 **KURSZIEL erreicht**.
Langfristig kommt zusätzlich 🟠 **VERKAUF-Warnung**, wenn der Trend kippt, auch wenn der Bot vorher kein Kaufsignal gemeldet hat (für Coins, die du schon hältst).
Jeden Morgen gegen 8:30 Uhr kommt außerdem eine 📊 **Marktübersicht** (Trend und RSI je Coin).

## Einrichtung (ca. 10 Minuten)

### 1. Telegram-Bot anlegen
1. In Telegram **@BotFather** öffnen, `/newbot` senden, einen Namen vergeben.
   Du bekommst einen **Token** (sieht aus wie `123456:ABC-...`).
2. Deinem neuen Bot eine beliebige Nachricht schicken (z. B. „Hallo“).
3. Im Browser `https://api.telegram.org/bot<TOKEN>/getUpdates` öffnen.
   Unter `"chat":{"id": ...}` steht deine **Chat-ID**.

### 2. Automatisch laufen lassen mit GitHub Actions (kostenlos, kein eigener Rechner nötig)
1. Im GitHub-Repo: **Settings → Secrets and variables → Actions → New repository secret**
   - `TELEGRAM_BOT_TOKEN` = dein Token
   - `TELEGRAM_CHAT_ID` = deine Chat-ID
2. Die Datei `.github/workflows/krypto-signale.yml` muss im **Standard-Branch** des Repos liegen, sonst startet GitHub die Zeitpläne nicht.
3. Unter **Actions → Krypto-Signale → Run workflow** einmal von Hand starten. Dann sollte die Marktübersicht in Telegram ankommen.

Danach prüft der Bot jede Stunde kurz nach Kerzenschluss. GitHub startet geplante Läufe manchmal 5–20 Minuten verspätet, für Stunden- und Tagessignale ist das unkritisch.

### Alternativ: auf deinem PC oder einem kleinen Server
```bash
cd krypto-signalbot
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN=...   TELEGRAM_CHAT_ID=...
python signalbot.py --test        # Testnachricht
python signalbot.py --status      # Marktübersicht im Terminal
python signalbot.py --dauerlauf   # läuft ständig, prüft alle 5 Minuten
```

## Anpassen: `config.json`
- `coins`: welche Coins beobachtet werden, z. B. `["BTC", "ETH", "SOL", "XRP", "ADA", "DOGE", "LINK"]`
- je Profil: `aktiv`, Linienlängen, `min_bestaetigungen` (höher = weniger, aber sicherere Signale), `stop_atr` / `ziel_atr` (Abstand von Stop und Ziel in Vielfachen der durchschnittlichen Schwankung)
- `gebuehr_prozent`: wird im Backtest pro Kauf und Verkauf abgezogen (Revolut X Taker: 0,09 %)

## Backtest: wie gut wären die Signale gewesen?
```bash
python backtest.py                                   # alle Profile und Coins
python backtest.py --profil daytrading --coin BTC --liste
```
Getestet wird an den letzten 720 Kerzen: bei Stundenkerzen etwa 30 Tage, bei Tageskerzen etwa 2 Jahre.

Ergebnis vom 09.12.2026, mitten in einem starken Abwärtsmarkt:

| | BTC | ETH | SOL | XRP | ADA |
|---|---|---|---|---|---|
| Langfristig (Strategie) | +13,7 % | +18,4 % | +9,7 % | −25,0 % | −39,9 % |
| Einfach gehalten | −53,0 % | −39,7 % | −57,4 % | −62,3 % | −76,4 % |
| Daytrading, 30 Tage | −0,6 % | −7,2 % | −3,2 % | +0,6 % | +2,7 % |

Die Signale schützen vor allem vor großen Verlusten, weil der Bot im Abwärtstrend nicht zum Kauf rät. Garantierte Gewinne liefern sie nicht. Daytrading ist im Moment nahe null, und 30 Tage sind eine zu kurze Stichprobe für ein Urteil.

## Wichtig
- **Keine Anlageberatung.** Technische Signale liegen oft daneben, die Trefferquote liegt typischerweise bei 30–50 %. Gewinne entstehen nur, wenn Gewinner größer sind als Verlierer, deshalb immer den Stop-Loss beachten.
- Riskiere pro Trade nur einen kleinen Teil deines Kapitals (Faustregel: höchstens 1–2 % Verlust pro Trade).
- Ein guter Backtest heißt nicht, dass es künftig genauso läuft.
