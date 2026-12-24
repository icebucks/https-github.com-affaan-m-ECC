"""Risikoprüfung. Jede Order muss hier durch. Fester Code, keine KI."""


class Risiko:
    def __init__(self, cfg, startkapital):
        self.c = cfg
        self.hoechststand = startkapital
        self.gestoppt = False
        self.gesperrter_tag = None

    def menge(self, konto, bargeld, preis_brutto, erloes_bei_stop, offene_positionen, tag):
        """Erlaubte Stückzahl; 0 = Order abgelehnt.
        preis_brutto: Kosten je Stück inkl. Gebühr. erloes_bei_stop: was je Stück beim Stop übrig bleibt."""
        if self.gestoppt or tag == self.gesperrter_tag: return 0.0
        if offene_positionen >= self.c["max_offene_positionen"]: return 0.0      # damit auch kein Nachkaufen
        verlust = preis_brutto - erloes_bei_stop
        if erloes_bei_stop <= 0 or verlust <= 0 or konto <= 0: return 0.0
        m = konto * self.c["risiko_pro_trade"] / 100 / verlust
        return min(m, bargeld * min(self.c["max_einsatz"], 100.0) / 100 / preis_brutto)   # nie mehr als vorhanden

    def notaus_grenze(self): return self.hoechststand * (1 - self.c["max_gesamtverlust"] / 100)

    def tagesende(self, konto, konto_gestern, tag):
        if konto <= konto_gestern * (1 - self.c["max_tagesverlust"] / 100): self.gesperrter_tag = tag
        self.hoechststand = max(self.hoechststand, konto)
