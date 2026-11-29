# weval-spc-andon

**Statistical process control and self-evaluated forecasts for operations dashboards** — the two building
blocks behind the Andon of the WEVAL Global Monitoring cockpit, published by
[WEVAL Consulting](https://weval-consulting.com) (Paris · Casablanca) under the MIT licence.

Most monitoring stacks turn a light red when a value crosses a fixed threshold. A Lean / Six Sigma
operations team wants a different question answered: *is the process out of control, or is this
common-cause noise?* And a forecast is only useful if it says how wrong it was the last time.

| Block | What it does |
|---|---|
| `control_chart(values, baseline=0)` | Shewhart individuals chart (X-mR, sigma from the moving range / 1.128) with the Western Electric / Nelson run rules 1–5. Returns limits, violations and a verdict: `in control` / `out of control`. |
| `forecast(values, horizon=24)` | Damped-trend Holt smoothing (Gardner–McKenzie). It **judges itself first**: the last `horizon` points are held out, forecast from the past and compared with reality (MAE, MAPE). Then it forecasts with an 80 % interval drawn from observed errors. Constant or short series are refused, never invented. |

Pure Python 3.8+, no dependency.

```bash
pip install git+https://github.com/Yacineutt/weval-spc-andon
python examples/demo.py      # synthetic data only
python -m unittest discover tests
```

```python
from weval_spc_andon import control_chart, forecast
chart = control_chart(latency_ms, baseline=24 * 13)   # verdict + violated rules
fc = forecast(latency_ms, horizon=24)                  # forecast, low, high, self_evaluation
```

## Why

* **Zero defect needs statistics, not thresholds**: a fixed threshold either cries wolf or stays silent;
  run rules (8 points on one side, 6 points trending…) catch drifts long before a threshold does.
* **Deterministic first, generative second**: the computation stays deterministic and auditable; a
  language model may then *write* the explanation, never compute it.
* **Sovereign**: runs anywhere, no cloud call, no data leaves your servers.

## Français

Deux briques du poste de pilotage WEVAL Global Monitoring : cartes de contrôle SPC (règles de Western
Electric) pour qu'un Andon dise « processus hors contrôle » plutôt que « seuil franchi », et prévisions
de Holt à tendance amortie qui s'auto-évaluent avant de prévoir. Aucune donnée client : les exemples
sont synthétiques. Licence MIT.

## Roadmap

- probabilistic forecasts (quantiles) with Chronos-2 / StatsForecast as optional backends;
- change intelligence: correlate commits and deployments with control-chart violations.
