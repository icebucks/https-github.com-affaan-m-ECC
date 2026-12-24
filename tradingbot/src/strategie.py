"""Signal: Trendfolge mit Durchschnitt. Jeder Wert an Tag i benutzt nur Kurse bis zum Schluss von Tag i."""
import numpy as np


def durchschnitt(schluss, n):
    s = np.cumsum(np.insert(np.asarray(schluss, float), 0, 0.0))
    r = np.full(len(schluss), np.nan)
    if len(schluss) >= n: r[n - 1:] = (s[n:] - s[:-n]) / n
    return r


def schwankung(hoch, tief, schluss, n):
    """ATR: durchschnittliche Tagesschwankung inklusive Kurssprung zum Vortag."""
    vor = np.concatenate([[np.nan], schluss[:-1]])
    tr = np.fmax(hoch - tief, np.fmax(abs(hoch - vor), abs(tief - vor)))
    return durchschnitt(tr, n)


def im_trend(schluss, n):
    """True = Schlusskurs über dem Durchschnitt. Ohne genug Historie immer False."""
    d = durchschnitt(schluss, n)
    return np.where(np.isnan(d), False, schluss > d)
