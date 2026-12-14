import pytest

from rfexposure.device import exemption_report


def test_tune_up_is_added_to_ised_sar_power():
    # RSS-102 Issue 6 section 6.3: output power is adjusted for tune-up tolerance.
    ised = exemption_report(2450, 0, 0, 5, tune_up_db=10)[1]
    assert ised.rule_set == "ISED SAR"
    assert ised.power == pytest.approx(10)
    assert not ised.exempt


def test_duty_cycle_can_make_fcc_case_exempt():
    # 47 CFR 1.1307(b)(3)(i): available maximum time-averaged power.
    without_duty = exemption_report(2450, 30, 0, 50)[0]
    with_duty = exemption_report(2450, 30, 0, 50, duty_cycle=0.1)[0]
    assert not without_duty.exempt
    assert with_duty.exempt


def test_ised_sar_and_frl_both_use_time_averaged_power():
    # RSS-102 3.1: "output power" is source-based and time-averaged; 6.6 says time-averaged maximum EIRP.
    sar = exemption_report(2450, 0, 0, 5, duty_cycle=0.1)[1]
    frl = exemption_report(2450, 30, 0, 201, duty_cycle=0.1)[1]
    assert sar.power == pytest.approx(0.1)
    assert frl.rule_set == "ISED FRL"
    assert frl.power == pytest.approx(0.1)


def test_ised_sar_uses_eirp_when_antenna_gain_is_positive():
    # RSS-102 3.1: output power = larger of conducted power and EIRP. 13 dBm + 2 dBi = 15 dBm EIRP = 31.6 mW.
    # Against Table 11 at 2450 MHz / 15 mm (16 mW) the ratio is 1.98, not 1.25 (conducted only would understate it).
    sar = exemption_report(2450, 13, 2, 15)[1]
    assert sar.power == pytest.approx(10 ** 1.5)
    assert sar.ratio == pytest.approx(10 ** 1.5 / 16)
    assert not sar.exempt


def test_ised_sar_uses_conducted_power_when_gain_is_negative():
    # Larger of conducted power and EIRP: with -3 dBi the conducted 20 mW is larger.
    sar = exemption_report(2450, 13, -3, 15)[1]
    assert sar.power == pytest.approx(10 ** 1.3)


@pytest.mark.parametrize("duty_cycle", [0, 1.1])
def test_duty_cycle_range(duty_cycle):
    with pytest.raises(ValueError):
        exemption_report(2450, 0, 0, 5, duty_cycle=duty_cycle)
