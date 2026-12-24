# Prüfbericht Kursdaten BTC/EUR (Tageskerzen, UTC)

Abgerufen am 24.12.2026. Adressen, Abrufzeit und Prüfsummen stehen in `roh/quellen.json`, alle Einzelwerte in `pruefung.json`.

| Quelle | Zeitraum | Tage | Lücken | Duplikate | falsche Uhrzeit | unlogische Kerzen |
|---|---|---|---|---|---|---|
| Coinbase (Hauptquelle) | 23.04.2015 – 23.12.2026 | 4.260 | 3 Tage | 0 | 0 | 0 |
| Bitstamp (Gegenprobe) | 16.04.2016 – 23.12.2026 | 3.904 | 0 | 0 | 0 | 0 |
| Kraken (Gegenprobe) | 03.01.2025 – 23.12.2026 | 720 | 0 | 0 | 0 | 0 |

## Lücken
- **25./26.04.2015:** in keiner der drei Dateien vorhanden. Nichts geschätzt, die Reihe beginnt deshalb erst am 27.04.2015.
- **12.07.2016:** echter Kurs von Bitstamp eingesetzt, in Spalte `quelle` gekennzeichnet.

## Zeitzonen
Alle Kerzen beginnen um 00:00 UTC. Die Tagesänderungen passen ohne Versatz fast perfekt zusammen (Korrelation 0,99 mit Bitstamp, 1,00 mit Kraken), bei einem Tag Versatz gar nicht (rund 0).

## Abweichungen zwischen den Börsen
- Üblich sind 0,05 % beim Schlusskurs.
- An 65 Tagen sind es mehr als 2 %: 8 in 2016, 49 in 2017, 7 in 2018, 1 in 2021, keiner im gesperrten Teil.
- Schiedsrichter war der erste echte Handel bei Kraken nach Tagesschluss: An 50 der 65 Tage lag Bitstamp näher, an 15 Coinbase. An 42 Tagen lag Coinbase über 2 % daneben, höchstens 9,4 % (22.12.2017).
- Einzelne Ausschläge gibt es nur bei Coinbase, z. B. Hoch am 10.08.2017 69 % über Bitstamp, Tief am 26.11.2020 16 % darunter. Ob das echte Kurzausschläge oder Datenfehler sind, ist nicht geklärt.

**Umgang damit:** Die Coinbase-Daten bleiben unverändert, nichts wird geglättet. Phase 3 wird zusätzlich mit Bitstamp-Kursen gerechnet. Kippt das Ergebnis dabei, wird das gemeldet.

## Aufteilung
| Teil | Zeitraum | Tage |
|---|---|---|
| Entwicklung (`kurse_entwicklung.csv`) | 27.04.2015 – 23.08.2024 | 3.407 |
| Gesperrt (`gesperrt/kurse_gesperrt.csv`) | 24.08.2024 – 23.12.2026 | 852 |

Aus dem gesperrten Teil wurden nur Fehlerzahlen ausgegeben, keine Kurse.

## Crashs im Entwicklungsteil (Schlusskurse, Coinbase)
| Vom Hoch | bis zum Tief | Verlust |
|---|---|---|
| 16.12.2017 | 15.12.2018 | −83,1 % |
| 14.02.2020 | 12.03.2020 | −53,8 % |
| 08.11.2021 | 21.11.2022 | −73,6 % |
