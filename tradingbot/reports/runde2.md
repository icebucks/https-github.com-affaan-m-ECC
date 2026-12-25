# Runde 2: Ergebnis – NICHT BESTANDEN (25.12.2026)

Regeln: `PLAN_RUNDE2.md`, eingefroren in Commit d827fb2 vor dem Lauf. Testzeitraum 2017-04-26 bis 2024-08-23, Start 1.000 €, nach Kosten.

| | Bot | Mischung (36,5 % Bitcoin) | Buy and Hold |
|---|---|---|---|
| Endstand | 4.091 € | 6.534 € | 47.887 € |
| Rendite pro Jahr | +21,2 % | +29,2 % | +69,5 % |
| Größter Verlust | 45,3 % | 45,3 % | 83,1 % |

**Notaus:** In diesem Lauf löste er am 03.04.2019 aus, bei 1.328 € (Höchststand 2.227 €). Ab da wäre der Bot in Wirklichkeit gestoppt. Die 4.091 € unterstellen einen Neustart im nächsten Halbjahr.

## Kriterien
| | Kriterium | Coinbase | Bitstamp |
|---|---|---|---|
| K1 | Größter Verlust höchstens halb so groß | **nicht erfüllt** | erfüllt |
| K2 | Rendite pro Jahr mindestens halb so hoch | **nicht erfüllt** | **nicht erfüllt** |
| K3 | Besser als die Mischung | **nicht erfüllt** | **nicht erfüllt** |
| K4 | K3 ohne die Zeiträume der zwei besten Trades | **nicht erfüllt** | **nicht erfüllt** |
| K5 | K1–K3 bei doppelten Kosten | **nicht erfüllt** | **nicht erfüllt** |
| K6 | K1–K3 bei Parametern ±20 % | **nicht erfüllt** | **nicht erfüllt** |
| K7 | Mindestens 30 Trades und nie Notaus | **nicht erfüllt** | **nicht erfüllt** |
| K8 | Gesperrte Daten | nicht geprüft | nicht geprüft |

## Alle Läufe
| Lauf | Bot | pro Jahr | Verlust | Mischung | Notaus | Bitstamp: Bot | Verlust | Mischung | Notaus |
|---|---|---|---|---|---|---|---|---|---|
| basis | 4.091 € | +21,2 % | 45,3 % | 6.534 € | ja | 3.905 € | 40,4 % | 5.296 € | ja |
| kosten_doppelt | 2.182 € | +11,2 % | 41,3 % | 5.160 € | ja | 1.912 € | 45,6 % | 6.379 € | ja |
| tage-20% | 3.544 € | +18,8 % | 37,8 % | 4.636 € | nein | 3.063 € | 35,0 % | 4.141 € | nein |
| tage+20% | 3.993 € | +20,8 % | 42,2 % | 5.658 € | ja | 3.779 € | 39,6 % | 5.095 € | nein |
| stop-20% | 5.573 € | +26,4 % | 42,8 % | 5.825 € | ja | 4.706 € | 45,8 % | 6.818 € | ja |
| stop+20% | 3.806 € | +20,0 % | 37,9 % | 4.660 € | nein | 3.482 € | 37,3 % | 4.580 € | nein |

## Alle Testabschnitte (Coinbase)
| Von | Bis | Durchschnitt | Stop | Trades | Bot | Verlust | Buy and Hold | Verlust |
|---|---|---|---|---|---|---|---|---|
| 2017-04-26 | 2017-10-24 | 50 Tage | 2× | 7 | +40,9 % | 16,1 % | +302,5 % | 37,9 % |
| 2017-10-25 | 2018-04-24 | 200 Tage | 2× | 4 | +6,4 % | 32,6 % | +66,2 % | 67,7 % |
| 2018-04-25 | 2018-10-23 | 100 Tage | 2× | 6 | −10,3 % | 10,3 % | −29,5 % | 38,3 % |
| 2018-10-24 | 2019-04-23 | 200 Tage | 2× | 1 | −1,3 % | 1,3 % | −11,6 % | 50,3 % |
| 2019-04-24 | 2019-10-22 | 200 Tage | 2× | 4 | −5,9 % | 5,9 % | +46,1 % | 37,2 % |
| 2019-10-23 | 2020-04-21 | 50 Tage | 2× | 4 | +0,2 % | 8,0 % | −12,4 % | 53,8 % |
| 2020-04-22 | 2020-10-20 | 50 Tage | 3× | 7 | +4,2 % | 8,2 % | +59,3 % | 16,9 % |
| 2020-10-21 | 2021-04-20 | 50 Tage | 2× | 1 | +159,7 % | 17,5 % | +366,0 % | 24,2 % |
| 2021-04-21 | 2021-10-19 | 50 Tage | 2× | 7 | +8,1 % | 9,0 % | +17,6 % | 47,8 % |
| 2021-10-20 | 2022-04-19 | 50 Tage | 2× | 7 | −10,1 % | 10,5 % | −30,4 % | 46,9 % |
| 2022-04-20 | 2022-10-18 | 50 Tage | 2× | 4 | −8,5 % | 8,5 % | −49,0 % | 53,1 % |
| 2022-10-19 | 2023-04-18 | 50 Tage | 2× | 4 | +19,3 % | 7,1 % | +41,3 % | 28,0 % |
| 2023-04-19 | 2023-10-17 | 50 Tage | 2× | 10 | −9,4 % | 11,4 % | −3,0 % | 17,9 % |
| 2023-10-18 | 2024-04-16 | 200 Tage | 4× | 1 | +29,8 % | 6,6 % | +123,8 % | 15,3 % |
| 2024-04-17 | 2024-08-23 | 200 Tage | 2× | 2 | −3,3 % | 4,1 % | −5,6 % | 24,6 % |

## Prüfung
- Unabhängiger Nachbau: alle 12 Läufe gleich, Regeln und Code unverändert seit dem Einfrieren.
- **Testregel zulasten des Bots:** Offene Positionen werden an jedem Halbjahresende verkauft und am Folgetag zurückgekauft (7 von 69 Trades). Der Prüfer hat testweise durchlaufen lassen (Coinbase, Basis): 5.250 €, +25,4 % pro Jahr, 37,3 % Verlust, kein Notaus, Mischung 4.522 €. K1 und K3 wären dann erfüllt; K2 (nötig rund 35 % pro Jahr), K4, K5 und K6 weiterhin nicht. Diese Variante war nicht vorab festgelegt und zählt nicht. „Schlechter als die Mischung“ gilt also nur unter der geplanten Testregel, „nicht bestanden“ in beiden Fällen.
- Die 3-%-Tagessperre hat bei Tageskerzen keine Wirkung.
- 1.800 Rechnungen stehen in `varianten_runde2.csv`.

## Steuer (grobe Schätzung, keine Beratung)
Bot rund 775 € bei 35 % Steuersatz. Buy and Hold 0 €, weil länger als ein Jahr gehalten. Die Mischung wäre bei jedem Ausgleich teilweise steuerpflichtig, das ist nicht berechnet.

## Fazit
Das Signal hat in fallenden Märkten Verluste begrenzt, aber zu viele kleine Fehlkäufe und Gebühren verursacht und die großen Anstiege nur teilweise mitgenommen. Ohne den Trade 21.10.2020 – 19.04.2021 (+160 %) und den zweitbesten blieben 1.185 €. Kein Paper-Bot. Auf diesen Daten wird nicht weiter an den Werten gedreht; die gesperrten Daten bleiben unbenutzt.

## WARUM DAS SCHEITERN KÖNNTE
| Risiko | Gegenmaßnahme |
|---|---|
| Doch weiterdrehen, bis zufällig etwas besteht | Hier aufhören; neue Ideen nur mit neuem Plan und unbenutzten Daten |
| Viele Fehlkäufe in Seitwärtsphasen, jeder kostet rund 2 % Gebühren und Rutsch | Seltener handeln oder gar nicht |
| Höheres Risiko löst den Notaus im Tief aus | Notaus und Einsatz zusammen festlegen, vorher durchrechnen |
| Auch Buy and Hold kann scheitern, 83 % Verlust kamen vor | Nur Geld einsetzen, dessen Verlust man aushält |
