"""FCC 47 CFR 1.1310 MPE and 1.1307(b)(3) exemptions."""

from dataclasses import dataclass
import math
from typing import Literal, Sequence

from .units import erp_from_power_mw, wavelength_m


@dataclass(frozen=True)
class Limit:
    """An external RF reference limit."""

    e_v_m: float | None
    h_a_m: float | None
    s_w_m2: float | None
    s_mw_cm2: float | None
    avg_minutes: float
    source: str


@dataclass(frozen=True)
class Result:
    """Result of testing a single FCC routine-evaluation exemption."""

    exempt: bool
    test: str  # "1 mW", "P_th", "ERP table", or "none" (no test applies)
    threshold: float | None
    margin_ratio: float | None  # compared / threshold; <= 1 means exempt
    citation: str
    compared: float | None = None  # the quantity the rule compares, in `unit`
    unit: str = "mW"
    compared_as: str = ""  # which quantity, in the rule's words


def mpe_limit(f_mhz: float, population: Literal["general", "occupational"] = "general") -> Limit:
    """Return Table 1 MPE; FCC range boundaries are assigned to the lower row."""
    if not 0.3 <= f_mhz <= 100_000:
        raise ValueError("FCC Table 1 applies from 0.3 to 100000 MHz")
    if population not in ("general", "occupational"):
        raise ValueError("population must be 'general' or 'occupational'")
    # 47 CFR 1.1310(e)(1), Table 1, occupational/controlled rows (i).
    occupational_rows = (
        (3, lambda f: 614, lambda f: 1.63, lambda f: 100, 6),
        (30, lambda f: 1842 / f, lambda f: 4.89 / f, lambda f: 900 / f**2, 6),
        (300, lambda f: 61.4, lambda f: 0.163, lambda f: 1.0, 6),
        (1500, lambda f: None, lambda f: None, lambda f: f / 300, 6),
        (100_000, lambda f: None, lambda f: None, lambda f: 5.0, 6),
    )
    # 47 CFR 1.1310(e)(1), Table 1, general-population/uncontrolled rows (ii).
    general_rows = (
        (1.34, lambda f: 614, lambda f: 1.63, lambda f: 100, 30),
        (30, lambda f: 824 / f, lambda f: 2.19 / f, lambda f: 180 / f**2, 30),
        (300, lambda f: 27.5, lambda f: 0.073, lambda f: 0.2, 30),
        (1500, lambda f: None, lambda f: None, lambda f: f / 1500, 30),
        (100_000, lambda f: None, lambda f: None, lambda f: 1.0, 30),
    )
    rows = occupational_rows if population == "occupational" else general_rows
    upper, e_expr, h_expr, s_expr, minutes = next(row for row in rows if f_mhz <= row[0])
    e, h, s = e_expr(f_mhz), h_expr(f_mhz), s_expr(f_mhz)
    return Limit(e, h, s * 10 if s is not None else None, s, minutes,
                 "47 CFR 1.1310(e)(1), Table 1")


def sar_exemption_threshold_mw(f_ghz: float, d_cm: float) -> float:
    """Return P_th under 47 CFR 1.1307(b)(3)(i)(B)."""
    if not (0.3 <= f_ghz <= 6 and 0.5 <= d_cm <= 40):
        raise ValueError("P_th is valid only for 0.3–6 GHz and 0.5–40 cm")
    # 47 CFR 1.1307(b)(3)(i)(B), P_th formula and ERP_20cm values.
    erp20 = 2040 * f_ghz if f_ghz < 1.5 else 3060
    if d_cm > 20:
        return erp20
    exponent = -math.log10(60 / (erp20 * math.sqrt(f_ghz)))
    return erp20 * (d_cm / 20) ** exponent


def erp_threshold_w(f_mhz: float, r_m: float) -> float:
    """Return Table 1 ERP threshold in 1.1307(b)(3)(i)(C)."""
    if not 0.3 <= f_mhz <= 100_000:
        raise ValueError("FCC ERP table applies from 0.3 to 100000 MHz")
    if r_m < wavelength_m(f_mhz) / (2 * math.pi):
        raise ValueError("R must be at least lambda/(2*pi)")
    # 47 CFR 1.1307(b)(3)(i)(C), Table 1 threshold-ERP rows.
    if f_mhz <= 1.34:
        return 1920 * r_m**2
    if f_mhz <= 30:
        return 3450 * r_m**2 / f_mhz**2
    if f_mhz <= 300:
        return 3.83 * r_m**2
    if f_mhz <= 1500:
        return 0.0128 * r_m**2 * f_mhz
    return 19.2 * r_m**2


def single_source_exemption(f_mhz: float, power_mw: float, gain_dbi: float, distance_cm: float,
                            tune_up_db: float = 0, duty_cycle: float = 1) -> Result:
    """Test FCC single-source criteria using lab "available maximum" time-averaged power.

    ``tune_up_db`` raises the available power and ``duty_cycle`` time-averages it,
    consistent with 47 CFR 1.1307(b)(2) and (b)(3)(i).
    """
    if power_mw < 0:
        raise ValueError("power must not be negative")
    if not 0 < duty_cycle <= 1:
        raise ValueError("duty_cycle must be greater than 0 and no more than 1")
    # dB-to-linear conversion; 47 CFR 1.1307(b)(2) defines available maximum time-averaged power.
    power_mw = power_mw * 10 ** (tune_up_db / 10) * duty_cycle
    citation = "47 CFR 1.1307(b)(3)(i)"
    if power_mw <= 1:
        return Result(True, "1 mW", 1.0, power_mw, citation + "(A)", power_mw, "mW",
                      "available maximum time-averaged power")
    erp_mw = erp_from_power_mw(power_mw, gain_dbi)
    candidates: list[Result] = []
    if 300 <= f_mhz <= 6000 and 0.5 <= distance_cm <= 40:
        # (B): compare the greater of available power and ERP with P_th.
        threshold = sar_exemption_threshold_mw(f_mhz / 1000, distance_cm)
        compared = max(power_mw, erp_mw)
        ratio = compared / threshold
        candidates.append(Result(ratio <= 1, "P_th", threshold, ratio, citation + "(B)", compared, "mW",
                                 "greater of available maximum time-averaged power and ERP"))
    try:
        threshold_w = erp_threshold_w(f_mhz, distance_cm / 100)
    except ValueError:
        pass  # (C) needs R >= lambda/(2*pi) and 0.3-100000 MHz
    else:
        ratio = (erp_mw / 1000) / threshold_w
        candidates.append(Result(ratio <= 1, "ERP table", threshold_w, ratio, citation + "(C), Table 1",
                                 erp_mw / 1000, "W", "time-averaged ERP"))
    if not candidates:
        return Result(False, "none", None, None, citation, power_mw, "mW",
                      "no exemption test applies at this frequency and distance")
    # The criteria are alternatives ("Or"): report the one that passes, else the closest one.
    return min(candidates, key=lambda r: r.margin_ratio)


def multi_source_sum(pth: Sequence[tuple[float, float]] = (), erp: Sequence[tuple[float, float]] = (),
                     evaluated: Sequence[tuple[float, float]] = ()) -> float:
    """Return the 1.1307(b)(3)(ii)(B) fractional exemption sum."""
    return (sum(value / threshold for value, threshold in pth) +
            sum(value / threshold for value, threshold in erp) +
            sum(value / limit for value, limit in evaluated))
