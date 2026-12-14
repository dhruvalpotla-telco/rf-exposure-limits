"""Command-line interface for common limit and exemption checks."""

import argparse
from .compare import compare
from .device import exemption_report


def _limits(args: argparse.Namespace) -> int:
    print("rule set  power density (W/m2)")
    for row in compare(args.frequency):
        value = "N/A" if row.s_w_m2 is None else f"{row.s_w_m2:.6g}"
        print(f"{row.rule_set:<9} {value}")
    return 0


def _fmt(value: float, unit: str) -> str:
    if value != value:  # NaN: no threshold applies
        return "-"
    return f"{value:,.0f} {unit}" if abs(value) >= 100 else f"{value:.3g} {unit}"


def _exempt(args: argparse.Namespace) -> int:
    rows = exemption_report(args.freq, args.power_dbm, args.gain_dbi, args.distance_mm,
                            args.tune_up_db, args.duty_cycle)
    print(f"{'rule set':<9} {'result':<11} {'compared':>11} {'threshold':>11} {'ratio':>6}  clause")
    for row in rows:
        ratio = "-" if row.ratio != row.ratio else f"{row.ratio:.2f}"
        print(f"{row.rule_set:<9} {'exempt' if row.exempt else 'NOT exempt':<11} "
              f"{_fmt(row.power, row.power_unit):>11} {_fmt(row.threshold, row.threshold_unit):>11} {ratio:>6}  {row.clause}")
    for row in rows:
        print(f"  {row.rule_set}: compared = {row.power_description}")
    return 0 if all(r.exempt for r in rows) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rfx")
    sub = parser.add_subparsers(required=True)
    limits = sub.add_parser("limits", help="show general-public limits")
    limits.add_argument("frequency", type=float)
    limits.set_defaults(func=_limits)
    exempt = sub.add_parser("exempt", help="check routine-evaluation exemptions")
    exempt.add_argument("--freq", required=True, type=float)
    exempt.add_argument("--power-dbm", required=True, type=float)
    exempt.add_argument("--gain-dbi", required=True, type=float)
    exempt.add_argument("--distance-mm", required=True, type=float)
    exempt.add_argument("--tune-up-db", default=0, type=float)
    exempt.add_argument("--duty-cycle", default=1, type=float)
    exempt.set_defaults(func=_exempt)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
