"""ISED RSS-102 Issue 6 reference levels and exemptions."""

from bisect import bisect_right
from typing import Literal

from .fcc import Limit


def reference_level(f_mhz: float, environment: Literal["uncontrolled", "controlled"] = "uncontrolled") -> Limit:
    """Return RSS-102 5.3.2 Table 7/8; boundaries belong to the lower row."""
    if not 10 <= f_mhz <= 300_000:
        raise ValueError("RSS-102 Tables 7/8 apply from 10 to 300000 MHz")
    if environment not in ("uncontrolled", "controlled"):
        raise ValueError("environment must be 'uncontrolled' or 'controlled'")
    # RSS-102 Issue 6 (2023), section 5.3.2, Table 7: uncontrolled rows.
    uncontrolled_rows = (
        (20, lambda f: 27.46, lambda f: 0.0728, lambda f: 2, lambda f: 6),
        (48, lambda f: 58.07 / f**0.25, lambda f: 0.1540 / f**0.25, lambda f: 8.944 / f**0.5, lambda f: 6),
        (300, lambda f: 22.06, lambda f: 0.05852, lambda f: 1.291, lambda f: 6),
        (6000, lambda f: 3.142 * f**0.3417, lambda f: 0.008335 * f**0.3417, lambda f: 0.02619 * f**0.6834, lambda f: 6),
        (15000, lambda f: 61.4, lambda f: 0.163, lambda f: 10, lambda f: 6),
        (150000, lambda f: 61.4, lambda f: 0.163, lambda f: 10, lambda f: 616000 / f**1.2),
        (300000, lambda f: 0.158 * f**0.5, lambda f: 4.21e-4 * f**0.5, lambda f: 6.67e-5 * f, lambda f: 616000 / f**1.2),
    )
    # RSS-102 Issue 6 (2023), section 5.3.2, Table 8: controlled rows.
    controlled_rows = (
        (20, lambda f: 61.4, lambda f: 0.163, lambda f: 10, lambda f: 6),
        (48, lambda f: 129.8 / f**0.25, lambda f: 0.3444 / f**0.25, lambda f: 44.72 / f**0.5, lambda f: 6),
        (100, lambda f: 49.33, lambda f: 0.1309, lambda f: 6.455, lambda f: 6),
        (6000, lambda f: 15.60 * f**0.25, lambda f: 0.04138 * f**0.25, lambda f: 0.6455 * f**0.5, lambda f: 6),
        (15000, lambda f: 137, lambda f: 0.364, lambda f: 50, lambda f: 6),
        (150000, lambda f: 137, lambda f: 0.364, lambda f: 50, lambda f: 616000 / f**1.2),
        (300000, lambda f: 0.354 * f**0.5, lambda f: 9.40e-4 * f**0.5, lambda f: 3.33e-4 * f, lambda f: 616000 / f**1.2),
    )
    rows = controlled_rows if environment == "controlled" else uncontrolled_rows
    _, e_expr, h_expr, s_expr, minutes_expr = next(row for row in rows if f_mhz <= row[0])
    e, h, s = e_expr(f_mhz), h_expr(f_mhz), s_expr(f_mhz)
    minutes = minutes_expr(f_mhz)
    table = "8" if environment == "controlled" else "7"
    return Limit(e, h, s, None, minutes, "RSS-102 Issue 6 (2023), section 5.3.2, Table " + table)


# RSS-102 Issue 6 (2023), section 6.3, Table 11 frequency and distance axes.
_FREQ = (300, 450, 835, 1900, 2450, 3500, 5800)
_DIST = (5, 10, 15, 20, 25, 30, 35, 40, 45, 50)
# RSS-102 Issue 6 (2023), section 6.3, Table 11 power cells (mW).
_SAR = ((45,116,139,163,189,216,246,280,319,362), (32,71,87,104,124,147,175,208,248,296),
        (21,32,41,54,72,96,129,172,228,298), (6,10,18,33,57,92,138,194,257,323),
        (3,7,16,32,56,89,128,170,209,245), (2,6,15,29,50,72,94,114,134,158),
        (1,5,13,23,32,41,54,74,102,128))


def _linear(x: float, values: tuple[float, ...], y: tuple[float, ...]) -> float:
    if x <= values[0]:
        return y[0]
    if x >= values[-1]:
        return y[-1]
    i = next(i for i in range(len(values)-1) if x <= values[i+1])
    return y[i] + (y[i+1]-y[i]) * (x-values[i]) / (values[i+1]-values[i])


def sar_exemption_mw(f_mhz: float, d_mm: float, limb: bool = False, controlled: bool = False,
                     interpolate_distance: bool = True) -> float:
    """Return RSS-102 Table 11 SAR exemption, per its interpolation instructions."""
    if f_mhz > 5800:
        raise ValueError("Table 11 ends at 5800 MHz")
    if f_mhz <= 0 or d_mm < 0 or d_mm > 200:
        raise ValueError("frequency must be positive and distance must be 0–200 mm")
    cols = tuple(_linear(f_mhz, _FREQ, tuple(row[i] for row in _SAR)) for i in range(len(_DIST)))
    if d_mm <= 5:
        value = cols[0]
    elif d_mm >= 50:
        value = cols[-1]
    elif interpolate_distance:
        value = _linear(d_mm, _DIST, cols)
    else:
        # RSS-102 Issue 6 (2023), section 6.3: use the smaller distance column.
        value = cols[bisect_right(_DIST, d_mm) - 1]
    return value * (2.5 if limb else 1) * (5 if controlled else 1)


def frl_exemption_eirp_w(f_mhz: float) -> float:
    """Return RSS-102 section 6.6 FRL exemption EIRP for separation over 20 cm."""
    if f_mhz <= 0:
        raise ValueError("frequency must be positive")
    # RSS-102 Issue 6 (2023), section 6.6 EIRP exemption bands.
    if f_mhz < 20:
        return 1
    if f_mhz < 48:
        return 4.49 / f_mhz**0.5
    if f_mhz < 300:
        return 0.6
    if f_mhz < 6000:
        return 1.31e-2 * f_mhz**0.6834
    return 5
