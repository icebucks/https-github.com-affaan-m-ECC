# Phase 3: Ergebnis – NICHT BESTANDEN (24.12.2026)

Trendfolge mit Durchschnitt gegen Buy and Hold, BTC/EUR, Testzeitraum 26.04.2017 – 16.04.2024, Start mit 1.000 €, nach Kosten.

| | Bot | Buy and Hold |
|---|---|---|
| Endstand | 2.188 € | 50.638 € |
| Rendite | +118,8 % | +4.963,8 % |
| Größter Verlust vom Höchststand | 14,4 % | 83,1 % |
| Trades | 71 (20 mit Gewinn) | 1 |
| Im Schnitt investiert | 8,7 % | 100 % |

## Kriterien (vor dem Test festgelegt)
| | Kriterium | Ergebnis |
|---|---|---|
| K1 | Rendite größer als Buy and Hold | **nicht erfüllt** |
| K2 | Größter Verlust kleiner | erfüllt |
| K3 | K1 ohne die 2 besten Trades (Bot dann +31,3 %) | **nicht erfüllt** |
| K4 | K1 und K2 bei doppelten Kosten | **nicht erfüllt** |
| K5 | K1 und K2 bei Parametern ±20 % | **nicht erfüllt** |
| K6 | Mindestens 30 Trades | erfüllt |
| K7 | Gesperrte Daten | nicht geprüft (K1–K6 nicht alle erfüllt), Daten bleiben gesperrt |

## Alle Testabschnitte (Coinbase)
| Von | Bis | Durchschnitt | Stop | Trades | Bot | max. Verlust | Buy and Hold | max. Verlust |
|---|---|---|---|---|---|---|---|---|
| 2017-04-26 | 2017-10-24 | 50 Tage | 2× | 7 | +15,2 % | 7,0 % | +304,1 % | 37,9 % |
| 2017-10-25 | 2018-04-24 | 200 Tage | 3× | 4 | +1,8 % | 11,0 % | +66,2 % | 67,7 % |
| 2018-04-25 | 2018-10-23 | 50 Tage | 2× | 7 | −3,8 % | 4,2 % | −29,5 % | 38,3 % |
| 2018-10-24 | 2019-04-23 | 200 Tage | 2× | 1 | +1,9 % | 1,0 % | −11,6 % | 50,3 % |
| 2019-04-24 | 2019-10-22 | 200 Tage | 3× | 4 | +3,4 % | 6,7 % | +46,1 % | 37,2 % |
| 2019-10-23 | 2020-04-21 | 50 Tage | 2× | 4 | +0,4 % | 2,9 % | −12,4 % | 53,8 % |
| 2020-04-22 | 2020-10-20 | 50 Tage | 2× | 7 | +2,9 % | 4,1 % | +59,3 % | 16,9 % |
| 2020-10-21 | 2021-04-20 | 50 Tage | 2× | 1 | +60,5 % | 10,3 % | +366,0 % | 24,2 % |
| 2021-04-21 | 2021-10-19 | 50 Tage | 2× | 7 | +3,5 % | 3,2 % | +17,6 % | 47,8 % |
| 2021-10-20 | 2022-04-19 | 50 Tage | 2× | 7 | −3,2 % | 3,5 % | −30,4 % | 46,9 % |
| 2022-04-20 | 2022-10-18 | 50 Tage | 2× | 4 | −2,8 % | 2,8 % | −49,0 % | 53,1 % |
| 2022-10-19 | 2023-04-18 | 50 Tage | 2× | 4 | +8,1 % | 3,1 % | +41,3 % | 28,0 % |
| 2023-04-19 | 2023-10-17 | 50 Tage | 2× | 10 | −2,4 % | 3,3 % | −3,0 % | 17,9 % |
| 2023-10-18 | 2024-04-16 | 50 Tage | 3× | 4 | +8,1 % | 2,2 % | +122,6 % | 15,3 % |

Der Bot war in 6 von 14 Abschnitten besser, vor allem wenn Bitcoin fiel.

## Wiederholungen
| Lauf | Bot Coinbase | max. Verlust | Bot Bitstamp | max. Verlust | Notaus (C/B) |
|---|---|---|---|---|---|
| basis | +118,8 % | 14,4 % | +93,5 % | 15,9 % | 0/1 |
| kosten_doppelt | +66,4 % | 15,1 % | +59,5 % | 16,6 % | 1/1 |
| tage-20% | +97,0 % | 13,3 % | +69,1 % | 12,2 % | 0/0 |
| tage+20% | +110,6 % | 14,5 % | +88,2 % | 15,8 % | 0/1 |
| stop-20% | +139,3 % | 15,5 % | +118,9 % | 17,1 % | 1/1 |
| stop+20% | +99,6 % | 12,6 % | +80,0 % | 13,5 % | 0/0 |

Buy and Hold lag in jedem Lauf bei rund +4.900 bis +5.000 %. Mit Bitstamp-Kursen ist das Urteil dasselbe.
Nach einem Notaus wurde angenommen, dass der Nutzer den Bot zum nächsten Abschnitt neu startet. Bliebe er für immer aus, wären es laut Prüfer in den betroffenen Läufen nur etwa +7 bis +18 %.

## Nur zur Information
- **Gleicher Einsatz:** Wer dauerhaft 8,7 % Bitcoin gehalten hätte, käme (ohne Kosten) auf +63,2 % bei 11,8 % größtem Verlust. Der Bot war mit +118,8 % besser, bei etwas größerem Verlust. Ohne seine zwei besten Trades wäre er schlechter. Das ist ein Hinweis, kein Beweis.
- **Ein Glückstreffer:** Ein einziger Trade (21.10.2020 – 19.04.2021) brachte 744 € von 1188 € Gewinn.
- **Steuer (grobe Schätzung, keine Beratung):** Bot rund 275 €, weil der Gewinn 2021 über der damaligen Freigrenze von 600 € lag (Annahme 35 % Steuersatz). Buy and Hold 0 €, weil länger als ein Jahr gehalten. Eine Abschaffung der Haltefrist wird diskutiert.
- **Echte Gebühren:** Angenommen waren 0,40 %. Kraken Pro nennt seit Juli 2026 0,80 % für sofort ausgeführte Orders in der untersten Stufe. Der Lauf mit doppelten Kosten ist also der realistischere.

## Prüfung
- 16 automatische Tests bestanden. Ein unabhängiger Nachbau kam auf dieselben Zahlen.
- Dabei gefundener Fehler: Der Notaus vergaß am Beginn jedes Abschnitts den alten Höchststand. Behoben; der Hauptlauf blieb gleich, 5 Nebenläufe änderten sich leicht. Das Protokoll davor liegt in `varianten_lauf1_vor_korrektur.csv`.
- Protokolliert sind alle 1.680 Rechnungen in `varianten.csv`.
- Bekannte Eigenheiten, nach dem Test bewusst nicht mehr geändert: Die Auswahlregel ist bei Verlusten unscharf (Effekt etwa 4 Prozentpunkte). K3 zieht Eurobeträge ab statt zu verketten (+31 % statt +28 %).
- Die 129 Tage vom 17.04. bis 23.08.2024 ergaben keinen vollen Abschnitt und blieben ungetestet.

## WARUM DAS SCHEITERN KÖNNTE
| Risiko | Gegenmaßnahme |
|---|---|
| Zu wenig Geld investiert, um eine starke Rallye mitzunehmen | Vorher entscheiden, ob es um mehr Gewinn oder um weniger Schwankung geht, und die Messlatte dazu wählen |
| Der Gewinn hängt an einem einzigen Trade | Ergebnis immer auch ohne die besten Trades rechnen |
| Echte Gebühren sind höher als angenommen | Mit der aktuellen Preisliste und mit doppelten Kosten rechnen |
| So lange neue Varianten testen, bis zufällig eine passt | Jede neue Idee mit festen Kriterien vorab aufschreiben, gesperrte Daten nur einmal nutzen |
| Der Rekordanstieg 2017–2021 wiederholt sich nicht, dann ist auch Buy and Hold keine sichere Messlatte | Vergangene Renditen nicht als Prognose lesen, Verluste von 80 % einplanen |
| Kurssprünge überspringen den Stop-Loss | Kleine Positionen, kein Hebel, Notaus |
