import pytest

from rfexposure.ised import frl_exemption_eirp_w, reference_level, sar_exemption_mw


@pytest.mark.parametrize("f,env,s", [(15,"uncontrolled",2), (30,"uncontrolled",8.944/30**.5), (100,"uncontrolled",1.291), (1000,"uncontrolled",.02619*1000**.6834), (10000,"uncontrolled",10), (50000,"uncontrolled",10), (200000,"uncontrolled",6.67e-5*200000), (15,"controlled",10), (30,"controlled",44.72/30**.5), (75,"controlled",6.455), (1000,"controlled",.6455*1000**.5), (10000,"controlled",50), (50000,"controlled",50), (200000,"controlled",3.33e-4*200000)])
def test_reference_table_rows(f, env, s):
    # RSS-102 Issue 6 section 5.3.2, Tables 7 and 8, every row.
    assert reference_level(f, env).s_w_m2 == pytest.approx(s)


def test_reference_period_and_boundary():
    assert reference_level(15000).avg_minutes == 6
    assert reference_level(15001).avg_minutes == pytest.approx(616000 / 15001**1.2)
    assert reference_level(48).s_w_m2 == pytest.approx(8.944 / 48**.5)


def test_sar_exact_and_interpolated_cells():
    # RSS-102 section 6.3, Table 11.
    assert sar_exemption_mw(2000, 5) == pytest.approx(5.4545, rel=.001)
    assert sar_exemption_mw(2450, 5) == 3
    assert sar_exemption_mw(835, 10) == 32
    # Section 6.3 requires frequency interpolation and permits distance interpolation.
    assert sar_exemption_mw(2000, 7) == pytest.approx(5.4545 + .4 * (9.4545 - 5.4545), rel=.001)
    assert sar_exemption_mw(2000, 7, interpolate_distance=False) == pytest.approx(5.4545, rel=.001)


@pytest.mark.parametrize("distance, expected", [(10, 7), (20, 32), (45, 209)])
def test_sar_exact_distance_grid_uses_that_column_in_both_modes(distance, expected):
    # RSS-102 Issue 6 section 6.3: exact Table 11 distances are their own column.
    assert sar_exemption_mw(2450, distance) == expected
    assert sar_exemption_mw(2450, distance, interpolate_distance=False) == expected


def test_sar_seven_mm_modes():
    # RSS-102 Issue 6 section 6.3 permits interpolation or the smaller-distance value.
    assert sar_exemption_mw(2450, 7) == pytest.approx(4.6)
    assert sar_exemption_mw(2450, 7, interpolate_distance=False) == 3


def test_sar_caps_and_factors():
    assert sar_exemption_mw(2450, 1) == 3
    assert sar_exemption_mw(2450, 60) == 245
    assert sar_exemption_mw(2450, 5, limb=True, controlled=True) == 3 * 2.5 * 5


def test_frl_vector_and_errors():
    # RSS-102 Issue 6 section 6.6.
    assert frl_exemption_eirp_w(2450) == pytest.approx(1.31e-2 * 2450**.6834)
    with pytest.raises(ValueError): sar_exemption_mw(5801, 5)
    with pytest.raises(ValueError): sar_exemption_mw(2450, 201)
    with pytest.raises(ValueError): reference_level(9)
