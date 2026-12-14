from rfexposure.cli import main


def test_limits_cli(capsys):
    assert main(["limits", "2450"]) == 0
    output = capsys.readouterr().out
    assert "FCC" in output and "ISED" in output and "ICNIRP" in output


def test_exempt_cli_all_exempt_exits_0(capsys):
    # 0 dBm +1 dB tune-up at 50 % duty: 0.63 mW time-averaged -> 1 mW rule, 1.1307(b)(3)(i)(A).
    # ISED Table 11 compares 1.26 mW (tune-up only) with 3 mW at 2450 MHz / 5 mm.
    assert main(["exempt", "--freq", "2450", "--power-dbm", "0", "--gain-dbi", "2", "--distance-mm", "5",
                 "--tune-up-db", "1", "--duty-cycle", "0.5"]) == 0
    out = capsys.readouterr().out
    assert "FCC       exempt" in out and "1.1307(b)(3)(i)(A)" in out and "ISED SAR  exempt" in out


def test_exempt_cli_reports_failed_threshold_and_exits_1(capsys):
    # 13 dBm at 2450 MHz / 5 mm: FCC P_th is 2.74 mW (1.1307(b)(3)(i)(B)); ISED Table 11 is 3 mW.
    assert main(["exempt", "--freq", "2450", "--power-dbm", "13", "--gain-dbi", "2", "--distance-mm", "5"]) == 1
    out = capsys.readouterr().out
    assert "NOT exempt" in out and "2.74 mW" in out and "3 mW" in out and "nan" not in out
