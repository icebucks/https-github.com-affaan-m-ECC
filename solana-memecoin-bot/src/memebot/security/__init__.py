"""Token Security Engine (M4): harte Ausschlüsse, Rug-Risk-Score 0–100, Klassifizierung.

Grundsätze:
- Fehlende Daten sind nie „sicher“.
- Bei abweichenden Quellen gilt immer die strengere Bewertung.
- Nur SAFE mit Risk-Score ≤ ``risk.security.max_risk_score`` darf automatisch gekauft werden.
"""
