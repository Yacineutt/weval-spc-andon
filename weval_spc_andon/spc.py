"""Shewhart individuals (X-mR) control chart with Western Electric / Nelson run rules."""
from typing import Dict, List, Sequence

D2 = 1.128  # bias correction constant for a moving range of size 2

RULES = {
    "1": "one point beyond 3 sigma",
    "2": "two of three consecutive points beyond 2 sigma, same side",
    "3": "four of five consecutive points beyond 1 sigma, same side",
    "4": "eight consecutive points on the same side of the centre line",
    "5": "six consecutive points steadily increasing or decreasing",
}


def _limits(base: Sequence[float]) -> Dict[str, float]:
    if len(base) < 2:
        raise ValueError("at least two points are needed to estimate the limits")
    mean = sum(base) / len(base)
    mr = [abs(b - a) for a, b in zip(base, base[1:])]
    sigma = (sum(mr) / len(mr)) / D2 if mr else 0.0
    return {"centre": mean, "sigma": sigma, "ucl": mean + 3 * sigma, "lcl": mean - 3 * sigma}


def control_chart(values: Sequence[float], baseline: int = 0, rules: Sequence[str] = ("1", "2", "3", "4", "5")) -> Dict[str, object]:
    """Judge a series statistically.

    ``values``   : the observations, oldest first.
    ``baseline`` : number of leading points used to set the limits (0 = all points).
    ``rules``    : run rules to apply (each extra rule adds sensitivity and false alarms; rule "1" alone
                   gives about one false alarm every 370 points on pure noise).

    Returns the limits, the list of rule violations ``{"index", "rule", "meaning"}`` and a verdict:
    ``"in control"`` (only common-cause noise) or ``"out of control"`` (a special cause to investigate).
    """
    x = [float(v) for v in values]
    lim = _limits(x[:baseline] if baseline else x)
    c, s = lim["centre"], lim["sigma"]
    z = [((v - c) / s) if s > 0 else 0.0 for v in x]
    hits: List[Dict[str, object]] = []

    def hit(i: int, rule: str) -> None:
        if rule in rules and not any(h["index"] == i and h["rule"] == rule for h in hits):
            hits.append({"index": i, "rule": rule, "meaning": RULES[rule]})

    for i, zi in enumerate(z):
        if abs(zi) > 3:
            hit(i, "1")
        if i >= 2:
            w = z[i - 2:i + 1]
            for sign in (1, -1):
                if sum(1 for v in w if v * sign > 2) >= 2:
                    hit(i, "2")
        if i >= 4:
            w = z[i - 4:i + 1]
            for sign in (1, -1):
                if sum(1 for v in w if v * sign > 1) >= 4:
                    hit(i, "3")
        if i >= 7:
            w = z[i - 7:i + 1]
            if all(v > 0 for v in w) or all(v < 0 for v in w):
                hit(i, "4")
        if i >= 5:
            w = x[i - 5:i + 1]
            if all(b > a for a, b in zip(w, w[1:])) or all(b < a for a, b in zip(w, w[1:])):
                hit(i, "5")
    return {**lim, "points": len(x), "violations": hits,
            "verdict": "out of control" if hits else "in control"}
