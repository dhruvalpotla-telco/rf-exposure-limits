"""Small RF engineering unit conversions."""

import math


def dbm_to_mw(dbm: float) -> float:
    """Convert dBm to mW."""
    return 10 ** (dbm / 10)


def mw_to_dbm(mw: float) -> float:
    """Convert positive mW to dBm."""
    if mw <= 0:
        raise ValueError("power must be positive")
    return 10 * math.log10(mw)


def dbi_to_linear(dbi: float) -> float:
    """Convert antenna gain in dBi to an isotropic linear ratio."""
    return 10 ** (dbi / 10)


def eirp_to_erp_dbm(eirp_dbm: float) -> float:
    """Convert EIRP dBm to ERP dBm (ERP is 2.15 dB below EIRP)."""
    return eirp_dbm - 2.15


def erp_from_power_mw(power_mw: float, gain_dbi: float) -> float:
    """Return ERP in mW from conducted power and antenna gain in dBi."""
    if power_mw < 0:
        raise ValueError("power must not be negative")
    return power_mw * dbi_to_linear(gain_dbi - 2.15)


def wavelength_m(f_mhz: float) -> float:
    """Return free-space wavelength in metres; c is exactly 299792458 m/s."""
    if f_mhz <= 0:
        raise ValueError("frequency must be positive")
    return 299.792458 / f_mhz
