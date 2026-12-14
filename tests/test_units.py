import math
import pytest

from rfexposure.units import dbi_to_linear, dbm_to_mw, erp_from_power_mw, mw_to_dbm, wavelength_m


def test_power_round_trip():
    assert dbm_to_mw(30) == pytest.approx(1000)
    assert mw_to_dbm(1000) == pytest.approx(30)


def test_gain_erp_and_wavelength():
    assert dbi_to_linear(0) == 1
    assert erp_from_power_mw(100, 2.15) == pytest.approx(100)
    assert wavelength_m(1000) == pytest.approx(.299792458)


def test_invalid_unit_inputs():
    with pytest.raises(ValueError): mw_to_dbm(0)
    with pytest.raises(ValueError): wavelength_m(0)
