# M3 – Marktscanner und Recorder

Stand: 10.12.2026. Der Scanner liest nur Marktdaten und fragt Jupiter nach Quotes.
Er lädt keine Wallet und erzeugt keine Transaktion.

## Ablauf

```
PumpPortal create ─► launched (nur registriert, Bonding Curve, keine Aufzeichnung)
PumpPortal migrate / GeckoTerminal new_pools / DexScreener profiles ─► discovered
discovered ─(h1-Volumen ≥ 5.000 $ und ≥ 50 Trades)─► tracking     (max. 300 gleichzeitig)
discovered ─(120 min ohne diese Aktivität)─► ignored
tracking ─(Mindestfilter + Verkaufbarkeitstest)─► candidate
candidate ─(Mindestfilter verletzt oder Einbruch)─► tracking
tracking/candidate ─(120 min ohne Trade im 5-min-Fenster oder älter als 72 h)─► dropped
```

- **Aufzeichnung:** DexScreener `/tokens/v1` in Paketen à 30 Tokens. Junge Paare (< 120 min) werden alle 60 s abgefragt, ältere alle 300 s. Referenzpaar ist das liquideste Paar gegen SOL/USDC, ohne Liquiditätsangabe das mit dem höchsten 24h-Volumen.
- **Jeder Zyklus wird protokolliert** (`recorder_cycles`). `recorder_gaps()` liefert Zeiträume ohne Aufzeichnung, z. B. wenn die App geschlossen war. Backtests müssen diese Lücken berücksichtigen.
- **Qualitätsflags je Snapshot:** `no_price`, `no_liquidity`, `nonpositive_price`, `negative_value`, `windows_identical`, `liquidity_exceeds_fdv`, `no_pair_created_at`. Jedes dieser Flags verhindert eine Kandidatur.
- **Mindestfilter:** Quote SOL/USDC, Liquidität ≥ 20.000 $, Paar ≥ 15 min alt, keine blockierenden Flags. Alle Gründe werden gemeldet, nicht nur der erste.
- **Verkaufbarkeitstest:** Kauf-Quote SOL→Token für 12 € (Kurs über CoinGecko, 5 min Cache), danach Verkaufs-Quote der erhaltenen Menge zurück zu SOL. Der Roundtrip-Verlust muss ≤ 8 % sein (`risk.execution.max_roundtrip_loss_pct`). Keine Route in eine der beiden Richtungen bedeutet „nicht verkaufbar“. Wiederholung frühestens nach 30 min.
- **Einbruch:** −90 % Preis oder −80 % Liquidität gegenüber dem Höchststand erzeugt ein `collapse`-Ereignis. Das Token wird nie wieder Kandidat, wird aber **weiter aufgezeichnet**, damit Backtests nicht nur die Überlebenden sehen.
- **Fehler** werden je Zyklus gezählt und geloggt, nie verschluckt. Ein fehlgeschlagener Abruf lässt die Tokens fällig, sie werden im nächsten Zyklus erneut versucht.

„Kandidat“ heißt nur: Die Daten sind plausibel und das Token ist in kleiner Größe handelbar.
Es heißt **nicht** „sicher“ und nicht „kaufen“. Die Sicherheitsprüfung (Rug-Risk-Score) folgt in M4, Scoring und Regime folgen in M5.

## Live-Lauf (10.12.2026, 4 Minuten, `python -m memebot scan --minutes 4`)

| Kennzahl | Wert |
|---|---|
| registrierte Launches (pump.fun) | 39 |
| entdeckt / beobachtet / Kandidaten | 56 / 28 / 3 |
| Snapshots | 235 |
| Aufzeichnungszyklen / Fehler | 15 / 0 |
| Ø Zyklusdauer | 1,2 s |

Beobachtungen:

- Ein Kandidat (Roundtrip 4,2 %) fiel eine Minute später unter 20.000 $ Liquidität und wurde korrekt zurückgestuft.
- **Ein Roundtrip kam negativ heraus (−0,75 %)**, d. h. der Rückweg brachte laut Quote mehr SOL als eingesetzt. Kauf- und Verkaufs-Quote können über verschiedene Routen laufen und sind dann nicht konsistent. Das ist **kein Gewinnsignal**. Solche Tests tragen `warning: negativer_roundtrip`. Die Gebühren für Priorität, Signatur und Token-Konto-Miete sind im Roundtrip noch nicht enthalten. Das vollständige Kostenmodell kommt in M6.
