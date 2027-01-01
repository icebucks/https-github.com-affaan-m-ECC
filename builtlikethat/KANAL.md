# Wait, That's Why?! – TikTok-Kanal (Englisch, Arbeitsname „Built Like That“)

**Format:** 40–60 s Cartoon-Story-Explainer. Figuren mit großen Köpfen in einfachen 3D-artigen Räumen. Ein Erzähler (Kokoro „am_michael“, Tempo 1.08, lokal und kostenlos; Fallback Piper mit `BLT_TTS=piper`) und Wort-für-Wort-Untertitel im unteren Drittel. Etwa alle 1,5 s ein Schnitt (rund 30 Shots pro Folge).

**Viral-Regeln (seit v2 von #1):**
1. Der Hook ist ein Konflikt, kein Fakt: Satz 1 bringt die absurde Idee, Satz 2 „Everyone laughed“, Satz 3 den heutigen Riesenerfolg (konkrete Zahl). Das alles in den ersten 9 s.
2. Der Hook-Text steht ab Bild 0 im Bild, ohne Einblenden.
3. Es gibt Gegenspieler (die Lacher, Zweifler) mit eigenen Großaufnahmen und Reaktionen.
4. Etwa alle 1,5 s ein Schnitt, abwechselnd Totale und Großaufnahme. Jeder Schlüsselbegriff bekommt ein SFX.
5. Das Ende ist ein Callback auf die Gegenspieler und spielt im selben Set wie Bild 0, damit der Loop nahtlos ist.
**Wechsel:** abwechselnd 🛠 *Why it's built like that* (versteckter Design-Grund) und 💡 *Inventor story* (Erfindung, Fehlschlag, Wendung).

## Profil (neu 07.12.: läuft auf dem bisherigen GTA-TikTok-Konto → `tiktok_upload.py --account virlix`)
- **Name:** **Wait, That's Why?!** (die Reaktion, die jede Folge auslösen soll – merkt man sich, und „Follow for the next WAIT, THAT'S WHY?!“ steht am Ende jeder Folge)
- **Handle:** `@waitthatswhy` (falls vergeben: `@wait.thatswhy`, `@waitthatswhy.daily`)
- **Bio TikTok (≤ 80 Zeichen):** `The secret stories behind everyday things 🤯 New cartoon story every day 👇`
- **Ausführliche Beschreibung (YouTube/Instagram/Linktree):**
  > Why does your pen cap have a tiny hole? Why was bubble wrap supposed to be wallpaper? Every day we tell one short cartoon story about the hidden reason behind something you use all the time – the failed inventions, the lucky accidents and the clever design tricks nobody told you about. Real facts, under a minute, one "wait, that's why?!" moment. Follow so you never miss the next one.
- **Profilbild:** `out/avatar.png` (Al auf gelbem Bubble-Wrap-Hintergrund) – `python3 builtlikethat/avatar.py`
- Ordner und Code heißen weiter `builtlikethat/` (Arbeitsname).

## Erzählregeln (aus dem Referenzvideo abgeleitet)
1. **Satz 1 = Hook mit Widerspruch** („Two engineers glued two shower curtains together and tried to sell it as wallpaper.“). Bild 0 zeigt sofort das Kernbild. Oben steht 3 s lang ein Hook-Text.
2. **Außenseiter + Spott/Fehlschlag:** Niemand will es, es floppt, jemand lacht.
3. **Wendung:** Ein unerwartetes Problem, für das genau das „Falsche“ die Lösung ist.
4. **Auflösung + Rückbezug auf Satz 1** (Loop: Das letzte Bild ≈ das erste Bild).
5. **Nur echte, nachprüfbare Fakten.** Personen werden nicht frei erfunden. Gespielte Szenen ja, erfundene Zitate nein. Ist eine Quelle unsicher, wird es weggelassen oder als „legend“ gekennzeichnet.
6. Schlüsselwörter in `*…*` erscheinen in den Untertiteln gelb.

## Pipeline
```
cd builtlikethat
python3 epNN_xxx.py still     # Kontaktbogen qa/<NAME>_sheet.jpg (1 Bild pro Shot)
python3 epNN_xxx.py render    # out/<NAME>.mp4 (Video + Stimme + Musik + SFX, -14 LUFS)
python3 ../clips/tiktok_upload.py --account builtlikethat draft out/<NAME>.mp4
```
- `voice.py`: Kokoro-TTS (venv `~/.venv-clipsai`, `tts_kokoro.py`; Piper per `BLT_TTS=piper`) pro Zeile, Wort-Zeitstempel per faster-whisper (Audio auf 16 kHz). `say=` dient für die Aussprache (z. B. „I. B. M.“).
- **3D-Kulissen** (`sets/scenes.js`): three.js-Szenen (garage, livingroom, doorstep, seal, greenhouse, computer_room, road, factory, globe). Mit Licht, weichen Schatten, Holz-, Fliesen- und Glas-Materialien gerendert in Headless-Chromium (`sets/run.js`, ~0,4 s pro Bild). Einmalig `cd sets && npm install` (three@0.170.0).
- `blt3d.py`: `Shot3D(t0, set, (Cam von, Cam nach), state, draw)`. Die Kamera fährt in 3D. `place(cam, x, z)` stellt die 2D-Figuren perspektivisch korrekt auf den 3D-Boden. Hintergrundbilder liegen in `out/frames_epNN/` (Cache; nach Änderungen an Szenen oder Kamera löschen).
- `blt.py`: Figuren (`Guy`: Ausdrücke, Arme, Gehen, Sitzen), Kulissen-Bausteine (`wall`/`floor`/`window`/`box3d` in Ein-Punkt-Perspektive), Requisiten, Untertitel, Shot-Liste mit Kamerafahrt pro Shot.
- Neue Folge: `epNN_lines.py` (Erzähltext) plus `epNN_xxx.py` (Shots über `wt(zeile, wort)`).

## Themenliste (✅ = Fakten geprüft, 🔎 = vor dem Bau prüfen)
| # | Art | Thema | Kern |
|---|---|---|---|
| 1 | 💡 | ✅ Bubble Wrap | 1957 als Tapete gedacht, dann Gewächshaus-Isolierung, dann IBM-Computer-Versand |
| 2 | 🛠 | ✅ Loch in der Kugelschreiberkappe | Erstickungsschutz, ISO 11540 (min. 8 l/min Luft) |
| 3 | 💡 | ✅ Mikrowelle | Percy Spencer, geschmolzener Schokoriegel am Radar-Magnetron (1945) |
| 4 | 🛠 | ❌ (nur Blogquellen) Loch unten im Vorhängeschloss | Wasser läuft ab, friert nicht ein |
| 5 | 💡 | ✅ Post-it | „Misslungener“ schwacher Kleber (Silver, 1968) + Lesezeichen im Gesangbuch (Fry, 1974) |
| 6 | 🛠 | ✅ Stoppschild achteckig | Form von hinten erkennbar, 1920er-Regel „mehr Ecken = mehr Gefahr“ |
| 7 | 💡 | ✅ Play-Doh | War Tapetenreiniger, wurde Spielzeug |
| 8 | 🛠 | ✅ Rillen am Münzrand | Gegen das Abschneiden von Silber (Newton als Münzmeister) |
| 9 | 💡 | ✅ Sekundenkleber | Harry Coover, zweimal als „zu klebrig“ verworfen |
| 10 | 🛠 | ✅ Nieten an Jeans | Jacob Davis + Levi Strauss, Patent 1873 |
| 11 | 💡 | ✅ Klettverschluss | George de Mestral, Kletten im Hundefell |
| 12 | 🛠 | ✅ Pfeil an der Tankanzeige (Jim Moylan, Ford 1986) | Zeigt die Tankseite |
| 13 | 💡 | ✅ Herzschrittmacher (BLT13) | Greatbatch, falscher Widerstand eingebaut (1956) |
| 14 | 🛠 | ✅ Ampel: Rot oben (BLT12) | Erkennbarkeit auch bei Farbenblindheit |
| 15 | 💡 | ✅ Sicherheitsglas (BLT15) | Bénédictus, heruntergefallener Kolben (1903) |
| 16 | 🛠 | ✅ Loch im Flugzeugfenster (BLT14) | Druckausgleich: Außenscheibe trägt die Last, Mittelscheibe ist Reserve; gegen Beschlagen |
| 17 | 🛠 | ✅ Runde Gullydeckel (BLT16) | Kreis = überall gleich breit → kann nicht ins eigene Loch fallen; eckiger Deckel rutscht über die Diagonale durch; rollbar, kein Ausrichten |
| 18 | 💡 | ✅ Slinky (BLT17) | Richard James 1943: Feder fällt vom Regal und „läuft“; Betty findet den Namen im Wörterbuch; 400 Stück in 90 Minuten (1945) |
| 19 | 🛠 | ✅ Löcher im Cracker (BLT18) | „Docking“: Dampf entweicht durch die Löcher → keine großen Blasen, flach, gleichmäßig, knusprig; Austern-Cracker ohne Löcher gehen rund auf |
| 20 | 💡 | ✅ Eis am Stiel / Popsicle (BLT19) | Frank Epperson (11) vergisst 1905 seine Limonade mit Rührstab draußen, sie gefriert; „Epsicle“ → Kinder sagen „Pop's 'sicle“; Patent 1924 |
| 21 | 🛠 | ✅ Dellen im Golfball (BLT20) | Glatter Ball fliegt etwa halb so weit; Golfer merkten, dass zerkratzte Bälle weiter flogen → Dellen halten die Luft länger am Ball, kleinerer Wirbel, etwa halber Luftwiderstand; Dellenball 1905 patentiert |
| 22 | 💡 | ✅ Liquid Paper / Tipp-Ex (BLT21) | Sekretärin Bette Nesmith sieht Schildermaler Fehler übermalen, mischt weiße Farbe in der Küche, wird gefeuert, verkauft 1979 für 47,5 Mio. $ an Gillette |
| 23 | 🛠 | ✅ Gelbe Schulbusse (BLT22) | Wegen der Buchstaben: Schwarz auf diesem Gelb ist in der Dämmerung am besten lesbar; 1939 Konferenz von Frank Cyr, etwa 50 Farben an der Wand, 7 Tage; bis heute kein Bundesgesetz |
| 24 | 💡 | ✅ Silvester-Ball am Times Square (BLT23) | Idee stammt von Zeitbällen für Schiffe: Ball am Hafenturm fällt täglich zur selben Zeit, damit Uhren stimmen; New York braucht 1907 Ersatz fürs verbotene Feuerwerk; nur 1942/43 kein Ball |
| 25 | 🛠 | ✅ Drahtkorb am Champagner (BLT24) | Etwa dreifacher Reifendruck, Korken bis 50 mph; Schnur wurde von Ratten gefressen, Hartes schnitt in den Korken → 1844 Metallplatte dazwischen; sechs halbe Drehungen ohne belegten Grund |
| 26 | 💡 | ✅ Laufband als Gefängnisstrafe (BLT25) | England 1818: Ingenieur baut Stufenrad gegen untätige Gefangene, bis zu 10 Stunden am Tag schweigend vor der Wand, viele Räder mahlten nichts; 1902 abgeschafft; Bill Staub baut in den 60ern eins für zu Hause und läuft noch mit 96 |
| 27 | 🛠 | ✅ Bürsten an der Rolltreppe (BLT26) | Nicht zum Schuheputzen: Sie kitzeln den Fuß weg vom Spalt zwischen Stufe und Wand; 1898 gab es in London Brandy nach der Fahrt; Unfall 1979 in Birmingham als Anstoß; in der EU seit 2005 Pflicht für neue Rolltreppen |

## Posten
- 1 Folge/Tag (Start: 3–4 pro Woche, bis sich die Pipeline eingespielt hat).
- Zielgruppe USA/UK: posten **18–21 Uhr deutscher Zeit** (US-Vormittag/Mittag) oder per TikTok-Zeitplan.
- TikTok: **nur als Entwurf in die Inbox** (wie bei den anderen Kanälen); veröffentlicht wird in der App mit Caption und KI-Label („AI-generated“ an, da die Stimme synthetisch ist).
