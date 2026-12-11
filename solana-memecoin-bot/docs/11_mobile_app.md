# Handy-App (Überwachung)

Die Handy-App ist eine Web-App (PWA), die der Bot selbst ausliefert. Du installierst nichts aus einem App-Store,
sondern legst sie aus dem Browser auf den Startbildschirm. Sie zeigt, was der Bot **auf deinem PC** gerade tut.

**Ehrliche Grenzen**

- Der Bot läuft nur, solange die Anwendung auf dem PC offen ist (Sitzungsbetrieb, E8). Ist sie zu, zeigt die App
  „Bot ruht“. Sie zeigt dann keine alten Zahlen an, denn API-Daten werden nie zwischengespeichert.
- Es gibt keine Push-Benachrichtigungen aus der App. Für Push bleibt Telegram zuständig (`docs/08_dashboard_telegram.md`).
  Die App fragt alle 5 Sekunden nach, aber nur solange sie geöffnet ist.
- Der Fernzugriff läuft über **Tailscale**, ein privates Netz zwischen deinen Geräten. Wie in der Tailscale-Doku
  beschrieben, wird dabei der PC-Name im öffentlichen Certificate-Transparency-Log sichtbar, die Inhalte nicht.
  Ob dein Tailscale-Konto kostenlos ist, hängt von deren aktuellem Tarif ab. Für eine private Nutzung gibt es einen
  kostenlosen Tarif, aber prüfe ihn bitte selbst.

## Was das Handy darf – und was nicht

| Vom Handy möglich | Nur am PC |
|---|---|
| Kapital, G/V, offene Positionen, abgeschlossene Trades, Vorfälle, Ereignisse ansehen | Notfall-Stopp quittieren |
| WARNING-Freigaben erteilen/ablehnen | Käufe wieder erlauben |
| Pausieren, Fortsetzen, Käufe sperren | Limits, Strategien, Lernsystem |
| **Notfall-Stopp** (Bestätigungswort `STOPP`) | Live-Modus, Beenden, Steuer-Export |

Die Sperren gelten doppelt: Der Handy-Server kennt die übrigen Endpunkte gar nicht, und die Steuerungsschicht
(`runtime/control.py`) lehnt jede andere Aktion für den Akteur `mobile` ab. Mit „Fortsetzen“ lässt sich ein
Notfall-Stopp nicht aufheben.

## Einrichtung (einmalig)

1. **Tailscale installieren**, auf dem Windows-PC und auf dem Handy (App Store / Play Store), und dich auf beiden
   mit demselben Konto anmelden.
2. **HTTPS-Zertifikate** im Tailnet erlauben. Tailscale fragt beim ersten `tailscale serve` selbst danach.
   Dafür muss MagicDNS an sein, was der Standard ist.
3. **Bot-Konfiguration** in `config/trading.yaml`:

   ```yaml
   mobile:
     enabled: true
     port: 8765
     hostname: "mein-pc.tail1234.ts.net"   # dein PC-Name aus der Tailscale-App (für QR-Code und strengere Prüfung)
     tailscale_login: "du@example.com"     # empfohlen: nur dein Tailscale-Konto darf zugreifen
   ```

4. **Freigabe ins Tailnet**, einmalig in einer Eingabeaufforderung auf dem PC. Laut Tailscale-Doku unter Windows
   eventuell als Administrator:

   ```powershell
   tailscale serve --bg 8765
   ```

   Damit leitet Tailscale `https://mein-pc.tail1234.ts.net` an `http://127.0.0.1:8765` weiter, nur innerhalb
   deines Tailnets. Mit `--bg` bleibt das über Neustarts erhalten. Zum Abschalten: `tailscale serve reset`.

   > **Niemals `tailscale funnel` verwenden.** Funnel würde die App öffentlich ins Internet stellen. Der Bot lehnt
   > solchen Verkehr ab, weil er keinen Tailscale-Nutzer-Header trägt. Funnel bleibt trotzdem falsch.

5. **Bot starten** (`python -m memebot run`). Im Dashboard unter **Steuerung → Handy verbinden** auf
   **Kopplungscode erzeugen** klicken.
6. **Auf dem Handy** den QR-Code mit der Kamera scannen. Alternativ `https://mein-pc.tail1234.ts.net/m/` öffnen und
   den Code eintippen. Der Code gilt 10 Minuten und nur einmal.
7. **Zum Startbildschirm hinzufügen**: auf dem iPhone in Safari über Teilen → „Zum Home-Bildschirm“, auf Android in
   Chrome über ⋮ → „App installieren“ bzw. „Zum Startbildschirm“.

Ein gekoppeltes Gerät bleibt 30 Tage angemeldet (`device_days`). Danach koppelst du es neu. Unter Steuerung →
Handy verbinden siehst du alle Geräte und kannst jedes sofort **entfernen**, zum Beispiel wenn das Handy verloren geht.

## Sicherheit im Detail

- Der Handy-Server lauscht **nur auf 127.0.0.1**, das ist fest im Code. Er nimmt keine Verbindungen aus dem
  WLAN/LAN an. Von außen erreichbar ist er nur über `tailscale serve`, das ist die von Tailscale empfohlene Variante.
- **Tailscale-Identität:** Serve setzt `Tailscale-User-Login` und entfernt gefälschte Werte. Anfragen über einen
  `*.ts.net`-Namen ohne diesen Header werden abgelehnt, ebenso fremde Konten, wenn `tailscale_login` gesetzt ist.
  Ein Gerät ist an das Konto gebunden, mit dem es gekoppelt wurde.
- **Kopplung:** 8 Zeichen aus 32 Zeichen ergeben etwa 10¹² Möglichkeiten. Der Code gilt einmal und 10 Minuten.
  Nach 10 Fehlversuchen ist die Kopplung eine Stunde lang gesperrt.
- **Geräte-Token:** 256 Bit Zufall. In der Datenbank liegt nur der SHA-256-Hash. Das Cookie ist `HttpOnly`,
  `Secure` und `SameSite=Strict`, das Token ist widerrufbar und läuft ab.
- **Schreibende Anfragen:** Es werden Origin und ein eigener Header geprüft, und es gibt keine CORS-Freigaben.
  Strenge CSP ohne Inline-Skripte, keine Einbettung in fremde Seiten.
- **Kein Zugriff auf Schlüssel:** Der Handy-Server importiert weder Signer noch Keystore (Architekturtest).
- Der Service Worker hält nur die App-Hülle vor (HTML/CSS/JS/Icons), **nie** API-Antworten.

## Fehlerbilder

| Anzeige | Ursache |
|---|---|
| „Bot ruht“ | Anwendung auf dem PC zu, PC aus/Ruhezustand, Tailscale auf PC oder Handy getrennt |
| „nur über dein Tailnet erlaubt“ | Zugriff ohne Tailscale-Identität (z. B. Funnel) oder anderes Tailscale-Konto |
| „Host nicht erlaubt“ | Adresse passt nicht zu `mobile.hostname` |
| Dashboard: „konnte nicht starten (Port belegt?)“ | Port 8765 ist durch ein anderes Programm belegt. Anderen `port` wählen und `tailscale serve --bg <port>` erneut ausführen. Der Bot läuft ohne Handy-App weiter. |
