# M10: Live-Ausführung ohne Senden

**Stand:** Die komplette Kette bis einschließlich der Signatur ist gebaut und gegen Mainnet geprüft. Senden ist im Code abgeschaltet (`hard_limits.LIVE_SUBMISSION_ENABLED = False`). Ein Test schlägt fehl, wenn jemand das ohne dokumentierte Freigabe (`docs/LIVE_FREIGABE.md`) umstellt. **Es wurde keine einzige Transaktion gesendet.**

## Ablauf

```
Bot ──► Jupiter GET /order (taker = deine Wallet, excludeRouters=jupiterz,dflow,okx)
    ──► Signer-Prozess (stdin/stdout, kein Port):
          1. Absicht prüfen (Kauf ≤ 50 USDC, nur gegen USDC)
          2. Transaktion dekodieren, statisch prüfen
          3. eigene Mainnet-Simulation (simulateTransaction, ohne Senden)
          4. Account-Regeln auf aufgelösten Lookup-Tabellen
          5. Salden der eigenen Wallet gegen die Absicht prüfen
          6. Ratenbegrenzung (12/h, 60/Tag, übersteht Neustarts)
          7. erst dann: Signatur
    ──► Jupiter POST /execute   ← GESPERRT (LiveSubmissionDisabled)
    ──► Bestätigung per RPC über die eigene Signatur, tatsächliche Beträge aus den On-Chain-Salden
```

## Was live geprüft wurde (11.12.2026)

- `/order` mit `taker` liefert eine unsignierte v0-Transaktion. Bei kleinen Beträgen wählt Jupiter RFQ („jupiterz“): gasless, ein Market-Maker als Gebührenzahler, zwei Signer, Programm `61DFfe…`.
- `excludeRouters=jupiterz,dflow,okx` wirkt: Der Router wird „metis“ (Aggregator v6) mit genau einem Signer, und die eigene Wallet zahlt die Gebühren. Nur solche Transaktionen signiert der Signer. RFQ wird abgelehnt.
- Programme einer echten Metis-Transaktion: ComputeBudget, Associated Token Account, SPL Token, Jupiter v6 (`JUP6Lkb…`), mit Lookup-Tabellen.
- `simulateTransaction` auf dem öffentlichen RPC liefert `preTokenBalances`/`postTokenBalances`, `preBalances`/`postBalances` und `loadedAddresses`.
- Die Abnahme lief so: eine echte Order für eine öffentliche, gedeckte Wallet, die echte Simulation und alle Signer-Prüfungen bestanden (exakt −1,000000 USDC, BONK erhalten, ca. 0,00076 SOL Miete und Gebühren). Signiert wurde nicht, denn es war eine fremde Wallet. Test: `MEMEBOT_INTEGRATION=1 pytest tests/integration -k signer_pipeline`.
- Probelauf mit einer neuen, leeren Test-Wallet: Jupiter antwortet `errorCode 1 „Insufficient funds“`. Der Bot meldet das genau so; nichts wurde signiert, nichts gesendet.

## Was der Signer ablehnt (Sicherheitstests `tests/security/test_signer.py`)

- **Statisch:**
  - fremde SOL-Überweisung
  - System-`Assign`
  - Token-`Transfer`/`TransferChecked`/`Approve`/`ApproveChecked`/`SetAuthority`/`MintTo`/`Burn`/`Freeze`
  - `CloseAccount` an ein fremdes Ziel
  - nicht erlaubtes Programm
  - zweiter Signer oder fremder Gebührenzahler
  - Legacy-Transaktion
  - Priority-Fee über 0,002 SOL oder Compute-Limit über 1,4 Mio.
  - Kaufbetrag über 50 USDC
- **Simulation:**
  - fehlgeschlagene Simulation
  - fehlende Saldenangaben (fehlend ≠ sicher)
  - nicht auflösbare Lookup-Tabellen
  - mehr ausgegeben als geplant
  - weniger erhalten als das Minimum
  - Abfluss eines anderen Tokens
  - Token-Konto wechselt den Besitzer
  - mehr als 0,01 SOL Abfluss
  - Wallet würde einem anderen Programm übertragen
- **Schlüssel:**
  - nie in `repr`, Logs, Fehlermeldungen oder pickle
  - der Prozess kennt nur die Operationen `pubkey` und `sign_swap`; Export, Überweisung und freies Signieren gibt es nicht
- **Architektur:**
  - Der Signer importiert keine Bot-Logik.
  - Nichts im Code ruft `sendTransaction` auf.
  - `execute` prüft als Erstes die Sende-Sperre.

## Unklare Ausgänge

- Wurde eine Transaktion gesendet, aber nicht bestätigt, wird sie **nie** stillschweigend als fehlgeschlagen gebucht. Die Order geht auf `STUCK`, es entsteht ein kritischer Vorfall, und Käufe werden gesperrt.
- Die Sperre überlebt Neustarts, bis du sie im Dashboard selbst aufhebst.
- Die Recovery schlägt beim Start offene Live-Orders per Signatur nach.
- Der Reconciler gleicht im Live-Betrieb alle 60 s die Wallet mit den Positionen ab: fehlende, zu wenige, zu viele oder unbekannte Tokens. Bei fehlenden Tokens sperrt er Käufe.

## Wallet anlegen (für später, M12)

```
python -m memebot.signer create-keystore --keystore "<Datenordner>\secrets\wallet.json"
python -m memebot live-check <TOKEN-MINT> --usdc 1     # Probelauf: Order → Prüfung → Signatur, sendet NICHT
```

- Erzeugt eine **neue** Wallet. Der Schlüssel wird mit scrypt und AES-256-GCM verschlüsselt und nur mit deiner Passphrase geöffnet.
- Die Passphrase geht über stdin an den Signer-Prozess, nie als Argument, Umgebungsvariable oder in Logs.
- Nur so viel einzahlen, wie der Bot handeln darf.

## Ehrliche Grenzen

- **Prozess-Trennung unter Windows:** Der Signer läuft als eigener Prozess desselben Benutzers. Das schützt vor Fehlern in der Bot-Logik, im Dashboard oder in Abhängigkeiten. Es schützt nicht vor Schadsoftware, die mit deinen Benutzerrechten läuft. Dagegen helfen nur eine separate Wallet mit begrenztem Guthaben und die harten Betragsgrenzen.
- **Jito/„DontFront“: nicht umgesetzt.** Das geht nur mit eigenem Senden (Plan-Variante B). Bei `/execute` übernimmt Jupiter das Landen der Transaktion. Den MEV-Schutz bilden hier die enge Slippage (`otherAmountThreshold`), der Signer prüft das Minimum.
- **`/execute`-Antwortformat:** Verifiziert ist nur die Anfrage (`signedTransaction`, `requestId`). Die Antwort wird bewusst nicht ausgewertet: Ob die Transaktion gelandet ist, prüft der Bot selbst per RPC über die eigene Signatur. Dieser Pfad ist mit Fakes getestet, aber nie gegen Mainnet gesendet worden.
- **Vor M12 noch zu tun:**
  - `build_bot` verweigert den Live-Modus weiterhin. Signer-Prozess, `LiveExecutor`, Reconciler und Recovery sind gebaut, werden aber erst mit deiner Freigabe in die Sitzung eingehängt.
  - Das Live-Startkapital muss dann aus dem On-Chain-USDC-Bestand kommen (heute: Konfigurationswert wie im Paper-Modus).
- **Öffentlicher RPC:** stark limitiert (Simulationen werden bei 429 bis zu 4-mal versucht). Für den Live-Betrieb ist ein eigener RPC-Schlüssel (z. B. Helius Free) sinnvoll.
