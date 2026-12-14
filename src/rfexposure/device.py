"""Device-level routine-evaluation exemption reports."""

from dataclasses import dataclass

from .fcc import single_source_exemption
from .ised import frl_exemption_eirp_w, sar_exemption_mw
from .units import dbi_to_linear, dbm_to_mw


@dataclass(frozen=True)
class ExemptionReport:
    """One rule-set exemption comparison for a device."""

    rule_set: str
    exempt: bool
    power: float
    power_unit: str
    power_description: str
    threshold: float
    threshold_unit: str
    ratio: float
    clause: str


def _validate_duty_cycle(duty_cycle: float) -> None:
    if not 0 < duty_cycle <= 1:
        raise ValueError("duty_cycle must be greater than 0 and no more than 1")


def exemption_report(f_mhz: float, power_dbm: float, gain_dbi: float, distance_mm: float,
                     tune_up_db: float = 0, duty_cycle: float = 1) -> list[ExemptionReport]:
    """Compare a device with FCC and applicable RSS-102 routine-evaluation exemptions.

    FCC compares available maximum time-averaged power (and ERP for P_th): power
    after tune-up tolerance and duty-cycle averaging. RSS-102 Table 11 compares
    "output power", which section 3.1 defines as the larger of conducted power and
    EIRP, source-based and time-averaged; 6.3 adds tune-up tolerance. Section 6.6
    uses source-based, time-averaged maximum EIRP with tune-up tolerance.
    """
    _validate_duty_cycle(duty_cycle)
    if distance_mm < 0:
        raise ValueError("distance_mm must not be negative")
    conducted_mw = dbm_to_mw(power_dbm)
    # dB-to-linear conversion; RSS-102 Issue 6, sections 6.3 and 6.6 require tune-up adjustment.
    tune_up_factor = 10 ** (tune_up_db / 10)
    tuned_mw = conducted_mw * tune_up_factor
    averaged_mw = tuned_mw * duty_cycle

    fcc = single_source_exemption(
        f_mhz, conducted_mw, gain_dbi, distance_mm / 10, tune_up_db, duty_cycle
    )
    reports = [ExemptionReport("FCC", fcc.exempt, fcc.compared, fcc.unit, fcc.compared_as,
                               fcc.threshold if fcc.threshold is not None else float("nan"),
                               fcc.unit,
                               fcc.margin_ratio if fcc.margin_ratio is not None else float("nan"),
                               fcc.citation)]

    # RSS-102 Issue 6 (2023), section 6.3 limits Table 11 to separation at or below 20 cm.
    # Section 3.1 defines "output power" as "the larger of the maximum conducted power or equivalent isotropic
    # radiated power (EIRP), source-based and time-averaged"; 6.3 adds the tune-up tolerance.
    if distance_mm <= 200:
        threshold = sar_exemption_mw(f_mhz, distance_mm)
        output_mw = max(averaged_mw, averaged_mw * dbi_to_linear(gain_dbi))
        ratio = output_mw / threshold
        reports.append(ExemptionReport(
            "ISED SAR", ratio <= 1, output_mw, "mW",
            "output power: larger of conducted power and EIRP, time-averaged, with tune-up (RSS-102 3.1)",
            threshold, "mW", ratio, "RSS-102 Issue 6 (2023), section 6.3, Table 11",
        ))
    else:
        threshold = frl_exemption_eirp_w(f_mhz)
        eirp_w = averaged_mw * dbi_to_linear(gain_dbi) / 1000
        ratio = eirp_w / threshold
        reports.append(ExemptionReport(
            "ISED FRL", ratio <= 1, eirp_w, "W",
            "source-based, time-averaged maximum EIRP adjusted for tune-up tolerance",
            threshold, "W", ratio, "RSS-102 Issue 6 (2023), section 6.6",
        ))
    return reports
