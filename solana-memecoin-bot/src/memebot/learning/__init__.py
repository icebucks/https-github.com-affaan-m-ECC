"""Lernsystem (M9): Degradations-Monitor, Kandidatenversionen, Shadow-Betrieb, Freigabe/Rollback.

Grundsätze (Plan K9):
- Lernen = Statistik + regelbasierte Auswertung + Walk-Forward. Kein Sprachmodell im Entscheidungspfad.
- Geändert werden nur Strategie-Parameter innerhalb fester Bandbreiten – nie Risiko-Limits oder harte Grenzen.
- Neue Parameter laufen erst im Shadow-Betrieb (auf danach aufgezeichneten Daten) und werden nur nach
  ausdrücklicher Freigabe durch den Nutzer aktiv. Jede frühere Version kann reaktiviert werden.
"""
