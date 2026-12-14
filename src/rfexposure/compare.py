"""Side-by-side general-public power-density limits."""

from dataclasses import dataclass

from . import fcc, icnirp, ised


@dataclass(frozen=True)
class Comparison:
    """One rule-set power-density result, expressed in W/m²."""
    rule_set: str
    s_w_m2: float | None
    source: str


def compare(f_mhz: float) -> list[Comparison]:
    """Compare general-public/uncontrolled whole-body reference levels."""
    results: list[Comparison] = []
    for name, function in (("FCC", lambda: fcc.mpe_limit(f_mhz, "general")),
                           ("ISED", lambda: ised.reference_level(f_mhz, "uncontrolled")),
                           ("ICNIRP", lambda: icnirp.reference_level(f_mhz, "general"))):
        try:
            item = function()
        except ValueError:
            results.append(Comparison(name, None, "outside table range"))
        else:
            # FCC exposes both representations; its SI field is already converted.
            results.append(Comparison(name, item.s_w_m2, item.source))
    return results
