# API-Verifikation (M2)

**Geprüft am 10.12.2026** mit echten Anfragen aus der Entwicklungsumgebung. Wiederholbar mit
`MEMEBOT_INTEGRATION=1 pytest tests/integration`. Die Rohantworten liegen als Testdaten in `tests/fixtures/`.
Es wurde nur gelesen. Keine Transaktion wurde erzeugt oder gesendet.

| Anbieter | Endpunkt | Ergebnis | Key nötig? |
|---|---|---|---|
| Solana RPC (öffentlich) | `getSlot`, `getAccountInfo` (jsonParsed), `getTokenLargestAccounts`, `getMultipleAccounts`, `getSignatureStatuses` | ✅ | nein (stark limitiert, nur Fallback) |
| Jupiter Swap V2 | `GET https://api.jup.ag/swap/v2/order` ohne `taker` | ✅ Reine Quote, `transaction` = null, liefert `requestId` | nein (keyless 0,5 RPS). Free-Key empfohlen. |
| DexScreener | `/tokens/v1/solana/{mints}`, `/token-profiles/latest/v1`, `/token-boosts/latest/v1` | ✅ | nein |
| GeckoTerminal | `/networks/solana/new_pools`, `/networks/solana/pools/{pool}/ohlcv/minute` | ✅ | nein |
| RugCheck | `/v1/tokens/{mint}/report/summary` | ✅ (HTTP 400 „unable to generate report“ bei unbekannten Mints) | nein |
| GoPlus | `/api/v1/solana/token_security?contract_addresses=` | ✅ (`code` 1 = ok, 7012 = keine fungible SPL-Adresse) | nein |
| CoinGecko | `/api/v3/simple/price?ids=solana,usd-coin&vs_currencies=eur` | ✅ | nein (Demo-Key optional) |
| PumpPortal | `wss://pumpportal.fun/api/data`, `subscribeNewToken` | ✅ Bestätigung, dann `create`-Ereignisse | nein |

## Befunde, die das Design beeinflussen

1. **pump.fun-Tokens sind Token-2022** mit den Erweiterungen `metadataPointer` und `tokenMetadata`.
   → Die Security Engine (M4) braucht eine **Erweiterungs-Allowlist**. Harmlos sind z. B. `metadataPointer` und `tokenMetadata`. Kritisch sind u. a. `permanentDelegate`, `transferHook`, `transferFeeConfig` mit Gebühr > 0, `defaultAccountState` = frozen und `nonTransferable`. Unbekannte Erweiterungen gelten als WARNING.
2. **Nicht jede pump.fun-Adresse endet auf „pump“.** Erkennung über Quelle bzw. DEX-ID, nicht über das Adress-Suffix.
3. **RugCheck gab einem wenige Minuten alten Token Score 1 ohne Risiken** (`lpLockedPct` 100 = Bonding Curve).
   → Eine einzelne Quelle ist kein Sicherheitsnachweis. Das bestätigt die Mehrquellen-Regel.
4. **GoPlus `default_account_state`:** `"1"` = initialisiert (normal), `"2"` = eingefroren. Ein naiver Flag-Vergleich hätte hier Fehlalarme erzeugt.
5. **Keine Liquiditätsangabe für Bonding-Curve-Paare** (DexScreener: Feld fehlt; GeckoTerminal: `reserve_in_usd` = null).
   → Wird als „unbekannt“ geführt. Die echte Liquidität kommt aus Jupiter-Quotes (Kauf und Verkauf für die konkrete Größe).
6. **Junge Paare liefern identische Zeitfenster** (m5 = h1 = h6 = h24).
   → `windows_distinct = False`. Solche Fenster zählen nicht als unabhängige Momentum- oder Volumensignale.
7. **Jupiter:** `feeBps` = 10 (0,1 %) in der Quote. Gebührenfelder (`prioritizationFeeLamports`, `rentFeeLamports`, `signatureFeeLamports`) sind vorhanden und fließen ins Kostenmodell. Jupiter routet pump.fun-Tokens auch auf der Bonding Curve. **Die Einheit von `priceImpactPct` ist nicht eindeutig.** Der Bot berechnet die Preiswirkung selbst aus Hin- und Rück-Quote.
8. **GeckoTerminal-OHLCV** kommt absteigend sortiert. Der Adapter sortiert aufsteigend.
9. **Wechselkurs zum Prüfzeitpunkt:** 1 SOL ≈ 54,81 € (CoinGecko). Die Miete für ein Token-Konto (~0,00204 SOL) entspricht damit ca. 0,11 €.

## Noch nicht verifiziert (folgt mit dem jeweiligen Meilenstein)

- Helius (RPC/WebSocket/Enhanced Transactions): braucht deinen kostenlosen Key (M3/M9)
- Jupiter `/order` mit `taker` und `POST /execute`: erst in M10, nur Simulation, kein Senden
- Jito DontFront: M10
- Telegram Bot API: M8 (Host ist bereits freigegeben)
