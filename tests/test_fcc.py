import pytest

from rfexposure.fcc import erp_threshold_w, mpe_limit, multi_source_sum, sar_exemption_threshold_mw, single_source_exemption


@pytest.mark.parametrize("f,pop,s", [(1,"occupational",100), (10,"occupational",9), (100,"occupational",1), (900,"occupational",3), (2000,"occupational",5), (1,"general",100), (10,"general",1.8), (100,"general",.2), (900,"general",.6), (2000,"general",1)])
def test_mpe_table_rows(f, pop, s):
    # 47 CFR 1.1310(e)(1), Table 1, every row at an interior frequency.
    result = mpe_limit(f, pop)
    assert result.s_mw_cm2 == pytest.approx(s)
    assert result.s_w_m2 == pytest.approx(s * 10)


def test_mpe_boundaries_use_lower_row():
    # Documented package convention for FCC Table 1 ranges.
    assert mpe_limit(30, "general").s_mw_cm2 == pytest.approx(.2)
    assert mpe_limit(1500, "general").s_mw_cm2 == pytest.approx(1)


def test_pth_vectors_and_plateau():
    # 47 CFR 1.1307(b)(3)(i)(B) supplied formula.
    assert sar_exemption_threshold_mw(2.45, .5) == pytest.approx(2.74, rel=.02)
    assert sar_exemption_threshold_mw(.835, .5) == pytest.approx(9.3, rel=.02)
    assert sar_exemption_threshold_mw(2.45, 20) == 3060
    assert sar_exemption_threshold_mw(2.45, 40) == 3060


def test_erp_table_vector():
    # 47 CFR 1.1307(b)(3)(i)(C), Table 1: 19.2 * 0.2².
    assert erp_threshold_w(1900, .2) == pytest.approx(.768)


def test_single_and_multi_source():
    assert single_source_exemption(2450, 1, 20, .1).test == "1 mW"
    item = single_source_exemption(2450, 2, 0, 5)
    assert item.exempt and item.test == "P_th"
    # 47 CFR 1.1307(b)(3)(ii)(B).
    assert multi_source_sum([(1, 2)], [(2, 4)], [(3, 6)]) == pytest.approx(1.5)


@pytest.mark.parametrize("func,args", [(sar_exemption_threshold_mw,(7,.5)), (erp_threshold_w,(1900,.001)), (mpe_limit,(.2,))])
def test_fcc_range_errors(func, args):
    with pytest.raises(ValueError): func(*args)
