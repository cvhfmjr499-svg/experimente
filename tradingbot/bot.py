#!/usr/bin/env python3
"""Krypto-Trendbot. Echte Binance-Kurse, NUR Spielgeld: es gibt hier keinen Code für echte Aufträge.

  python3 bot.py backtest   Strategie an alten Kursen testen
  python3 bot.py run        einmal prüfen und ggf. (mit Spielgeld) handeln
  python3 bot.py loop       dauerhaft laufen, handelt einmal am Tag
  python3 bot.py status     Kontostand zeigen
  python3 bot.py reset      Konto auf Anfang setzen (alter Stand wird gesichert)
"""
import csv
import json
import os
import random
import statistics
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Einstellungen. Vor dem ersten Backtest festgelegt, nicht nachträglich optimiert.
COINS = ["BTCUSDT", "ETHUSDT"]
START_CASH = 10_000.0
SMA_DAYS = 100        # Trend = Kurs im Vergleich zum Durchschnitt dieser Tage
BAND = 0.02           # erst 2 % über/unter dem Durchschnitt umschalten
VOL_DAYS = 30         # Zeitraum für die Schwankungsmessung
VOL_TARGET = 0.40     # je stärker ein Coin über 40 % im Jahr schwankt, desto kleiner die Position
MIN_CHANGE = 0.10     # Position erst anpassen, wenn sie 10 % des Kontos daneben liegt
FEE = 0.001           # 0,1 % Gebühr je Auftrag
SLIPPAGE = 0.0005     # 0,05 % schlechterer Kurs als angezeigt
MAX_DRAWDOWN = 0.40   # Notbremse: 40 % unter Höchststand -> alles verkaufen, Stopp
MAX_JUMP = 0.25       # Kurs weicht >25 % vom letzten Schlusskurs ab -> nicht handeln

API = "https://data-api.binance.vision/api/v3/"
DAY = 86_400_000
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
HOLDOUT = "2024-01-01"  # ab hier bleibt der Zeitraum für die Endprüfung reserviert


# ---------- Kurse ----------
def get(path):
    with urllib.request.urlopen(API + path, timeout=20) as r:
        return json.load(r)


def candles(symbol, start_ms, now_ms=None):
    """Abgeschlossene Tageskerzen als [(Startzeit, Eröffnung, Schluss)]."""
    now_ms = now_ms or int(time.time() * 1000)
    out = []
    while True:
        part = get(f"klines?symbol={symbol}&interval=1d&limit=1000&startTime={start_ms}")
        out += [(k[0], float(k[1]), float(k[4])) for k in part if k[6] < now_ms]
        if len(part) < 1000:
            break
        start_ms = part[-1][0] + DAY
    if any(b[0] - a[0] != DAY for a, b in zip(out, out[1:])):
        raise ValueError(f"{symbol}: Lücke in den Kursdaten")
    return out


def date(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d")


# ---------- Strategie ----------
def decide(closes, was_on, sma_days=SMA_DAYS, band=BAND, vol_target=VOL_TARGET):
    """(Trend an?, Zielanteil am Konto). `closes` enthält nur abgeschlossene Tage."""
    sma = sum(closes[-sma_days:]) / sma_days
    on = was_on
    if closes[-1] > sma * (1 + band):
        on = True
    elif closes[-1] < sma * (1 - band):
        on = False
    if not on:
        return False, 0.0
    c = closes[-VOL_DAYS - 1:]
    vol = statistics.stdev(b / a - 1 for a, b in zip(c, c[1:])) * 365 ** 0.5
    cap = 1 / len(COINS)
    return True, cap * min(1.0, vol_target / max(vol, 1e-9))


# ---------- Spielgeld-Konto ----------
class Account:
    def __init__(self, cash=START_CASH):
        self.cash = cash
        self.coins = dict.fromkeys(COINS, 0.0)
        self.peak = cash
        self.halted = False

    def equity(self, prices):
        return self.cash + sum(q * prices[s] for s, q in self.coins.items())

    def rebalance(self, targets, bid, ask, fee=FEE, slip=SLIPPAGE, brake=MAX_DRAWDOWN):
        """Bringt das Konto auf die Zielanteile und gibt die Aufträge zurück."""
        eq = self.equity(bid)
        self.peak = max(self.peak, eq)
        if eq < self.peak * (1 - brake):
            self.halted = True
        if self.halted:
            targets = dict.fromkeys(COINS, 0.0)
        diff = {}
        for s in COINS:
            have = self.coins[s] * bid[s]
            want = targets[s] * eq
            closing = want == 0 and have > 0
            opening = have == 0 and want >= 10
            if closing or opening or abs(want - have) > MIN_CHANGE * eq:
                diff[s] = want - have
        trades = []
        for s in sorted(diff, key=diff.get):  # Verkäufe zuerst, damit Geld frei ist
            if diff[s] < 0:
                price = bid[s] * (1 - slip)
                qty = self.coins[s] if targets[s] == 0 else -diff[s] / bid[s]
                self.coins[s] -= qty
                self.cash += qty * price * (1 - fee)
                side = "VERKAUF"
            else:
                price = ask[s] * (1 + slip)
                spend = min(diff[s], self.cash)
                qty = spend / (price * (1 + fee))
                self.coins[s] += qty
                self.cash = max(0.0, self.cash - spend)
                side = "KAUF"
            trades.append({"coin": s, "side": side, "qty": qty, "price": price,
                           "fee": qty * price * fee})
        return trades


# ---------- Backtest ----------
def load_history():
    raw = {s: {t: (o, c) for t, o, c in candles(s, 0)} for s in COINS}
    days = sorted(set.intersection(*(set(v) for v in raw.values())))
    return days, {s: [raw[s][t][0] for t in days] for s in COINS}, \
        {s: [raw[s][t][1] for t in days] for s in COINS}


def signals(closes, n, **params):
    """Ziel für Tag i, berechnet nur aus Schlusskursen bis Tag i-1."""
    warm = max(params.get("sma_days", SMA_DAYS), VOL_DAYS + 1)
    on = dict.fromkeys(COINS, False)
    out = [dict.fromkeys(COINS, 0.0) for _ in range(n)]
    for i in range(warm, n):
        for s in COINS:
            on[s], out[i][s] = decide(closes[s][i - warm:i], on[s], **params)
    return out


def simulate(targets, opens, closes, lo, hi, hold=False, **cost):
    """Handelt zur Eröffnung von Tag i, bewertet zum Schluss von Tag i."""
    acc, curve, log = Account(), [START_CASH], []
    for i in range(lo, hi):
        px = {s: opens[s][i] for s in COINS}
        if not hold:
            log += [dict(t, day=i) for t in acc.rebalance(targets[i], px, px, **cost)]
        elif i == lo:
            log += acc.rebalance({s: 1 / len(COINS) for s in COINS}, px, px, **cost)
        curve.append(acc.equity({s: closes[s][i] for s in COINS}))
    return curve, log, acc


def metrics(curve):
    rets = [b / a - 1 for a, b in zip(curve, curve[1:])]
    peak, dd = curve[0], 0.0
    for v in curve:
        peak = max(peak, v)
        dd = max(dd, 1 - v / peak)
    sd = statistics.pstdev(rets)
    return {"total": curve[-1] / curve[0] - 1,
            "cagr": (curve[-1] / curve[0]) ** (365 / len(rets)) - 1,
            "dd": dd,
            "sharpe": statistics.mean(rets) / sd * 365 ** 0.5 if sd else 0.0}


def round_trips(log):
    """Ergebnis je abgeschlossenem Ein- und Ausstieg, in Prozent des Einsatzes."""
    paid, got, qty, out = {}, {}, {}, []
    for t in log:
        s, value = t["coin"], t["qty"] * t["price"]
        if t["side"] == "KAUF":
            paid[s] = paid.get(s, 0) + value + t["fee"]
            qty[s] = qty.get(s, 0) + t["qty"]
        else:
            got[s] = got.get(s, 0) + value - t["fee"]
            qty[s] -= t["qty"]
            if qty[s] < 1e-12:
                out.append((got.pop(s) / paid.pop(s) - 1) * 100)
                qty[s] = 0
    return out


def line(name, m, extra=""):
    print(f"  {name:<26}{m['total']:>+9.0%}{m['cagr']:>+9.1%}{-m['dd']:>9.0%}{m['sharpe']:>8.2f}  {extra}")


def backtest():
    days, opens, closes = load_history()
    n = len(days)
    first = 200  # gemeinsamer Start, damit alle Varianten gleich lang laufen
    split = next(i for i, d in enumerate(days) if date(d) >= HOLDOUT)
    base = signals(closes, n)
    head = f"  {'':<26}{'Gesamt':>9}{'pro Jahr':>9}{'Einbruch':>9}{'Sharpe':>8}"

    for title, lo, hi in (("ENTWICKLUNG", first, split), ("ENDPRÜFUNG", split, n)):
        print(f"\n{title} {date(days[lo])} bis {date(days[hi - 1])}\n{head}")
        curve, log, acc = simulate(base, opens, closes, lo, hi)
        line("Bot", metrics(curve), f"{len(log)} Aufträge" + (", NOTBREMSE" if acc.halted else ""))
        line("Bot, Kosten doppelt", metrics(simulate(base, opens, closes, lo, hi,
                                                     fee=2 * FEE, slip=2 * SLIPPAGE)[0]))
        line("Kaufen und Halten 50/50", metrics(simulate(None, opens, closes, lo, hi, hold=True)[0]))
        trips = round_trips(log)
        wins, losses = [t for t in trips if t > 0], [t for t in trips if t <= 0]
        if wins and losses:
            print(f"  Abgeschlossene Geschäfte: {len(trips)}, davon {len(wins)} im Plus "
                  f"(Schnitt {statistics.mean(wins):+.1f} %), {len(losses)} im Minus "
                  f"(Schnitt {statistics.mean(losses):+.1f} %)")
        # Gegenprobe: gleiche Signale, aber zeitlich zufällig verschoben. Ohne Notbremse,
        # sonst stünden die Zufallskonten nach dem Auslösen still und sähen zu schlecht aus.
        rng, block = random.Random(1), base[lo:hi]
        real = metrics(simulate(base, opens, closes, lo, hi, brake=1)[0])["sharpe"]
        shifted = []
        for _ in range(300):
            k = rng.randrange(30, len(block) - 30)
            fake = [None] * lo + block[k:] + block[:k]
            shifted.append(metrics(simulate(fake, opens, closes, lo, hi, brake=1)[0])["sharpe"])
        print(f"  Gegenprobe: Bot-Sharpe {real:.2f} schlägt {sum(x < real for x in shifted) / 300:.0%} "
              f"von 300 zufällig verschobenen Signalen (deren Mitte: {statistics.median(shifted):.2f})")

    print(f"\nJAHRE (durchlaufend)\n{head}")
    curve, _, _ = simulate(base, opens, closes, first, n)
    hold, _, _ = simulate(None, opens, closes, first, n, hold=True)
    for y in sorted({date(d)[:4] for d in days[first:]}):
        ix = [i - first for i in range(first, n) if date(days[i])[:4] == y]
        a, b = ix[0], ix[-1] + 2
        line(y + " Bot", metrics(curve[a:b]), f"Halten {hold[b - 1] / hold[a] - 1:+.0%}")

    print(f"\nEMPFINDLICHKEIT (nur Entwicklungszeitraum)\n{head}")
    for sma in (50, 75, 100, 150, 200):
        for vt in (0.3, 0.4, 0.6):
            sig = signals(closes, split, sma_days=sma, vol_target=vt)
            curve, _, acc = simulate(sig, opens, closes, first, split)
            line(f"SMA {sma}, Schwankung {vt:.0%}", metrics(curve), "NOTBREMSE" if acc.halted else
                 "<- Bot" if (sma, vt) == (SMA_DAYS, VOL_TARGET) else "")


# ---------- Papierhandel ----------
def load_state():
    acc, meta = Account(), {"on": dict.fromkeys(COINS, False), "last_day": 0, "prices": {}}
    if (DATA / "state.json").exists():
        d = json.loads((DATA / "state.json").read_text())
        acc.cash, acc.coins, acc.peak, acc.halted = d["cash"], d["coins"], d["peak"], d["halted"]
        meta = {k: d[k] for k in meta}
    return acc, meta


def save_state(acc, meta):
    DATA.mkdir(exist_ok=True)
    tmp = DATA / "state.tmp"
    tmp.write_text(json.dumps({**vars(acc), **meta}, indent=2))
    os.replace(tmp, DATA / "state.json")  # nie eine halb geschriebene Datei


def append_csv(name, row):
    DATA.mkdir(exist_ok=True)
    new = not (DATA / name).exists()
    with open(DATA / name, "a", newline="") as f:
        w = csv.DictWriter(f, row)
        if new:
            w.writeheader()
        w.writerow(row)


def run():
    acc, meta = load_state()
    now = int(time.time() * 1000)
    yesterday = now // DAY * DAY - DAY
    if meta["last_day"] >= yesterday:
        print("Heute schon geprüft, nächste Entscheidung nach 00:00 UTC.")
        return
    targets, bid, ask, on = {}, {}, {}, {}
    for s in COINS:
        hist = candles(s, yesterday - (SMA_DAYS + 5) * DAY, now)
        if len(hist) < SMA_DAYS or hist[-1][0] != yesterday:
            raise ValueError(f"{s}: Kursdaten fehlen oder sind veraltet, kein Handel")
        closes = [c for _, _, c in hist]
        book = get(f"ticker/bookTicker?symbol={s}")
        bid[s], ask[s] = float(book["bidPrice"]), float(book["askPrice"])
        if not 0 < bid[s] <= ask[s] or abs(bid[s] / closes[-1] - 1) > MAX_JUMP:
            raise ValueError(f"{s}: Kurs unplausibel ({bid[s]}), kein Handel")
        on[s], targets[s] = decide(closes, meta["on"][s])
        print(f"{s}: Schluss {closes[-1]:,.2f}, Durchschnitt {sum(closes[-SMA_DAYS:]) / SMA_DAYS:,.2f}"
              f" -> Trend {'AN' if on[s] else 'AUS'}, Ziel {targets[s]:.0%}")
    trades = acc.rebalance(targets, bid, ask)
    save_state(acc, {"on": on, "last_day": yesterday, "prices": bid})
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    for t in trades:
        append_csv("trades.csv", {"time": stamp, **t})
        print(f"  {t['side']} {t['qty']:.6f} {t['coin']} zu {t['price']:,.2f}")
    if not trades:
        print("  Nichts zu tun.")
    append_csv("equity.csv", {"time": stamp, "equity": round(acc.equity(bid), 2)})
    status()


def status():
    acc, meta = load_state()
    if not meta["last_day"]:
        print("Noch nicht gestartet. Los geht es mit: python3 bot.py run")
        return
    eq = acc.equity(meta["prices"])
    print(f"Konto (Spielgeld): {eq:,.2f} USDT ({eq / START_CASH - 1:+.2%}), davon bar {acc.cash:,.2f}")
    for s, q in acc.coins.items():
        if q:
            print(f"  {s}: {q:.6f} = {q * meta['prices'][s]:,.2f}")
    if acc.halted:
        print("  NOTBREMSE AKTIV: Der Bot kauft nichts mehr, bis du 'reset' ausführst.")


def reset():
    if DATA.exists():
        old = HERE / f"data-alt-{int(time.time())}"
        DATA.rename(old)
        print(f"Alter Stand gesichert in {old.name}")
    print("Konto zurückgesetzt.")


def loop():
    print("Bot läuft, Strg+C beendet ihn.")
    while True:
        try:
            run()
            wait = 86_400 - time.time() % 86_400 + 60  # nächster Tag, 00:01 UTC
        except (OSError, ValueError) as e:
            print(f"Fehler: {e}. Neuer Versuch in 5 Minuten.")
            wait = 300
        time.sleep(wait)


if __name__ == "__main__":
    cmds = {f.__name__: f for f in (backtest, run, loop, status, reset)}
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    try:
        cmds[sys.argv[1]]()
    except KeyboardInterrupt:
        print("\nBeendet.")
    except (OSError, ValueError) as e:
        sys.exit(f"Fehler: {e}")
