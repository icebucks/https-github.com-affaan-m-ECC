"""Lädt echte Tageskerzen BTC/EUR von drei Börsen und speichert sie unverändert, mit Quelle und Abrufdatum.
Aufruf:  python3 src/laden.py"""
import csv, datetime as dt, hashlib, json, pathlib, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROH = pathlib.Path(__file__).resolve().parents[1] / "data" / "roh"
TAG = 86400
SPALTEN = ["zeit", "eroeffnung", "hoch", "tief", "schluss", "volumen"]


def hole(url, versuche=5):
    for i in range(versuche):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "python"}), timeout=30))
        except Exception:
            if i == versuche - 1: raise
            time.sleep(2 ** i)


def iso(s): return dt.datetime.fromtimestamp(s, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def coinbase(heute):
    basis = "https://api.exchange.coinbase.com/products/BTC-EUR/candles?granularity=86400"
    zeilen, s = [], int(dt.datetime(2015, 4, 1, tzinfo=dt.timezone.utc).timestamp())
    while s < heute:
        e = min(s + 299 * TAG, heute)
        # Coinbase liefert: Zeit, Tief, Hoch, Eröffnung, Schluss, Volumen
        zeilen += [[k[0], k[3], k[2], k[1], k[4], k[5]] for k in hole(f"{basis}&start={iso(s)}&end={iso(e)}")]
        s = e + TAG; time.sleep(0.3)
    return basis, zeilen


def bitstamp(heute):
    basis = "https://www.bitstamp.net/api/v2/ohlc/btceur/?step=86400&limit=1000"
    zeilen, s = [], int(dt.datetime(2016, 4, 1, tzinfo=dt.timezone.utc).timestamp())
    while s < heute:
        ks = hole(f"{basis}&start={s}")["data"]["ohlc"]
        zeilen += [[int(k["timestamp"]), k["open"], k["high"], k["low"], k["close"], k["volume"]] for k in ks]
        s = max([s + 999 * TAG] + [int(k["timestamp"]) for k in ks]) + TAG; time.sleep(0.3)
    return basis, zeilen


def kraken(heute):
    url = "https://api.kraken.com/0/public/OHLC?pair=XBTEUR&interval=1440"
    r = hole(url)
    if r["error"]: raise RuntimeError(r["error"])
    return url, [[k[0], k[1], k[2], k[3], k[4], k[6]] for k in r["result"]["XXBTZEUR"]]


def lade(f):
    heute = int(time.time()) // TAG * TAG            # Beginn des laufenden UTC-Tags
    url, zeilen = f(heute)
    zeilen = sorted((z for z in zeilen if z[0] < heute), key=lambda z: z[0])   # laufender Tag ist unfertig -> weg
    p = ROH / f"{f.__name__}.csv"
    with p.open("w", newline="") as h:
        w = csv.writer(h); w.writerow(SPALTEN); w.writerows(zeilen)
    return f.__name__, {"url": url, "abgerufen_utc": iso(time.time()), "zeilen": len(zeilen),
                        "von": iso(zeilen[0][0]), "bis": iso(zeilen[-1][0]), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}


if __name__ == "__main__":
    ROH.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex: info = dict(ex.map(lade, [coinbase, bitstamp, kraken]))
    (ROH / "quellen.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
    for k, v in info.items(): print(k, v["zeilen"], v["von"][:10], v["bis"][:10])
