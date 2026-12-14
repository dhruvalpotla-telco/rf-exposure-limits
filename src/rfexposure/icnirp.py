"""ICNIRP 2020 whole-body Table 5 reference levels."""

from typing import Literal

from .fcc import Limit


def reference_level(f_mhz: float, population: Literal["general", "occupational"] = "general") -> Limit:
    """Return Table 5 whole-body levels.

    Table 5 notes 4–6 specify the quantities usable for compliance by
    frequency and near-/far-field zone; above 2 GHz only S applies.
    """
    if not .1 <= f_mhz <= 300_000:
        raise ValueError("ICNIRP Table 5 applies from 0.1 to 300000 MHz")
    if population not in ("general", "occupational"):
        raise ValueError("population must be 'general' or 'occupational'")
    occupational = population == "occupational"
    # ICNIRP 2020, Table 5 whole-body reference-level rows.
    if f_mhz <= 30:
        e = (660 if occupational else 300) / f_mhz**.7
        h = (4.9 if occupational else 2.2) / f_mhz
        s = None
    elif f_mhz <= 400:  # Table's >30 convention: exactly 30 uses preceding row.
        e, h, s = ((61, .16, 10) if occupational else (27.7, .073, 2))
    elif f_mhz <= 2000:  # exactly 400 belongs to preceding row; exactly 2000 here.
        e = (3 if occupational else 1.375) * f_mhz**.5
        h = (.008 if occupational else .0037) * f_mhz**.5
        s = f_mhz / (40 if occupational else 200)
    else:
        e = h = None
        s = 50 if occupational else 10
    return Limit(e, h, s, None, 30, "ICNIRP 2020, Table 5")
