"""weval-spc-andon — statistical process control and self-evaluated forecasts for operations dashboards.

Two small, dependency-free building blocks used in the WEVAL Global Monitoring cockpit:

* ``control_chart``: Shewhart individuals chart (mean ± 3 sigma from the moving range) with the
  Western Electric / Nelson run rules, so an Andon light can say "process out of control" instead
  of "a value crossed a fixed threshold".
* ``forecast``: damped-trend Holt exponential smoothing that first judges itself (the last horizon is
  held out, forecast from the past and compared with reality) before forecasting, with an 80 %
  interval drawn from observed errors.

Pure Python 3.8+, no third-party dependency, MIT licence.
"""
from .spc import control_chart, RULES
from .forecast import forecast

__all__ = ["control_chart", "forecast", "RULES"]
__version__ = "0.1.0"
