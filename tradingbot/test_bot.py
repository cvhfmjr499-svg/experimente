import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import bot

B, E = bot.COINS


def px(b, e):
    return {B: b, E: e}


class Strategy(unittest.TestCase):
    def test_trend_and_band(self):
        flat = [100.0, 101.0] * 50
        self.assertTrue(bot.decide(flat[:-1] + [110.0], False)[0])
        self.assertFalse(bot.decide(flat[:-1] + [90.0], True)[0])
        for before in (True, False):  # im Band bleibt der alte Zustand
            self.assertEqual(bot.decide(flat, before)[0], before)

    def test_no_future_data(self):
        c = {s: [100 + (i * 7 % 13) + i * .1 for i in range(200)] for s in bot.COINS}
        a = bot.signals(c, 200)
        for s in c:
            c[s][150] *= 3
        b = bot.signals(c, 200)
        self.assertEqual(a[:151], b[:151])  # Tag 150 darf Schluss 150 nicht kennen
        self.assertNotEqual(a[151], b[151])


class Money(unittest.TestCase):
    def test_round_trip_costs(self):
        a = bot.Account()
        a.rebalance(px(.5, 0), px(100, 10), px(100, 10))
        a.rebalance(px(0, 0), px(100, 10), px(100, 10))
        f, s = bot.FEE, bot.SLIPPAGE
        want = 5000 + 5000 * (1 - s) * (1 - f) / ((1 + s) * (1 + f))
        self.assertAlmostEqual(a.cash, want, 6)
        self.assertEqual(a.coins[B], 0)

    def test_never_negative(self):
        a = bot.Account()
        for i in range(100):
            p = px(100 + i % 9 * 5, 10 + i % 5)
            a.rebalance(px(.5 * (i % 3) / 2, .5 * (i % 2)), p, p)
            self.assertGreaterEqual(a.cash, 0)
            self.assertGreaterEqual(min(a.coins.values()), 0)

    def test_emergency_stop(self):
        a = bot.Account()
        a.rebalance(px(.5, .5), px(100, 10), px(100, 10))
        a.rebalance(px(.5, .5), px(55, 5.5), px(55, 5.5))
        self.assertTrue(a.halted)
        self.assertEqual(sum(a.coins.values()), 0)
        self.assertEqual(a.rebalance(px(.5, .5), px(100, 10), px(100, 10)), [])


class Paper(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        today = int(time.time() * 1000) // bot.DAY * bot.DAY
        self.hist = [(today - i * bot.DAY, 100, 200.0 - i) for i in range(105, 0, -1)]
        self.price = 200
        for p in (mock.patch.object(bot, "DATA", Path(d.name) / "data"),
                  mock.patch.object(bot, "candles", lambda *a: self.hist),
                  mock.patch.object(bot, "get", lambda _: {"bidPrice": self.price, "askPrice": self.price}),
                  mock.patch("builtins.print")):
            p.start()
            self.addCleanup(p.stop)

    def test_buys_once_per_day(self):
        bot.run()
        first = bot.load_state()[0].coins
        self.assertGreater(first[B], 0)
        self.price = 220
        bot.run()
        self.assertEqual(bot.load_state()[0].coins, first)
        rows = (bot.DATA / "equity.csv").read_text().splitlines()
        self.assertEqual(len(rows), 2)  # Kopfzeile und genau eine Prüfung

    def test_refuses_bad_data(self):
        self.price = 20
        with self.assertRaises(ValueError):
            bot.run()
        self.price, self.hist = 200, self.hist[:-1]
        with self.assertRaises(ValueError):
            bot.run()
        self.assertFalse((bot.DATA / "state.json").exists())


if __name__ == "__main__":
    unittest.main()
