"""Synthetic demo: an API latency series (no real data) judged by SPC, then forecast."""
import math
import random

from weval_spc_andon import control_chart, forecast

rnd = random.Random(2026)
latency_ms = [420 + rnd.gauss(0, 12) for t in range(24 * 14)]
latency_ms[-6:] = [v + 140 for v in latency_ms[-6:]]  # a deployment adds 140 ms in the last 6 hours

chart = control_chart(latency_ms, baseline=24 * 13, rules=("1", "2"))
print("verdict:", chart["verdict"], "| limits: %.0f - %.0f ms" % (chart["lcl"], chart["ucl"]))
for v in [v for v in chart["violations"] if v["index"] >= len(latency_ms) - 24][:6]:
    print("  point", v["index"], "rule", v["rule"], "-", v["meaning"])

fc = forecast(latency_ms[:-6], horizon=24)
ev = fc["self_evaluation"]
print("next 24 h: %.0f ms (80 %%: %.0f - %.0f) | self-evaluation error %.1f %%, %s"
      % (fc["forecast"][-1], fc["low"][-1], fc["high"][-1], ev["mape_pct"], "reliable" if ev["reliable"] else "indicative"))
