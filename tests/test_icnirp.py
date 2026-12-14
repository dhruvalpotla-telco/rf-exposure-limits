import pytest

from rfexposure.icnirp import reference_level


@pytest.mark.parametrize("f,pop,s", [(1,"general",None), (100,"general",2), (900,"general",4.5), (2450,"general",10), (1,"occupational",None), (100,"occupational",10), (900,"occupational",22.5), (2450,"occupational",50)])
def test_table_5_rows(f, pop, s):
    # ICNIRP 2020 Table 5, every row at an interior frequency.
    assert reference_level(f, pop).s_w_m2 == pytest.approx(s) if s is not None else reference_level(f, pop).s_w_m2 is None


def test_strict_greater_than_band_edges():
    # Table 5 prints >30, >400 and >2 GHz; exact boundaries stay in preceding row.
    assert reference_level(30).s_w_m2 is None
    assert reference_level(400).s_w_m2 == 2
    assert reference_level(2000).s_w_m2 == 10


def test_icnirp_errors():
    with pytest.raises(ValueError): reference_level(.09)
    with pytest.raises(ValueError): reference_level(300001)
