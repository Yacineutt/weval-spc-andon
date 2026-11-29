"""Damped-trend Holt forecasting that evaluates itself before forecasting."""
import math
from typing import Dict, List, Optional, Sequence, Tuple

ALPHAS = (0.1, 0.2, 0.3, 0.5, 0.7, 0.9)
BETAS = (0.01, 0.05, 0.1, 0.2, 0.4)


def _holt(y: Sequence[float], a: float, b: float, phi: float) -> Tuple[float, float, List[float]]:
    lv, tr = y[0], (y[1] - y[0]) if len(y) > 1 else 0.0
    err = []
    for v in y[1:]:
        err.append(v - (lv + phi * tr))
        nl = a * v + (1 - a) * (lv + phi * tr)
        tr = b * (nl - lv) + (1 - b) * phi * tr
        lv = nl
    return lv, tr, err


def _fit(y: Sequence[float], phi: float) -> Tuple[float, float]:
    best = None
    for a in ALPHAS:
        for b in BETAS:
            e = _holt(y, a, b, phi)[2]
            sse = sum(v * v for v in e[5:] or e)
            if best is None or sse < best[0]:
                best = (sse, a, b)
    return best[1], best[2]


def _damped(h: int, phi: float) -> float:
    return h if phi == 1 else phi * (1 - phi ** h) / (1 - phi)


def forecast(values: Sequence[float], horizon: int = 24, phi: float = 0.92,
             non_negative: Optional[bool] = None, reliable_below_pct: float = 20.0) -> Dict[str, object]:
    """Forecast ``horizon`` steps ahead, after a self-evaluation on the last ``horizon`` points.

    Returns ``{"forecast": [...], "low": [...], "high": [...], "self_evaluation": {...}}`` or
    ``{"forecast": None, "reason": ...}`` when the series is too short or constant (nothing is invented).
    """
    y = [float(v) for v in values]
    if len(y) < 3 * horizon:
        return {"forecast": None, "reason": "series too short: %d points, %d needed" % (len(y), 3 * horizon)}
    if max(y) - min(y) < 1e-12:
        return {"forecast": None, "reason": "constant series: nothing to forecast"}
    if non_negative is None:
        non_negative = min(y) >= 0
    clip = (lambda v: max(0.0, v)) if non_negative else (lambda v: v)

    train, test = y[:-horizon], y[-horizon:]
    a, b = _fit(train, phi)
    lv, tr, _ = _holt(train, a, b, phi)
    back = [clip(lv + tr * _damped(h, phi)) for h in range(1, horizon + 1)]
    mae = sum(abs(p - r) for p, r in zip(back, test)) / horizon
    scale = sum(abs(r) for r in test) / horizon
    mape = 100 * mae / scale if scale > 1e-12 else None

    a, b = _fit(y, phi)
    lv, tr, err = _holt(y, a, b, phi)
    recent = err[-7 * horizon:] or err
    sd = math.sqrt(sum(e * e for e in recent) / len(recent))
    fc, lo, hi = [], [], []
    for h in range(1, horizon + 1):
        c = lv + tr * _damped(h, phi)
        m = 1.2816 * sd * math.sqrt(h)  # 80 % interval
        fc.append(clip(c)); lo.append(clip(c - m)); hi.append(clip(c + m))
    return {"forecast": fc, "low": lo, "high": hi, "alpha": a, "beta": b, "phi": phi,
            "self_evaluation": {"mae": mae, "mape_pct": mape,
                                "reliable": mape is not None and mape <= reliable_below_pct}}
