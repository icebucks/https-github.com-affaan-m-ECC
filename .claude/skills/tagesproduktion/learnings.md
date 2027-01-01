# Learnings & Experimente (neueste oben)

Format: Datum · Kanal · was geändert/ausprobiert · warum · woran messen · Ergebnis (nachtragen)

- **03.12.2026 · Fehler + Regel (BeyondExcuses):** CTA von Part 41 versprach ein anderes Thema als Part 42 → neu gerendert, doppelter Entwurf. **Regel:** Beim Schreiben der zweiten Folge eines Laufs IMMER den CTA der ersten gegenprüfen (`grep -n "^CTA" epNN_v2.py`). Außerdem: Loop-Prüfung knapp über 12 → mit einem Bild-Vergleich (erstes vs. letztes Bild, Raster 270×240) die Ursache finden; meist Bewegungsphase/Position, die genau auf dem **letzten Frame (t = T_END − 1/30)** wieder dem Frame 0 entsprechen muss.

- **01.12.2026 · Ausfall + Fehler:** 28.–30.11. kein Tageslauf (geplante Aufgabe ist danach nicht gefeuert, `last_fired_at` 26.11.) und der **YouTube-Refresh-Token ist abgelaufen** (`invalid_grant`, ~7 Tage nach dem Login vom 21.11. → typisch für eine Google-OAuth-App im Modus „Testing“). Abhilfe: in der Google Cloud Console den OAuth-Zustimmungsbildschirm auf **„In Produktion“** stellen, dann neu anmelden (`yt_auth.py login`). **Regel:** Jeder Lauf prüft zuerst `yt_stats.py` – schlägt der Token fehl, sofort Login-Link als Datei an die Person, BeyondExcuses/VirlixYT trotzdem produzieren. Fehler: Part 36 vor `retention_qa` hochgeladen (1 s Stillstand, Loop 13,6) → korrigiert und neu hochgeladen, die Person muss den alten Entwurf löschen. **Nie vor ✅ hochladen.**

- **26.11.2026 · Verbesserung des Tages (Virlix):** erster Walkthrough komplett aus einem **Twitch-VOD** (yt-dlp/`vod_cut.py`, itzradflemix): Missionsname vom Titelbild („Just Like Paradise“), Fehlversuch (WASTED) und Menüs herausgeschnitten, ~19 min. Funde: `walkthrough.py scan` erkennt die pinken Pausenmenüs dieses Streams nicht → Menüs per 6-s-Kontaktbogen von Hand finden. **Vor der Mission liegen oft Zwischensequenzen mit freizügigen Strandszenen** – der Cold Open hatte sie als „stärksten Moment“ gewählt → Startpunkt nach der Szene setzen und die ersten 12 s des Renders immer ansehen. VOD-Ausschnitte lückenlos planen (Bereiche überlappten/fehlten). Messen: Wiedergabezeit/Ø-Dauer des 19-min-Walkthroughs vs. 9-min-Compilation. Ergebnis: _offen_

- **25.11.2026 · Verbesserung des Tages:** Shorts doppelt verwerten – die VirlixYT-TikToks vom 25.11. (Tow Truck, Boat Escape) laufen am 26.11. als YouTube-Shorts (TikTok und YouTube haben verschiedene Publikum). Spart Sichtung/Schnitt. BeyondExcuses: Figuren **hinter** einer Theke (Unterkörper verdeckt) lösen Überschneidungen in engen Innenräumen; Loop per Schnitt auf „nächstes Rennen“ (Weißblitz) statt Rückweg. Messen: Aufrufe der YT-Shorts vs. die Erstveröffentlichung auf TikTok. Ergebnis: _offen_

- **24.11.2026 · Quellen-Check Virlix:** Von 5 aufgenommenen No-Commentary-Kanälen waren nur 2 brauchbar: warypacelive = Streamer-Overlay-Banner (verworfen), rawgameplay67 = 2. Block 15 min nur Karte (AFK), shmotcollector = **russische UI/Untertitel** (nur Fahrszenen ohne Text nutzen), vicedetourlive nach 6 min offline. **Regel:** immer 3–4 Kanäle parallel aufnehmen, nach 5 min Kontaktbogen + 60-s-Whisper und sofort aussortieren; nicht-englische UI nur für textfreie Fahrszenen. Ungenutzte Blöcke älterer Aufnahmen (hier 00mute 21.11. 0926/1002) sind eine gute Reserve – vorher `compilations.md` auf Doppel prüfen.
- **24.11.2026 · Verbesserung des Tages (BeyondExcuses):** Loop = **Moral als Bild** – Part 29 endet mit demselben Spiegel-Selfie wie Frame 0, aber erst NACH dem Satz („Lift first. Post later.“). Part 28: Gegenstand als Uhr (Kerze brennt ab statt Zähler-Chip allein). Messen: Ø-Wiedergabe > 100 % (Loops) und Shares Part 28 (Paare, teilbar) vs. Part 29 (Sport). Ergebnis: _offen_

- **23.11.2026 · Quellen-Check:** 00mute (Titel „Funny Moments | Epic Fails | WTF“) sendet zeitweise einen **„WTF Recap“ mit Clips ANDERER Streamer** (Facecams, Kick/Twitch-Wasserzeichen) → **nicht verwendbar**. Vor jeder Nutzung Kontaktbogen prüfen: Facecam/fremde Logos = verwerfen. Ersatz-Quelle für Shorts diesmal die Story-Aufnahme (silentcontrollertv).
- **23.11.2026 · Verbesserung des Tages:** BeyondExcuses erstes **teilbares** Thema (Part 27 „Always Late vs Always Early“, Split-Screen) + Umstellung auf 2 Folgen/Tag + „Follow ·“ im CTA. Messen: Shares und neue Follower von Part 27 vs. Part 26 (gleicher Tag). Ergebnis: _offen_

- **23.11.2026 · BeyondExcuses · Zuschauer-Kommentar Part 24:** „bro front raises 100 kg ☠️“ – die Figur hebt 100 kg mit gestreckten Armen vor dem Körper. **Regel:** Alltags-/Sportbewegungen realistisch posen (Schulterdrücken = Ellbogen gebeugt, Stange über dem Kopf; Kniebeuge, Kreuzheben korrekt), sonst wird der Fehler zum Thema. Kommentar selbst = gutes Engagement → mit Humor antworten („100 days of 1% = superhuman shoulders 😤💪“).
- **23.11.2026 · BeyondExcuses · Posting:** Caption wurde als Kommentar statt in die Beschreibung gepostet → im Tagespaket klarer trennen („Beschreibung“ vs. „Pin-Kommentar“).

- **22.11.2026 · VirlixYT · TEST „Waffen vs. ohne Waffen“ (läuft bis ~29.11.):** Pawn Shop / Shootout 0 Aufrufe, laut TikTok-Analyse aber **nicht eingeschränkt**. Hypothese: realistische Waffengewalt wird still weniger verteilt. Ab 23.11. pro Tag 1 VirlixYT-Short **ohne Waffen** (Crash/Stunt/NPC-Chaos) + 1 **mit Action**; im Tagespaket markieren („Test: ohne Waffen“ / „Test: Action“). Auswerten: Ø Aufrufe nach 48 h je Gruppe. Bis dahin Pawn Shop/Shootout nicht löschen/neu posten.

- **22.11.2026 · VirlixYT (TikTok) · erste Zahlen (22:56):** „Scooter vs City Bus“ (25 s, Fail/Crash, Hook mit Spannung „…then the bus showed up“) **503 Aufrufe, 18 Likes (3,6 %)** · „Hazmat Suits“ (dunkel, ruhig, keine Pointe) 3 · Pawn Shop 0 / Shootout 0 (erst 3–6 h alt, Schübe abwarten; Shootout ohne Titelbild gepostet).
  → **Regel:** VirlixYT-/YouTube-Shorts bevorzugt **Fails, Crashes, Fahrzeug-Missgeschicke, NPC-Chaos**; hell und klar lesbar; Hook als Spannungs-/Neugier-Satz statt Beschreibung; 20–30 s, Pointe am Ende. Nachtszenen nur mit gut sichtbarer Pointe.

- **22.11.2026 · Virlix · erster Walkthrough + Playlist:** „Whitetail Doe Night Hunt“ (Mo 23.11. 19:00), neue Playlist „GTA 6 Walkthrough (No Commentary)“; eigenes Thumbnail jetzt erlaubt (Kanal verifiziert). Qualität vor Menge: nur 1 Short statt 2 (zweiter hatte keine Pointe). Messen: Aufrufe/Ø Wiedergabe Walkthrough vs. Compilations nach 7 Tagen, Herkunft „Suche“ (Walkthroughs sollten über Suche wachsen). Ergebnis: _offen_
- **22.11.2026 · Werkzeug:** `walkthrough.py scan` braucht `tesseract` (`apt-get install -y tesseract-ocr tesseract-ocr-eng`) – in frischen Containern zuerst installieren.

- **21.11.2026 · Virlix · compile.py v2:** Cold Open („COMING UP“, 3–4 × 1,8 s), xfade-Übergänge 0,15–0,45 s mit Whoosh,
  Jump-Cuts (`cont`), Countdown #6→#1. Warum: Recherche (Hook in den ersten Sekunden, Totzeit raus, kurze Übergänge).
  Messen: Zuschauerbindung nach 30 s und durchschnittliche Wiedergabedauer – Night Missions (v1-Stil, 21.11.) vs.
  Robbery v2 (22.11.). Ergebnis: _offen_
- **21.11.2026 · Virlix · Shorts gestartet** (13:00 / 17:00, je mit Link zur Compilation). Messen: Abos aus Shorts,
  Aufrufe in 48 h. Ergebnis: _offen_
- **21.11.2026 · Virlix · Fehler:** Pawn-Shop-Short hatte 3 s Standbild am Anfang (Keyframe-Seek in .ts) → `exact_src`.
- **21.11.2026 · BeyondExcuses · 3 Folgen/Tag** statt 1; Cliffhanger „Part N next“ statt „tomorrow“.
  Messen: Aufrufe je Folge vs. vorher (Part 13–16). Ergebnis: _offen_
- **22.11.2026 · BeyondExcuses · Retention-Standard v2, erste Zahlen** (Screenshots TikTok Studio, ~15:40):
  Part 20 v2 (12,5 s, 09:07 gepostet): 824 Aufrufe, Ø 9,5 s (76 %), 47,7 % ganz gesehen, 8 Likes, 1 Kommentar, 3 Saves, 0 Shares, 0 Follower.
  Part 21 v2 (12,5 s, 14:33): 644 Aufrufe nach ~1 h, Ø 11,2 s (89 %, Loop wirkt), 42,8 % ganz gesehen, 4 Kommentare, 2 Saves, 0 Shares, 0 Follower.
  Vorher Part 19 (17 s): Ø 7 s (41 %). → Ø-Wiedergabe fast verdoppelt, Ziel „≥ 60 % der Länge“ erreicht.
  Offen: 3-s-Wert (Ziel ≥ 70 %) – Kurve „Zuschauerbindung“ fehlt noch. Problem: Cover waren die alten und verraten die Pointe
  („2 HOURS / PAGE 1“, „$0 VS $400“) → ab jetzt Cover mit der offenen Frage (wie der Hook). Follower/Shares weiter 0.

## 07.12.2026 – Story-Kanal „Wait, That's Why?!“ #1 v2: Viral-Schnitt
- **Was:** Pilotfolge neu gebaut:
  - Konflikt-Hook in 9 s („Everyone laughed … billions“) mit Geldzähler.
  - Hook-Text ab Bild 0.
  - 31 statt 18 Schnitte (Ø 1,6 s).
  - Gegenspieler (Lacher) mit Großaufnahmen und ein Callback-Ende im selben Set wie Bild 0 (Loop).
  - Kokoro-Stimme statt Piper.
- **Warum:** Die Viralitätsbewertung von v1 ergab 5,5/10: monotone Stimme, kein Konflikt, zu langsamer Schnitt, kein Gegenspieler.
- **Messen:** Ø-Wiedergabe und Rewatch-Rate von #1 v2 (Screenshot von der Person). Ziel: > 70 % gesehen; Abbruch nach 0:02 < 30 %.
- **Regeln übernommen** in `builtlikethat/KANAL.md` („Viral-Regeln“).
- **Tageslauf-Planung:** Die Story-Folge, die heute hochgeladen wird, deckt den nächsten Tag ab. #2 (Stifthülle mit Loch) wird im nächsten Lauf für den 09.12. gebaut.

## 08.12.2026 – Story-Kanal #2: wiederverwendbare 3D-Sets
- **Was:** Drei neue Sets in `builtlikethat/sets/scenes.js`:
  - `office`: Büro mit Schreibtischen, Stiftebecher und Drehstuhl.
  - `classroom`: Tafel und Kinderpulte.
  - `macro`: Riesen-Objekt auf dem Tisch, schematische Röhre mit Luftpartikeln und Messuhr.
- **Hilfsfunktion:** `chew()` legt der Figur die Hand mit Stift an den Mund.
- **Warum:** Erklärfolgen (Designgründe) brauchen Nahaufnahmen von Objekten und eine Mechanik-Visualisierung. Diese Sets lassen sich wiederverwenden (z. B. Vorhängeschloss-Loch, Münzrand).
- **Messen:** Bauzeit #2 ≈ 1 Lauf, 2 Kontaktbögen. Bei #3 prüfen, ob ein vorhandenes Set reicht.
- **Kadrage-Regel:** Bei 9:16 und fov 50 ist das Bild auf 4 m Abstand nur ±1,1 m breit. Nebenfiguren stehen deshalb bei |x| ≤ 0,9, sonst sind sie aus dem Bild (passiert bei #1 und #2 im ersten Kontaktbogen).

## 09.12.2026 – Story-Kanal #3: Requisiten, die Figuren halten
- **Was:**
  - Der $2-Schein wird mit beiden Händen vor der Brust gehalten (Hände an den Schein-Kanten), nicht an einer Hand.
  - Wichtige Requisiten stehen auf dem Tisch **zwischen** den Figuren (x −0,55…0,55), nicht hinter ihnen.
- **Warum:** Im ersten Kontaktbogen von #3 waren drei Fehler zu sehen:
  - Ein Schein an der rechten Hand ragte in Großaufnahmen aus dem Bild.
  - Ein Schein verdeckte das Gesicht.
  - Eine Figur vor dem Tisch verdeckte das Ei. Grund: 2D-Figuren liegen immer über dem 3D-Bild.
- **Messen:** Kein Requisit im ersten Kontaktbogen abgeschnitten oder verdeckt.
- **Schon bewährt:** Die neuen Sets `lab` und `kitchen` sind wiederverwendbar (Erfinder-Geschichten mit Labor bzw. Alltagsgegenstände).

## 10.12.2026 – Story-Kanal #4: Schildtexturen und Themenwahl
- **Was:**
  - Canvas-Texturen auf Zylinder-Deckflächen (Schilder) brauchen eine Texturdrehung: Kreis und Achteck π/2, Raute −π/4.
  - Beim Achteck `thetaStart = π/8` setzen, nicht das Mesh drehen.
  - Themen nur mit belastbaren Quellen (Behörde, Patent, Fachmagazin). Das Vorhängeschloss-Loch wurde verworfen, weil es nur Blogquellen gab. Stattdessen kam das Stoppschild (FHWA-MUTCD-Geschichte).
- **Warum:** Im ersten Kontaktbogen stand „STOP“ um 90° gedreht. Außerdem verdeckten Köpfe die Schilder, weil 2D-Figuren immer über dem 3D-Bild liegen. Lösung: Kamera höher, Figuren seitlich und weiter vorn.
- **Messen:** Ab #5 im ersten Kontaktbogen keine gedrehten oder verdeckten Schildtexte.

## 11.12.2026 – Story-Kanal #5: Requisiten-Nahaufnahmen und Ladenschilder
- **Was:**
  - Den Abstand für Nahaufnahmen zuerst ausrechnen. Bei fov 42 und 9:16 ist die halbe Bildbreite ≈ 0,216 × Abstand. Für zwei Requisiten im Abstand von 0,75 m braucht man ≈ 2,8 m.
  - Emoji und Sonderzeichen wie „♪“ fehlen in der Schrift F_CAP und erscheinen als leere Kästchen. Solche Symbole mit skia zeichnen.
  - Schildtexte mit eigener Schriftgröße rendern (`TEX.label(..., "bold 104px")`), sonst wird der Text breiter als die Textur.
  - Jahres-Chips in Laden- und Fabrik-Shots tiefer setzen (y ≈ 780–1010), weil das Schild oben im Bild hängt.
- **Warum:** Im ersten Kontaktbogen von #5 waren 3 Requisiten-Shots nur weiße Flächen, das Schild „FREE SAMPLES“ war abgeschnitten, und der Chip 1980 lag auf dem Schild.
- **Messen:** Bei #6 im ersten Kontaktbogen höchstens 2 Shots, die korrigiert werden müssen.
- **Neue Sets:** `gluelab` (Teststreifen über `peel`, Papierstapel über `stack`), `church` (Pult mit Gesangbuch, Zettel über `note`/`peel`), `store` (Schild über `label`, Regal über `stock`, Probentisch über `table`). `office` hat jetzt `notes` (0..1, gelbe Zettel überall).

## 12.12.2026 – BE-Loop mit laufender Kulisse und Story-Kanal #6 (Armaturenbrett)
- **Was:**
  - Bei Folgen mit scrollender Kulisse (z. B. Gehen auf der Straße) die Kulisse periodisch bauen, also Hausformen nach `i % 4` und feste Laternen-Abstände. Die Gesamtstrecke bis T_END muss genau eine Periode sein (hier 1200), und der Gehzyklus muss volle Schritte machen (`WALKD = 1200 / (8π)`). Erst dann passt das letzte Bild zum ersten (Loop 15,8 → 11,7 ✅).
  - Zusätzlich hilft es, die Zähler-Chips in den letzten 1,0 s wieder einzublenden („DAY 15“), weil Frame 0 sie auch zeigt.
  - Im 3D-Set zuerst prüfen, ob ein Bauteil **vor** dem Zielobjekt liegt (Vorderkante z), bevor man an der Kamera dreht. Bei #6 hat der Armaturenbrett-Körper die Tankanzeige verdeckt.
- **Warum:** Part 49 fiel zuerst durch die Loop-Prüfung. Bei #6 waren die drei Armaturenbrett-Shots im ersten Kontaktbogen schwarz.
- **Messen:** Nächste BE-Folge mit Bewegung: Loop ✅ im ersten Render. Nächste Story-Folge: höchstens 2 Korrekturrunden.

## 13.12.2026 – Story-Kanal #7 (Play-Doh): Zustand aus Funktionen, Wortindizes prüfen
- **Was:**
  - Die Wortindizes für `wt(line, k)` erst nach dem Voice-Lauf setzen. Dafür die Wörter mit Index ausgeben (`out/epNN_voice.json`, Feld `words`) und jeden Pop-Text und jede SFX-Zeit dagegen abgleichen. Bei #7 lagen vorher 9 von 18 Indizes um 1–2 Wörter daneben.
  - Zeitabhängige Set-Werte (z. B. `wipe`, `cans`) als globale Funktionen `W_X = wipe_f(...)` anlegen. Diese im State **und** im 2D-Draw verwenden. Der `d`-Parameter einer Draw-Funktion ist die Shot-Dauer, nicht der State. `L(**kw)` wertet jetzt Funktionen aus.
  - Chips und Diagramme nicht auf Höhe des Gesichts legen. In Personen-Nahaufnahmen sitzt das Gesicht bei y ≈ 900–1150, also gehören Infos dort nach oben (y 330–620).
- **Warum:** Im ersten Kontaktbogen verdeckte das Umsatz-Diagramm Joes Gesicht, ein Chip lag auf Kays Mund, und Kay war in 2 Shots am Rand abgeschnitten.
- **Messen:** #8: höchstens 1 Korrekturrunde am Kontaktbogen.
- **Neues Set:** `parlor` (Tapete, Kohleofen, Ruß über `soot`, saubere Wischstreifen über `wipe` 0..3 mit Teigklumpen `blob`, Dose über `can`, Feuer über `fire`). `classroom` hat jetzt `dough` (Knetfiguren auf den Tischen), `store` hat `cans` + `color` (Dosen im Regal).

## 14.12.2026 – 3D-Hintergrund-Cache und BE-Loop per Schnitt
- **Was:**
  - Nach jeder Änderung an einer Kamera oder einem Set `out/frames_epNN` löschen, bevor der Kontaktbogen neu gerendert wird. Der Hintergrund-Cache ist nach Frame-Nummer gespeichert und merkt Kamera-Änderungen nicht. Bei #8 zeigte der zweite Kontaktbogen deshalb 4 Shots noch mit der alten Kamera.
  - Für eine Split-Screen-Folge mit Ortswechsel (er rennt ins Café) eignet sich als Loop der Schnitt auf „nächste Woche, gleiche Uhrzeit“ mit weißem Blitz, wie bei Part 47. Part 50 erreichte damit beim ersten Render Loop 5,3. Den Sprung bei LOOP0, den figure_qa meldet, ist gewollt.
  - Wortindizes nach dem Voice-Lauf gegen `out/epNN_voice.json` prüfen (Regel vom 13.12.). Bei #8 lagen 6 von 13 daneben, die Prüfung hat sie vor dem Render gefunden.
- **Warum:** Sonst sieht man im Kontaktbogen Korrekturen, die gar nicht greifen, und dreht unnötig an der Kamera.
- **Messen:** #9: Kontaktbogen nach jeder Korrektur zeigt die neue Kamera (0 veraltete Shots).
- **Neue Sets:** `coin` (große Münze mit `face` old/new, `ridges` 0..1 baut die 119 Rillen auf, `clip` 0..1 schabt den Rand flach, `shave` Späne, `pair` Dime + Penny, `spin`), `oldtown` (Fachwerkstraße 1690er, Bäckerstand über `stall`, Hängeschild über `label`).

## 15.12.2026 – Figurenproportionen und weiche Posenwechsel
- **Was:**
  - Die WTW-Figuren haben riesige Köpfe: die Arme (2 × 66 px·s) reichen nicht über den Kopf (Kopf-Oberkante 238 px·s über der Schulter). Wer sich an etwas „über dem Kopf“ festhalten soll, hält bei #9 eine 2D-Stange auf Brusthöhe. Die Stange wird zwischen den Händen aus `put()`-Joints gezogen, die Hände werden danach noch einmal darüber gemalt. Mit Armen bei 150–165° verdecken die Hände sonst das Gesicht.
  - Info-Chips nie auf Gesichts- oder Kinnhöhe. Wenn Kalender oder Untertitel die Zahl schon zeigen (1942), den Chip ganz weglassen.
  - BE Part 51: figure_qa-Sprünge an Posen-Übergängen (Atem-Pose, Rede-Pose, Hampelmann-Start) per `mix()`/Lerp über 0,3–0,5 s glätten, statt hart umzuschalten. Danach blieben nur die gewollten Sprünge am Loop-Schnitt.
  - Wortindizes gegen die Voice-Ausgabe geprüft: bei #9 lagen 5 von 16 daneben (sights, everything, jet, drop, stage), alle vor dem Render gefunden.
- **Warum:** Im ersten Kontaktbogen von #9 verdeckten beim TV-Stunt die Arme des Moderators sein Gesicht, die zwei Figuren überlappten sich, und der Hook-Text lag über dem 1942-Chip.
- **Messen:** #10: keine Hand und kein Chip über einem Gesicht im ersten Kontaktbogen.
- **Neue Set-Teile:** `gluelab` mit Refraktometer (`refr`, `prism` = Klappwinkel, 0 = zugeklebt) und `year`, `lab` mit `year`, `tvstudio` (Vorhang, ON-AIR-Schild, Spots, Studiokamera, Stange am Seil über `lift`/`drop`).

## 16.12.2026 – Fakten-Check vor dem Skript und Themen-Dubletten
- **Was:**
  - WTW #10: Vor dem Skript 3 Suchen zu den Kernzahlen. Die „68-Dollar-Patentgebühr“ und die Lagerfeuer-Geschichte sind nicht sicher belegt.
    - Die Gebühr ist rausgeflogen.
    - Das Lagerfeuer steht als „Legend says“ im Video, mit Chip „LEGEND“. Der belegte Grund (Metall sparen im Zweiten Weltkrieg) ist der Twist am Ende, das ist sogar die bessere Pointe.
  - BE Part 52: Das versprochene Thema („just check my phone“, Lernen) wäre fast eine Kopie von Part 20 (Bibliothek, PAGE 1 vs PAGE 212) geworden. Vor jeder neuen Folge `episodes.md` nach Ort und Zähler durchsuchen. Bei Ähnlichkeit gleiches Versprechen, aber anderer Ort und anderer Zähler (hier Homeoffice, TASKS 0/5 vs 5/5, freier Abend).
  - `L(**kw)`-Wrapper mit Standardwerten als `L(**dict(defaults, **kw))` schreiben. Sonst führt ein überschriebener Wert (`old=1`) zu „multiple values for keyword argument“.
- **Warum:** Zwei Folgen mit gleichem Bild ermüden Stammzuschauer. Eine falsche Zahl in einem Fakten-Kanal kostet Glaubwürdigkeit in den Kommentaren.
- **Messen:** Ab #11 steht in jedem Paket unter „Hinweise“, welche verbreitete Behauptung bewusst weggelassen wurde.
- **Neue Sets:**
  - `jeans`: Jeans an Holzwand, Kupfernieten mit `rivets` 0..1 (erscheinen nacheinander), `crotch` (Schrittniete), `rip` (eingerissene Taschenecke), `old` (dunkleres Indigo).
  - `tailor`: Schneiderwerkstatt der 1870er mit Stoffballen, Theke, Nietenkiste über `box`, Pferdedecke mit Nietenriemen über `blanket`, Schild über `label`.
  - `campfire`: Nacht, Sterne, Tannen, Zelt, flackerndes Feuer über `t`/`fire`.

## 17.12.2026 – Kamera-Abstand bei Nahaufnahmen und Makro-Sets
- **Beobachtung:** Im ersten Kontaktbogen von WTW #11 waren mehrere Bilder unbrauchbar:
  - `close(dist=3.0)` schnitt Köpfe an, und Chips lagen über dem Gesicht.
  - Die Hunde-Nahaufnahme hatte den Kopf am Bildrand.
  - Die Streifen-Kamera im `burr`-Set zeigte zu 60 % leeren Hintergrund.
- **Änderung:**
  - Für Figuren-Nahaufnahmen `dist` ≥ 4.0 nehmen (bei 1080×1920 ist das Brust aufwärts mit Platz für Chips). Chips oben auf y≈330 setzen, sobald der Hook-Text weg ist (ab 5,6 s).
  - Makro-Objekte mit Augenhöhe knapp über dem Objekt filmen. Für die Streifen hat Auge y 0.85, Ziel y 0.5, Abstand ≈ 1.7 funktioniert.
  - Das Fabrikschild (`factory.label`) fasst höchstens ~14 Zeichen, sonst wird es abgeschnitten.
- **BE:** Vor jedem neuen Thema in episodes.md nach ähnlichen älteren Parts suchen. Part 53 „Save next month“ wäre fast ein Klon von Part 23 (Glas/1 $) geworden und spielt deshalb jetzt in einer Garage mit Notgroschen und Autoreparatur.
- **Neue Sets:**
  - `alps`: Schweizer Bergwiese mit Tannen, Weg und Klettenbüschen; `burrs` 0..1.
  - `burr`: Mikroskop-Optik, Riesenklette mit Hakenstacheln über Stoffschlaufen; `press` 0..1, `strip` für zwei flache Streifen (Haken/Schlaufen).
  - `parlor.scope`: Mikroskop auf dem Beistelltisch.
  - `globe.boxes`: Pakete ausblendbar.
- **Neue 2D-Helfer in `ep11_velcro.py`:** `dog()` (Fell, Lauf-Beine, wedelnder Schwanz, Kletten nach `burrs`), `helmet()` für Astronauten, `floaty()` für schwebende Gegenstände, `word_card()` für Wortzusammensetzungen.

## 18.12.2026 – Lesbare Requisiten, Themen-Dubletten, Label-Kamera
- **BE: Wand-Requisiten nicht in die Chip-Zeilen legen.** Bei Part 54 (`ep57_v2.py`) lagen die Wandkalender erst genau unter den Chips bei y 545/640 und waren verdeckt. Lösung: Kalender auf G−382 (über den Köpfen), Tages-Chip auf y 1190, Namens-Chips auf y 1290. Faustregel: Requisiten, die man **lesen** muss (Kalender, Uhr, Konto-Chip), nie in die Bänder y 500–700 legen.
- **BE-Themenprüfung per grep:** vor jeder neuen Folge `grep -niE "<stichworte>" beyondexcuses/episodes.md`. Heute gefunden: „Fix it later“ (Part 55) überschneidet sich mit Part 8 (Dach-Leck) → Part 55 bekommt bewusst ein anderes Motiv (Reifen/Regal).
- **WTW: Nummer ≠ KANAL-Zeile.** BLT-Nummern laufen fortlaufend, KANAL.md-Zeilen nicht (#4 übersprungen u. a.). BLT12 = KANAL-Zeile 14. Beim Abhaken in KANAL.md immer „(BLTNN)“ dazuschreiben.
- **WTW-Kamera für Beschriftungen an großen Objekten:** Bei Nahaufnahme (Ampel füllt das Bild) laufen `arrow_lbl`-Pfeile aus dem Bild. Für Shots mit Labels eine zweite Kamera nehmen, die das Objekt ~0,3 m seitlich versetzt und ~3,3 m entfernt zeigt (`LIGHTL` in `ep12_trafficlight.py`); die enge Kamera nur für Hook/Ende ohne Labels. Bei 9:16 und fov 40 (vertikal) ist die halbe Bildbreite bei 2,5 m Abstand nur ~0,5 m.
- **Neues Set `signal`** (`sets/scenes.js`): Straßenecke mit Ziegelhäusern und Hauptampel bei x 1,1/z 0,35. State: `lit` r/y/g, `flip` 0..1 (dreht das Gehäuse, Grün oben), `cb` 0..1 (Farbenblind-Ansicht: Rot/Grün → oliv), `smash` (rote Linse gesprungen), `many` (weitere Ampeln im Hintergrund), `irish` (irische Fahnen + Wimpel).

## 19.12.2026 – Regale über Kopfhöhe, weiche IK-Übergänge, Standbild-Lücken füllen
- **BE: Wand-Requisiten über die Köpfe UND weg von den Chips.** In Part 55 (`ep58_v2.py`) hing das Regal zuerst auf Kopfhöhe (G−300) und verdeckte die Köpfe. Mit G−360 überlappte es dann die Chip-Zeile y 545. Lösung: Regal auf G−360, Figuren **neben** das Regal stellen (nicht darunter), Vergleichs-Chips auf **y 430**. Faustregel: Requisit-Oberkante im Bild ≈ 1440 + (y − G)·2,2 ausrechnen und Abstand zu allen Chip-Zeilen prüfen.
- **IK-Griff ohne Teleport:** Wenn `reach=` abrupt endet, springt die Hand (figure_qa: „hand_f teleports 205 px“). Lösung: Handposition der Zielpose einmal vorab messen (`_hand(pose)` zeichnet die Figur auf einer 8×8-Fläche und leert danach `lib.FIG_LOG`) und das `reach`-Ziel über 0,25–0,3 s dorthin überblenden, erst dann auf die normale Pose umschalten. Ebenso beim Hingehen: erst laufen, dann greifen (Ziel von der Schock-Hand zum Regal überblenden).
- **retention_qa „static span“ nach der Auflösung:** In den 2 s zwischen Ende der Wendung und Loop passiert oft nichts. Gute Lösung mit Bedeutung statt Wackeln: eine kleine Aufräum-Handlung (Bücher fliegen einzeln zurück aufs Regal, je 0,45 s versetzt, mit leisem Pop).
- **WTW: 2D-Overlays an 3D-Objekten** (Oszilloskop-Kurve, Ringe, Herz-Icons auf Brust) über `cam.project()` platzieren und mit `clipPath` auf den Bildschirm beschneiden, statt Canvas-Texturen pro Bild neu zu erzeugen (schnell, scharf, beliebig animierbar).
- **Neues Set `pacer`** (`sets/scenes.js`): 1950er-Elektronik-Werkbank, Werktisch-Oberfläche y 1,0. State: `year` (Wandkalender), `barn` (rote Bretterwand + Heu), `rp` 0..1 (Widerstand fliegt aus der Teilekiste in die Fassung), `bands` "10k"/"1M" (Farbringe), `on` (Oszilloskop + Kontrolllampe), `dev` 0..1 (Epoxid-Schrittmacher 1960), `modern` (Titan-Schrittmacher auf Ständer), `glow` (grüner Puls). Bildschirmmitte des Oszilloskops (0,62 | 1,27 | −0,518), r 0,13.

## 20.12.2026 – Chip-Zonen gegen Hook/CTA, Speicherplatz vor dem Rendern, rechte Buttonspalte
- **BE: Chips auf y 430 kollidieren mit Hook und CTA.** Hook-Zeile 2 sitzt bei y 480 (bis `HOOK_OUT` 2,6 s), der CTA-Chip bei y 420 (letzte 1,2 s). Part 55 hatte Vergleichs-Chips auf y 430 und überlappte beides. Fix: Chip-Alpha `ca = seg(t, HOOK_OUT−0,4, HOOK_OUT)·(1 − seg(t, T_END−1,3, T_END−1,1))`. Neue Folgen legen Chips auf **y 545** (Part 56) und hängen Wand-Requisiten so hoch, dass sie darüber frei bleiben.
- **BE: rechte TikTok-Buttonspalte (Bild-x ≥ 990, y ≈ 760–1660) ist tabu für lesbaren Text.** In Part 56 standen Kalender und „DENTIST: DONE“ zuerst am rechten Rand (Audit: 100 % der Frames unter den Buttons, Label sogar abgeschnitten). Kalender nach innen gerückt (x 352 → 300, Bild-x = 390 + (x − 96)·2,2) und Label zweizeilig, jetzt 6 %. Das Audit-UI-Bild (`audit/*_ui.jpg`) bei jeder Folge kurz ansehen.
- **Fonts:** Emoji (🦷) und „✓“ gibt es in `F_CAP` nicht (Kästchen). Im Chip-Font (`chip()`) geht „✓“, in `text(..., F_CAP)` nicht.
- **Speicherplatz (ENOSPC hat zwei Renders abgebrochen):** vor jedem Render `df -h .` prüfen. Nach dem Upload `builtlikethat/out/frames_epNN` löschen (je ~1–2 GB). Ungenutzte HF-Modelle (XTTS, chatterbox) sind weg; damit gibt es wieder ~9 GB Puffer.
- **WTW: Sitzreihe neben dem Fenster versetzen.** Im Set `cabin` verdeckten Sitz und Passagier zuerst das Heldenfenster. Sitze um +0,35…0,72 m in x versetzen und den Passagier bei x 0,8 setzen, dann bleibt das Fenster in `CABM`/`CABW` frei.
- **Neue Sets `cabin` + `sky`** (`sets/scenes.js`): Kabinenwand bei z −1,0 mit Alpha-Oval-Löchern, Fenster bei x −1,3/0/1,3 (y 1,3). Innen-, Mittel- (Loch bei (x, 1,13, −1,068)) und Außenscheibe. Wolken-Instanzen weit unten, Flügel. State `t` (Wolken-Scroll), `fog`, `shade`. `sky`: Jet über Wolkenmeer.

## 21.12.2026 – Frischer Container, Bild-Cache, InstancedMesh-Culling
- **Frischer Container:** Die Einrichtung für WTW (npm, faster-whisper, Kokoro-venv) steht jetzt in SKILL.md Abschnitt 2. Zwei Fallen: Torch von pytorch.org ist gesperrt (PyPI nehmen), und nur `torch==2.8.0` läuft mit Kokoro (bei 2.16 fehlt `torch.jit.script`). Das Hilfsskript `$S/epNN_voice.py` liegt nur im Scratchpad und ist nach einem Containerwechsel weg: Es lädt `epNN_lines`, ruft `narrate()` auf und druckt `DUR` und die Wort-Indizes pro Zeile (`k:wort@t0`). Neu schreiben dauert 2 Minuten.
- **WTW: 3D-Bild-Cache löschen, wenn sich `sets/scenes.js` oder eine Kamera ändert.** `render_backgrounds` nimmt bereits gerenderte Hintergründe aus `out/frames_epNN` wieder. Der zweite Kontaktbogen sah deshalb unverändert aus, obwohl Kameras und Texturen geändert waren (nur die 2D-Figur war verschoben). Nach jeder 3D-Änderung `rm -rf out/frames_epNN` und dann `still` laufen lassen.
- **three.js InstancedMesh: `frustumCulled = false` setzen,** wenn die Instanzen weit von der Ursprungs-Geometrie wegfliegen (Scherben, Funken). Sonst wird das ganze Mesh weggeschnitten und man sieht nichts.
- **`still` mit eigenen Zeiten:** `python3 epNN.py still 31.0 44.0` rendert nur diese Zeitpunkte (ab ep15 eingebaut). So prüft man schnelle Aktionen (Zerspringen, Fallen) gezielt.
- **BE Part 57: Requisiten müssen im Bild gut lesbar sein.** Laptop und Tasse waren zuerst 34 Welt-px breit (~75 px im Bild), und der Kaffee-Unfall war nicht zu erkennen. Mit ~50 Welt-px Laptop, 1,8× Tasse, Pfütze und Tropfen über die Tischkante ist er lesbar. Kleine Requisiten, auf die die Wendung baut, mindestens ~110 px breit im Bild.

## 22.12.2026 – Reichweite der Figuren, Audit-Buttonspalte schon ab Bild-x ≈ 900, 2D-Fixes ohne 3D-Neurender
- **BE: Wandkalender, die die Figur mit der Hand erreichen soll, höchstens auf Schulterhöhe hängen** (Top ≈ G − 330 bei S = 1,5). In Part 58 hing der Kalender bei G − 380, und `figure_qa` meldete bis zu 50 px „out of reach“ beim Einkreisen. Kalender auf G − 330 gesenkt, Kreis-Radius 18×14, jetzt `[]`. Beschriftung, die der Arm verdecken würde („RENEW!“), über den Kalender setzen statt darunter.
- **BE: Das Audit zählt die rechte Buttonspalte schon ab Bild-x ≈ 900** (nicht erst ab 990). Rechter Kalender bei Welt-x 300 (Bild 778–919) und eine 300 px breite Einblendung bei Bild-x 790 ergaben 100 % bzw. 24 %. Mit Kalender-x 262 und Einblendung bei 735 sind es 0 %. Faustregel: Rechte Kante von allem Lesbaren ≤ Bild-x 900.
- **BE: Ein „bewegungsarmes“ Audit-Fenster nach der Wendung** (Stempel-Einblendungen halten still) behebt man mit kleiner Dauerbewegung der Figur (Kopfschütteln `head += 9·sin(14t)`, Arm-Wackeln). Kein Extra-Schnitt nötig.
- **WTW: Korrekturen nur am 2D-Overlay brauchen keinen 3D-Neurender.** Solange `out/frames_epNN` noch da ist, dauert `render` nur ~3 Minuten statt ~15. Darum den Bild-Ordner erst nach der Endabnahme löschen.
- **WTW: Auch in `pop_text` (F_CAP) fehlt „✓“** (Kästchen bei „FITS ✓“). Text statt Häkchen nehmen („IT FITS!“).
- **WTW: Neues Set `manhole`** (`sets/scenes.js`): Straße mit Alpha-Loch (rund r 0,33 oder eckig 0,62 je nach `state.shape`), 3 m Schacht mit Leiter und Licht. Deckel-Gruppe `state.lid = [x, y, z, rx, ry, rz, spin]` (Reihenfolge YXZ, `spin` = um die eigene Achse, zum Rollen), Pylonen über `cones`.

## 23.12.2026 – Hochformat-Bildbreite, Slinky-Helfer, 2D-Figuren nahe der Kamera
- **WTW: Das Hochformat ist schmal.** Bei vertikalem FOV 50° sind es horizontal nur ~30°: Auf 2,5 m Abstand passen ~1,3 m Breite ins Bild. Requisiten, die zusammen ins Bild sollen (Vorführ-Treppchen + Kartonstapel), höchstens ~1 m auseinander stellen. Erst rechnen, dann Kamera setzen.
- **WTW: 2D-Figuren (`Guy`) in 3D-Szenen werden nahe der Kamera riesig.** Menge/Zuschauer mindestens ~2,5 m vor die Kamera und an den Bildrand (x ±0,9) setzen, sonst verdecken sie die Handlung. Wenn nur das 2D-Overlay geändert wird, `out/frames_epNN` behalten: neuer Render in ~3 Minuten.
- **WTW: Neuer Helfer `slinkyMesh(scene, color)`** (`sets/scenes.js`): InstancedMesh aus Ringen entlang einer kubischen Bezierkurve `[a, c1, c2, b]`. In Python baut `step(p, q, e)` den Bogen von Ruhe auf p zu Ruhe auf q, `walk(steps, t, t0, per)` läuft eine Stufenliste ab. Neue Sets `springlab` (Werkstatt 1943, Regal, Bücherstufen, Messgerät auf Federn), `stairs` (Haustreppe 8 Stufen), `toystore` (Spielzeugtheke 1945, Treppchen, Kartonstapel mit `stock`).
- **BE: Beim Audit „right buttons“ zählen auch angedeutete Textzeilen auf Bildschirmen** (Laptop rechts, Bild-x ~770–880). Das ist kein lesbarer Text; ~20 % wie bei Part 59 sind in Ordnung. Echte Chips müssen trotzdem links von Bild-x ~900 enden (Chip-Mitte 735 statt 760 bei langen Texten).

## 24.12.2026 – Verformbare 3D-Fläche, Dampf-Partikel, Fehlalarme im BE-Audit
- **WTW: Neues Set `bakery`** (`sets/scenes.js`): langer Tresen mit drei Stationen – Teller + Schale (x −2,6/−1,95), offener Ofen (x 0) mit verformbarem Cracker und Dampf, Förderband mit Docker-Walze (x 3,2). `state`: `puff` (Blasen 0..1), `holes`, `vent` (Dampf), `heat` (Glühen), `burn`, `roll` (Band-Versatz).
- **WTW: Aufblähen = PlaneGeometry (60×60) mit Gauß-Beulen**, Rand per `1 − edge⁶` festgehalten, nur bei geänderten Werten neu rechnen (`computeVertexNormals`). Erster Versuch (7 Beulen, Höhe bis 0,11 m) sah aus wie ein Berg: Viele kleine Beulen (10 × 2,5–6 cm) lesen sich als „Blasen“.
- **WTW: Dampf als InstancedMesh-Kugeln** über den Löchern, Phase je Kugel `(t·0,7 + i·0,618) % 1`. Radius 6 mm statt 12 mm, sonst wirken sie wie Wattebäusche. Punktlicht im Ofen schwach halten (≤ 1), sonst brennt die Nahaufnahme aus.
- **BE: Audit-Warnungen „top tabs“/„bottom caption“ können Fehlalarme sein**, wenn Sonnenstrahlen oben oder gestreifte Handtücher unten im Bild liegen. Vor dem Umbauen das `_ui.jpg` ansehen: Ist dort kein Text, ist die Warnung harmlos (Part 60).
- **BE: Schilder neben der Figur über Kopfhöhe hängen** (Top ≈ G − 395), sonst verdeckt der Kopf die Zahl.

## 25.12.2026 – Tag/Nacht-Set, Hilfsfiguren in figure_qa, ruhige Sekunde vor der Wendung
- **BE: Die ruhige Sekunde direkt vor der Wendung (5,2–6,4 s) mit einer Vorahnung füllen** statt mit Wackeln allein: In Part 61 steigen dort schon erste Rauchfäden auf. Das baut Spannung auf und die Audit-Warnung „bewegungsarm“ ist weg.
- **BE: Unsichtbare Hilfsfiguren** (nur zum Berechnen einer Handposition) erzeugen in `figure_qa` falsche „body jumps“. Vorher `lib.FIG_LOG` auf `None` setzen und danach zurück (siehe `grab()` in `ep64_v2.py`).
- **BE: Neuer Baustein `grab(x, pose, k)`** (`ep64_v2.py`): Hand fährt weich von der Ruhelage zu einem Ziel an der Wand (0..1). Ziel bei Figur-x + 78, G − 322 ist gut erreichbar.
- **WTW: Neues Set `porch`** (`sets/scenes.js`): Veranda mit Kistentisch und Becher; `night` blendet Himmel, Licht, Mond und Sterne stufenlos um, `frost`, `frozen`, `pull` (Eis herausziehen), `empty`. Neues Set `popstand`: Strandpromenade mit gestreiftem Stand.
- **WTW: Kinder = `Guy` mit h 1,2–1,35.** Für Erwachsenen + 2 Kinder nebeneinander Kamera auf ~4 m Abstand (FOV 46), sonst fällt jemand aus dem Bild.
- **WTW: `pop_text` bei Großaufnahmen nach oben (y ≈ 400)**, sonst verdeckt es den Mund. Mehrere Chips vor einem Schild nacheinander statt gestapelt zeigen.
- **Auf einen Render warten:** `kill -0 <PID>` in der Schleife, nicht `pgrep -f "<Befehl>"`. Das findet die eigene Warteschleife und endet nie.

## 26.12.2026 – Physik zeigen statt sagen, Domino-Effekt als Wendung
- **WTW: Physik als Zeichnung über dem 3D-Objekt** (`flow()` in `ep20_golfball.py`): gestrichelte Luftlinien laufen um den Ball, `xs` bestimmt, wo sie sich lösen, dahinter Wirbel-Spiralen. Lässt sich für Autos, Flugzeuge oder Helme wiederverwenden.
- **WTW: Neue Sets `golfball`** (Großaufnahme, Modi `tee` / `lab` / `bench`; Bälle glatt, zerkratzt, gehämmert, gedellt; Dellen erscheinen Schlag für Schlag über `hm`) **und `links`** (Golfplatz mit zwei Zielfahnen für „halb so weit“).
- **WTW: Entfernungen vergleichen:** zwei Fahnen seitlich versetzt (x −1,5 / +1,75), sonst liegen Flugbahnen und Schilder übereinander.
- **WTW: Wird eine Figur gezeigt, Schlagwörter in den Himmel (y ≈ 400)**, nicht auf Kopfhöhe.
- **BE: Domino-Effekt als Wendung** (Part 62): Der Schaden springt im Takt von 0,13 s von Feld zu Feld, der Zähler läuft mit („1 OF 6“ → „6 OF 6 HACKED“). Das ist stärker als ein einzelnes Umschalten und braucht keine Einblendung.
- **BE: Hand auf einer Wandtafel** immer unten links auf das Feld zeigen lassen (`touch()` in `ep65_v2.py`). So bleiben Name und Symbol sichtbar, und die rechte Spalte ist noch erreichbar.

## 27.12.2026 – Augenbrauen-Fehler behoben, Live-Karte, Fakten bei gesperrten Seiten
- **WTW: Augenbrauen waren vertauscht** (`blt.py`): „angry“ sah traurig aus, „worried“ wütend. Seit BLT21 richtig. Bei jedem Kontaktbogen kurz prüfen, ob das Gesicht zum Satz passt.
- **WTW: Erst das Ergebnis, dann die Geschichte:** Hook = Kündigung (0 s) + 47 Mio. $ (3 s), danach erst „the fifties“. Zwei Widersprüche in den ersten 5 s.
- **WTW: Fehler im Bild lesbar machen:** Das Schild „BAMK“ → „BANK“ und der Brief „acount“ → „account“ zeigen die Idee ohne Erklärung. Die Zuschauer entdecken den Fehler selbst.
- **WTW: Neue Sets:** `typedesk` (Büro der 50er, Schreibmaschine, Brief in 3 Zuständen, Fläschchen mit Pinsel), `bankwindow` (Schild in 3 Zuständen), `bottleline` (Fließband). `kitchen` hat jetzt `blend` (Mixer statt Mikrowelle), `garage` hat `bottles`.
- **BE: Kleine Live-Karte über dem Kopf** (`trailmap()` in `ep66_v2.py`): Die Spur wächst mit, man sieht den Kreis kommen, bevor er es merkt. Gut für alles mit Fortschritt oder Weg.
- **BE: Mitlaufende Landschaft** (`trail()`, `dist()`): Die Figur läuft auf der Stelle, Boden, Bäume und Berge ziehen verschieden schnell vorbei. Schrittlänge = 155 Einheiten pro Zyklus.
- **Fakten:** Viele Quellseiten sind im Container gesperrt. Dann gezielt per Suche nachfragen und nur verwenden, was mindestens eine benannte Quelle stützt. Unbestätigte Anekdoten weglassen und im Paket vermerken.
- **WTW: Beschriftung auf runden Flächen** immer in der echten Kameraposition prüfen. Bei BLT21 las man zuerst „ISTAKE OUT“. Nach Änderungen an Sets die betroffenen Bilder in `out/frames_epNN` löschen, sonst zeigt auch der Kontaktbogen den alten Stand.
- **BE: Coverliste:** Die Zahl vor der Schriftgröße in `EPS_V2` ist die **Part-Nummer** (Folge − 3). Das Titelbild nach dem Bauen ansehen.

## 28.12.2026 – Den Beweis zeigen statt erklären
- **WTW: Vorher/Nachher im selben Bild:** Bei BLT22 liest man „SCHOOL BUS“ auf dem dunklen Bus kaum, auf dem gelben sofort. Der Zuschauer prüft die Behauptung mit den eigenen Augen. Bei jedem 🛠-Thema zuerst fragen: Kann man den Grund in 3 Sekunden sehen?
- **WTW: Zweite Wendung im letzten Drittel** („No federal law says …“): hält die Spannung nach der eigentlichen Erklärung.
- **WTW: Neue Sets:** `busstop` (Schulbus mit `col`, `txt`, `dark` 0..1, `lamp`, `flash`, `stop`, dazu `wagon` = Pferdewagen und `row` = 6 Busse) und `colorwall` (Konferenzraum mit 50 Farbstreifen, `n`, `sel`).
- **WTW: Kinder als Figuren:** Größe 1,0–1,05 und z ≈ 1,7 lassen das Hauptmotiv dahinter frei.
- **BE: Hinweis vor der Wendung:** Die 4 übrigen Schrauben liegen ab 3,5 s am Boden, bevor das Regal bei 6,4 s fällt. Wer sie sieht, wartet auf den Knall.
- **BE: Teile-Animation** (`PARTS`, `CROOK`, `FALL` in `ep67_v2.py`): Jedes Teil hat vier Zustände (Stapel, schief, gefallen, gerade). Wiederverwendbar für alles, was gebaut wird oder zerbricht.
- **Fakten:** Eine Zahl, die viele Seiten wiederholen („1,24-mal schneller“), ist ohne auffindbare Studie kein Beleg. Weglassen und im Paket vermerken.

## 29.12.2026 – Thema zum Datum
- **WTW: Feiertage nutzen:** Das passende „Why“ 1–2 Tage **vor** dem Anlass posten, solange danach gesucht wird. Das Tagespaket nennt dann ausdrücklich das späteste Datum. Kandidaten: Valentinstag (Mitte Februar), 1. April, Ostern, Halloween, Weihnachten.
- **WTW: Neue Sets:** `timessq` (Nachtstraße, `b` = Ballhöhe 0..1, `lit`, `nb` = Zahl der Glühbirnen, `dim` = Verdunkelung, `ads`, `yr`) und `harbor` (Hafen, `b`, `deck`, `ship`, `sx`, `storm`, `tower`).
- **WTW: Menge vor einem hohen Motiv:** 5 Figuren unten (Größe 1,2–1,75) lassen das Hauptmotiv in der Bildmitte frei. Arme zum Jubeln mit kleinem Ellbogenwinkel (15) heben, bei 165 liegen sie vor dem Gesicht.
- **WTW: Fehler in `blt.py` behoben:** Bei offenem Mund (`open_wide`, `shock`) wurden erhobene Arme als dicker schwarzer Balken gezeichnet, weil zwei Stellen denselben Variablennamen `ow` benutzten.
- **BE: Waagerechter Split** (`ep68_v2.py`): passt für alles, was fährt oder rollt. Oben Fahrbahn y 910, unten y 1400, Trennung y 950, Autos ×1,27. Für die Schlusszeile fährt das untere Auto aus dem Bild.
- **BE: Größe zuerst prüfen:** Im ersten Entwurf war das untere Drittel leere Straße. Beim Kontaktbogen zuerst fragen, ob das Wichtige mindestens zwei Drittel der Breite füllt.

## 30.12.2026 – Ein Riesenobjekt als Hauptfigur
- **WTW: Gegenstand haushoch zeigen:** Bei BLT24 steht die Flasche als 5 m hohes Objekt zwischen den Figuren. So füllt der Gegenstand das Bild, und Details (Draht, Platte, Korken) sind auch in der Nahaufnahme erklärbar. Gut für alle kleinen 🛠-Themen (Reißverschluss, Schraube, Dosenring).
- **WTW: Fehlversuche in einer Reihe:** Schnur → Ratten, Draht → schneidet ein, Platte → hält. Drei Versuche im selben Bildausschnitt sind sofort vergleichbar.
- **WTW: Zuschauer einbeziehen:** Der Korken fliegt auf die Kamera zu und das Bild bekommt Risse (`crack()` in `ep24_champagne.py`).
- **WTW: Nützlicher Schluss:** Ein Sicherheitstipp für heute Abend ist ein guter Grund zum Teilen.
- **WTW: Neues Set:** `champ` (Partyraum oder Gewölbekeller mit `cell`; `cage`, `plate`, `str`, `cut`, `fly`, `tw`, `lift`, `pl`, `shk`, `bot`).
- **BE: Figuren mit S = 1,17** statt 1,5, wenn große Tafeln über den Köpfen und ein Requisit davor stehen (`ep69_v2.py`). Kopf bleibt frei, Sprechblasen bei y 842.
- **BE: Dinge-Bibliothek:** `item(c, name, x, y, s)` in `ep69_v2.py` zeichnet 12 Alltagsdinge (Milch, Eier, Brot, Käse, Apfel, Banane, Chips, Ente, Kaktus, Donut, Limo, Klopapier).
- **BE: Running Gag vorbereiten:** Das „Something... white?“ vor der Wendung macht das Klopapier auf dem Frühstückstisch zur Pointe.

## 31.12.2026 – Zwei Bilder, die sich reimen
- **WTW: Bild-Parallele als Hook:** BLT25 zeigt drei Läufer im Studio und schneidet auf drei Häftlinge in derselben Aufstellung. Die Pointe ist ohne Ton verständlich. Später dieselbe Parallele noch einmal („we pay“ gegen „forced“). Gut für alle Themen „früher X, heute Y“.
- **WTW: Datum in der letzten Zeile:** „Don't you quit on January second“ macht das Video aktuell, begrenzt es aber auf 1–2 Tage. Im Tagespaket immer dazuschreiben, bis wann es passt. Messen: Shares und Kommentare von BLT23–25 (Silvester/Neujahr) gegen zeitlose Folgen. Ergebnis: _offen_
- **WTW: Figur von hinten:** `climber()` in `ep25_treadmill.py` (Kopf mit Haarkreis überdeckt, Nacken, Fäuste vor dem Kopf). `torso_stripes()` legt ein Muster auf jeden Rumpf.
- **WTW: Neue Sets:** `gym` (Studio bei Nacht oder 60er-Wohnzimmer mit `room`; Bandlauf `v`) und `treadwheel` (Winkel `a`, `part` Trennwände, `wheel: False` + `bench` = Zellenflur).
- **WTW: Große Maschinen einmal von der Seite zeigen:** Frontal sah das Rad wie eine Treppe aus. Erst die Seitenansicht mit Felge und Speichen macht es als Rad erkennbar.
- **BE: Sprechblase in die Hälfte der sprechenden Figur:** Lag sie über der anderen, war unklar, wer spricht. Rechte Hälfte: Mitte bei x 655.
- **BE: Warmes Ende:** In Part 67 teilt sie den Schirm mit ihm, die Trennlinie verschwindet. Messen: Shares Part 67 gegen Part 64–66 (Schadenfreude-Ende). Ergebnis: _offen_

## 01.01.2027 – Ein Versteck im Hintergrund
- **BE: Zweites Ansehen belohnen:** In Part 68 läuft die gesuchte Pizzeria im Zeitraffer zweimal gut sichtbar hinter ihm vorbei. Der Pin-Kommentar fragt „How many times did he walk past it?“. Messen: Ø-Wiedergabe und Kommentare von Part 68 gegen Part 65–67. Ergebnis: _offen_
- **BE: Straße als Schleife:** `strip(c, t, off)` in `ep71_v2.py` zeichnet einen 560 Einheiten langen Block (Häuser, Brunnen, Hund, Pizzeria) beliebig oft. Beide Hälften nutzen dieselbe Straße mit eigenem Versatz. Am Ende haben beide denselben Versatz, so wird aus zwei Bildern nahtlos eins. Nichts im Hintergrund darf vom Versatz allein abhängen, sonst springt es dort (die Wolken taten das).
- **BE: Routenkarte:** `card()` + `along()` zeichnen einen Weg, der mit der Zeit wächst.
- **WTW: Nahaufnahme als Hook:** BLT26 beginnt mit Schuh und Bürste in Großaufnahme, also einer Bewegung, die jeder kennt. Messen: Zuschauer nach 2 s gegen Folgen mit Figuren-Hook. Ergebnis: _offen_
- **WTW: Neue Sets:** `escal` (Rolltreppe von vorn, `era` mall/old, `v` = Stufenlauf; Figuren mit `rider()` auf die Stufe stellen) und `escgap` (Stufe, Spalt, Wand in Großaufnahme; `br` Bürste, `bend` Borsten, `cl` Spalt schließen). `shoe()` zeichnet große Schuhe von vorn.
- **WTW: „Weil“ nur mit Beleg:** Aus „It works so well that Europe makes it a rule“ wurde „Since 2005, every new escalator in Europe must have something like it“. Zwei belegte Fakten ergeben noch keinen belegten Zusammenhang.
