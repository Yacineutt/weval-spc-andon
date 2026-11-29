import math
import random
import unittest

from weval_spc_andon import control_chart, forecast


class TestSPC(unittest.TestCase):
    def test_noise_is_in_control(self):
        rnd = random.Random(7)
        x = [100 + rnd.gauss(0, 1) for _ in range(60)]
        self.assertEqual(control_chart(x, rules=("1",))["verdict"], "in control")

    def test_shift_is_detected(self):
        rnd = random.Random(7)
        x = [100 + rnd.gauss(0, 1) for _ in range(40)] + [104 + rnd.gauss(0, 1) for _ in range(10)]
        r = control_chart(x, baseline=40)
        self.assertEqual(r["verdict"], "out of control")
        self.assertTrue(any(v["index"] >= 40 for v in r["violations"]))


class TestForecast(unittest.TestCase):
    def test_trend_with_daily_noise(self):
        rnd = random.Random(3)
        y = [50 + 0.2 * t + 3 * math.sin(2 * math.pi * t / 24) + rnd.gauss(0, 0.5) for t in range(24 * 10)]
        r = forecast(y, horizon=24)
        self.assertEqual(len(r["forecast"]), 24)
        self.assertTrue(all(lo <= f <= hi for f, lo, hi in zip(r["forecast"], r["low"], r["high"])))
        self.assertIsNotNone(r["self_evaluation"]["mape_pct"])

    def test_constant_series_is_not_forecast(self):
        self.assertIsNone(forecast([0.0] * 100)["forecast"])


if __name__ == "__main__":
    unittest.main()
