# Runde 2: Plan (EINGEFROREN am 25.12.2026, vom Nutzer mit „weiter“ freigegeben, vor dem ersten Lauf)

## Frage
Kann der Bot die großen Abstürze vermeiden und dabei einen guten Teil des Gewinns behalten?
Er muss Buy and Hold nicht mehr in der Rendite schlagen. Er muss aber besser sein, als einfach weniger Bitcoin zu halten.

## Änderungen gegenüber Runde 1
| | Runde 1 | Runde 2 |
|---|---|---|
| Risiko pro Trade | 1 % | 3 % |
| Notaus (unter Höchststand) | 15 % | 40 % |
| Gebühr je Kauf/Verkauf | 0,40 % | 0,80 % (Kraken-Preisliste, unterste Stufe, sofort ausgeführt) |
| Notaus im Test | Neustart im nächsten Halbjahr | Test sofort nicht bestanden |
| Letzte 129 Entwicklungstage | ungetestet | verkürzter 15. Abschnitt |
| Auswahl bei negativer Rendite | unscharf | höchste Rendite gewinnt |

Gleich bleiben: Signal, die 9 Parameter-Kombinationen, Stop-Loss, Spread und Slippage, 2 Jahre einstellen / ½ Jahr testen, 3 % Tagesverlust-Sperre, kein Hebel, kein Nachkaufen.

## Vergleichsgröße „Mischung“
Fester Bitcoin-Anteil, Rest Bargeld, monatlich ausgeglichen, mit denselben Kosten. Der Anteil wird so gewählt, dass die Mischung denselben größten Verlust hat wie der Bot. Sie beantwortet: Bringt das Ein- und Aussteigen etwas, oder reicht es, weniger zu kaufen?

## Bestanden, wenn ALLES gilt (Walk-Forward, alle Abschnitte zusammen, nach Kosten)
1. Größter Verlust höchstens halb so groß wie bei Buy and Hold.
2. Rendite pro Jahr mindestens halb so hoch wie bei Buy and Hold.
3. Endstand höher als bei der Mischung.
4. Punkt 3 gilt auch, wenn die Zeiträume der zwei besten Trades bei Bot UND Mischung gestrichen werden.
5. Punkt 1 bis 3 gelten auch bei doppelten Kosten.
6. Punkt 1 bis 3 gelten auch bei jedem Parameter ±20 %.
7. Mindestens 30 Trades, und der Notaus löst in keinem dieser Läufe aus.
8. Punkt 1 bis 3 gelten auf den gesperrten Daten. Einmalig, nur wenn 1 bis 7 erfüllt sind.

Gegenprobe mit Bitstamp-Kursen: Kippt das Urteil, gilt der Test als nicht bestanden.

## Ehrliche Einschränkungen
- **Die Entwicklungsdaten sind bekannt.** 3 % und 40 % sind auch mit Blick auf Runde 1 gewählt. Hochgerechnet aus 14,4 % ergäbe sich grob: 2 % Risiko → 27 % größter Verlust, 3 % → 37 %, 5 % → 54 % (Schätzung, nicht gerechnet). Ein „bestanden“ zählt deshalb erst mit den gesperrten Daten.
- **Kriterium 4 ist milder als in Runde 1.** Dort wurden die besten Trades nur beim Bot gestrichen. Die alte Fassung wird zur Information mit ausgewiesen.
- **Erwartung vor dem Test:** eher nicht bestanden. Mit 0,80 % Gebühr (doppelte Kosten) kam Runde 1 auf +66 %. Hochgerechnet auf 3 % Risiko wären das grob 25 % pro Jahr (Schätzung), nötig sind für Kriterium 2 rund 38 %.
- **Letzte Runde auf diesen Daten.** Bei „nicht bestanden“ wird nicht weiter an den Werten gedreht.

## Festlegungen für die Rechnung (vor dem Lauf)
- Größter Verlust: auf Tagesschlusskurse gerechnet, bei allen dreien gleich. Der Notaus reagiert zusätzlich auf Tagestiefs.
- Beste Trades: nach Gewinn in Prozent des Kontos beim Kauf.
- Mischung: Ausgleich zur Eröffnung am ersten Tag jedes Monats.
- Punkt 7 zählt für alle sechs Läufe (Basis, doppelte Kosten, vier Parameter-Abweichungen).
