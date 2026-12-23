"""Schritt 1: Marktdaten. Tageskerzen aus dem öffentlichen Binance-Archiv, ohne API-Schlüssel."""
import datetime as dt
import http.client
import io
import re
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ARCHIV = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
ORDNER = Path("daten")
SPALTEN = ["open", "high", "low", "close", "volume"]


def _get(url):
    for versuch in range(5):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except (OSError, http.client.HTTPException) as e:
            if versuch == 4 or (isinstance(e, urllib.error.HTTPError) and e.code < 500):
                raise
            time.sleep(2 ** versuch)


def _liste(prefix):
    xml = _get(f"{ARCHIV}?prefix={prefix}").decode()
    if "<IsTruncated>true" in xml:
        raise RuntimeError(f"Dateiliste unvollständig: {prefix}")
    return re.findall(r"<Key>([^<]+\.zip)</Key>", xml)


def lese_zip(roh, tage=True):
    with zipfile.ZipFile(io.BytesIO(roh)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(6))
    df.columns = ["zeit", *SPALTEN]
    # Bis 2024 Millisekunden, seit 2025 Mikrosekunden.
    ms = df["zeit"].where(df["zeit"] < 10**14, df["zeit"] // 1000)
    zeit = pd.to_datetime(ms, unit="ms")
    df.index = (zeit.dt.normalize() if tage else zeit).rename("datum")
    return df[SPALTEN].astype(float)


def pruefe(df, coin):
    if df.index.has_duplicates or not df.index.is_monotonic_increasing:
        raise ValueError(f"{coin}: Datum doppelt oder unsortiert")
    if (df[SPALTEN[:4]] <= 0).any().any() or df.isna().any().any():
        raise ValueError(f"{coin}: ungültige Preise")
    if (df.high < df[["open", "close", "low"]].max(axis=1)).any() or (
        df.low > df[["open", "close"]].min(axis=1)
    ).any():
        raise ValueError(f"{coin}: Hoch/Tief passt nicht zu Eröffnung/Schluss")


def lade(coin, aktualisieren=True):
    datei = ORDNER / f"{coin}.csv"
    alt = pd.read_csv(datei, index_col="datum", parse_dates=True) if datei.exists() else None
    if not aktualisieren:
        if alt is None:
            raise SystemExit(f"Keine Daten für {coin}. Zuerst: python -m quantbot daten")
        return alt
    basis, name = "data/spot/{}/klines/" + f"{coin}USDT/1d/", f"{coin}USDT-1d-"
    letzter = alt.index[-1] if alt is not None else pd.Timestamp("2000-01-01")
    monate = _liste(basis.format("monthly"))
    neu = [k for k in monate if pd.Period(k[-11:-4], "M").end_time.normalize() > letzter]
    # Tage, für die es noch keine Monatsdatei gibt
    if monate:
        tag = max(letzter, pd.Period(monate[-1][-11:-4], "M").end_time.normalize())
    else:
        raise SystemExit(f"{coin}USDT nicht im Archiv gefunden")
    heute = pd.Timestamp(dt.datetime.now(dt.timezone.utc).date())
    for monat in pd.period_range(tag + pd.Timedelta(days=1), heute, freq="M"):
        neu += [k for k in _liste(basis.format("daily") + name + str(monat))
                if pd.Timestamp(k[-14:-4]) > tag]
    with ThreadPoolExecutor(5) as pool:
        teile = list(pool.map(lambda k: lese_zip(_get(f"{ARCHIV}/{k}")), neu))
    df = pd.concat([t for t in [alt, *teile] if t is not None])
    df = df[~df.index.duplicated()].sort_index()
    pruefe(df, coin)
    if neu:
        ORDNER.mkdir(exist_ok=True)
        df.to_csv(datei)
    return df


def lade_alle(coins, aktualisieren=True):
    try:
        with ThreadPoolExecutor(3) as pool:
            return dict(zip(coins, pool.map(lambda c: lade(c, aktualisieren), coins)))
    except (OSError, http.client.HTTPException) as e:
        raise SystemExit(f"Download fehlgeschlagen: {e}")


def lade_fein(coin, takt, ab):
    """Feinere Kerzen (z. B. 1h, 5m) ab einem Monat, ohne Zwischenspeicher."""
    kopf = f"klines/{coin}USDT/{takt}/{coin}USDT-{takt}-"
    monate = [k for k in _liste(f"data/spot/monthly/{kopf}") if k[-11:-4] >= ab[:7]]
    rest = pd.period_range(pd.Period(monate[-1][-11:-4], "M") + 1 if monate else ab[:7],
                           dt.datetime.now(dt.timezone.utc).strftime("%Y-%m"), freq="M")
    tage = [k for m in rest for k in _liste(f"data/spot/daily/{kopf}{m}")]
    with ThreadPoolExecutor(8) as pool:
        teile = list(pool.map(lambda k: lese_zip(_get(f"{ARCHIV}/{k}"), False), monate + tage))
    df = pd.concat(teile)
    df = df[~df.index.duplicated()].sort_index()
    pruefe(df, coin)
    return df.loc[ab:]
