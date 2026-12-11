# M4 – Token Security Engine und Rug-Risk-Score

Stand: 11.12.2026. Code: `src/memebot/security/`. Tests: `tests/unit/test_security_*.py`.

## Quellen (unabhängig, parallel abgefragt)

| Quelle | Liefert | Bemerkung |
|---|---|---|
| On-Chain (Solana-RPC `getAccountInfo`) | Mint-/Freeze-Authority, Token-2022-Erweiterungen | Pflicht. Ohne sie gilt immer UNKNOWN. |
| RugCheck `/v1/tokens/{mint}/report` | Top-Holder mit Besitzer, bekannte Pool-/Locker-Konten, Holder-Anzahl, Insider-Erkennung, Risiken, LP-Sperre, `rugged` | **Einzige kostenlose Quelle für die Holder-Verteilung.** Der öffentliche RPC lehnt `getTokenLargestAccounts` mit HTTP 429 ab (geprüft am 11.12.2026). |
| GoPlus `token_security` | mintable, freezable, Transfer-Hook/-Fee, Saldo änderbar, Default-Frozen | Zweite unabhängige Meinung |

Ein Quellenfehler wird gespeichert (`source_errors`) und macht das Ergebnis höchstens strenger, nie sicherer.

## Harte Ausschlüsse (DANGEROUS, Risk 100)

Mint-Authority aktiv · Freeze-Authority aktiv · Permanent Delegate · Transfer Hook mit Programm · Transfer Fee > 0 (oder unbekannt) · Default-Account-State „frozen“ · non-transferable · Mint schließbar · pausierbar · vertrauliche Transfers · GoPlus „Saldo änderbar“ · RugCheck „rugged“ oder Risiko der Stufe `danger` · nicht verkaufbar (keine Route) · Roundtrip-Verlust über Limit · Preis-/Liquiditätseinbruch.

Jede Regel greift, wenn **irgendeine** Quelle sie meldet (die strengere gewinnt). Jede Regel hat einen eigenen Test.

## Weiche Faktoren (Summe = Risk-Score, max. 99)

| Faktor | Punkte |
|---|---|
| Top-10-Holder (ohne Pools/Locker) > 50 / 30 / 20 / 15 % | 40 / 25 / 12 / 6 |
| größter Einzelholder > 10 % / > 5 % | 15 / 5 |
| Insider-Netzwerk erkannt | 25 |
| Top-Holder als Insider markiert | 20 |
| LP nicht gesperrt (normaler AMM-Pool, < 90 %) | 15 |
| unbekannte oder aufrüstbare Token-2022-Erweiterung | 15 (je) |
| Creator hält > 5 % | 10 |
| Quellen widersprechen sich | 10 |
| weniger als 100 Holder | 8 |
| Metadaten änderbar | 5 |
| Paar jünger als 30 / 60 min | 5 / 3 |
| Roundtrip-Verlust über der Hälfte des Limits | 5 |
| RugCheck-Warnungen | 3 je (max. 12) |

## Klassifizierung

- **UNKNOWN:** On-Chain fehlt oder weniger als 2 Quellen erfolgreich.
- **DANGEROUS:** harter Ausschluss oder Score ≥ 50.
- **WARNING:** Score 11–49 oder unvollständige Daten (z. B. Verkaufbarkeit nicht geprüft, Holder-Verteilung fehlt).
- **SAFE:** Score ≤ 10, vollständige Daten.

Automatischer Kauf nur bei **SAFE und Score ≤ `risk.security.max_risk_score` (10)**. WARNING geht in die Freigabe-Warteschlange (M8). Kandidaten und offene Positionen werden alle `recheck_interval_min` (10) Minuten neu geprüft.

## Testkorpus

- Drei echte RugCheck-Berichte vom 11.12.2026 (`tests/fixtures/rugcheck_report_*.json`):
  - **pump AMM (PQC):** Am 10.12. war es Scanner-Kandidat, einen Tag später lag die Liquidität bei ~1.400 $. Ergebnis: DANGEROUS (RugCheck `danger: Low Liquidity`).
  - **Meteora:** Der 65-%-Pool wird korrekt aus der Konzentration herausgerechnet. Ergebnis: WARNING.
  - **Bonding Curve, 5 Holder:** WARNING.
- Synthetische Fälle für jede harte Regel, die SAFE/WARNING-Grenze (10/11 Punkte) und fehlende Quellen.

**Grenze:** Kein Filter erkennt jeden Rugpull. Ein Ersteller kann z. B. über viele frische Wallets verteilt halten, ohne dass RugCheck ein Insider-Netzwerk erkennt. Die Engine senkt das Risiko, sie beseitigt es nicht.

Manuelle Prüfung: `python -m memebot security <MINT>`.
