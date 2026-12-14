# rf-exposure-limits

RF-exposure rules as tested Python code.

It answers a question a device engineer asks early: **does this radio need SAR testing?** It answers under three rule sets, side by side:

- **US:** FCC 47 CFR 1.1307(b)(3) exemptions and 1.1310 MPE limits
- **Canada:** ISED RSS-102 Issue 6 (15 Dec 2023)
- **International:** ICNIRP 2020 guidelines

Every threshold points to its clause and table row.

![General-public limits](figures/limits_vs_frequency.png)

Canada's limit sits below the other two across 10 MHz to 6 GHz. At 2.45 GHz it is 5.4 W/m², against 10 W/m² for the FCC and ICNIRP.

## Use it

```bash
pip install -e ".[test]"

rfx exempt --freq 2450 --power-dbm 13 --gain-dbi 2 --distance-mm 15
```

```
rule set  result         compared   threshold  ratio  clause
FCC       exempt            20 mW     22.2 mW   0.90  47 CFR 1.1307(b)(3)(i)(B)
ISED SAR  NOT exempt      31.6 mW       16 mW   1.98  RSS-102 Issue 6 (2023), section 6.3, Table 11
```

The same Wi-Fi radio, 15 mm from the body, is exempt in the US and needs SAR evaluation in Canada.

The two rules even compare different quantities. The FCC test uses the greater of conducted power and ERP (20 mW here). Canada's "output power" is the greater of conducted power and EIRP (31.6 mW with a 2 dBi antenna), RSS-102 section 3.1.

The exit code is 0 only if every rule set says exempt.

Options:

- `--tune-up-db`: the upper tune-up tolerance. Labs test at the maximum power including tune-up; RSS-102 says so in words.
- `--duty-cycle`: for time-averaged power. Both rule sets compare time-averaged power (FCC 1.1307(b)(3); RSS-102 section 3.1 and 6.6).

Past 20 cm the Canadian check switches from the SAR table (6.3) to the field-exposure exemption (6.6):

```bash
rfx exempt --freq 1900 --power-dbm 24 --gain-dbi 3 --distance-mm 300 --duty-cycle 0.125
rfx limits 900        # power-density limits of the three rule sets
```

## The two exemption rules are built differently

![SAR exemption vs distance](figures/sar_exemption_vs_distance.png)

- The **FCC** uses a formula, P_th, valid from 0.3 to 6 GHz and 0.5 to 40 cm.
- **Canada** uses a measured table (Table 11) of 7 frequencies by 10 distances, interpolated.

At 835 MHz and 5 mm, Canada allows 21 mW and the FCC 9.2 mW. At 2450 MHz and 15 mm, it flips: the FCC allows 22 mW and Canada 16 mW.

## Library

```python
from rfexposure import fcc, ised, icnirp
from rfexposure.device import exemption_report

fcc.sar_exemption_threshold_mw(2.45, 0.5)   # 2.74 mW, 1.1307(b)(3)(i)(B)
fcc.erp_threshold_w(1900, 0.2)              # 0.768 W, Table 1 to 1.1307(b)(3)(i)(C)
fcc.mpe_limit(850).s_mw_cm2                 # 0.567 mW/cm², Table 1 to 1.1310(e)(1)
ised.sar_exemption_mw(2000, 5)              # 5.45 mW, Table 11, interpolated
ised.reference_level(2450).s_w_m2           # 5.42 W/m², Table 7
icnirp.reference_level(900).s_w_m2          # 4.5 W/m², Table 5
fcc.multi_source_sum(pth=[(10, 20)], erp=[(0.2, 0.768)])   # 1.1307(b)(3)(ii)(B)
```

## Sources

| Rule set | Text used |
|---|---|
| FCC | 47 CFR 1.1307 and 1.1310 from eCFR, 1 Dec 2026. The P_th formula and the multi-source sum are images in eCFR; they were read from the official CFR PDF on govinfo.gov. |
| ISED | RSS-102 Issue 6, Tables 7, 8 and 11, sections 6.3 and 6.6. |
| ICNIRP | ICNIRP 2020, Health Physics 118(5): 483–524, Table 5. |

Choices the rule text leaves open are written in the docstrings:

- A frequency exactly on an FCC or ISED range boundary belongs to the lower row. ICNIRP writes its ranges with ">", and the code follows that exactly.
- RSS-102 Table 11's last column, "> 50 mm", is used for 50 mm and above, up to the section's 20 cm limit.

## Checks

`make test` runs 62 tests. Each names the clause it checks: every table row, both sides of each boundary, interpolation in both RSS-102 modes, tune-up, duty cycle, and the errors outside each rule's range.

`make figures` rebuilds both figures.

## Limits of this tool

- It applies the routine-evaluation exemptions and reference levels. It does not compute SAR, and it is not a substitute for an RF exposure evaluation or a test lab.
- FCC KDB guidance (e.g. KDB 447498) is not encoded; only the rule text is.
- Rules change. Check the current text before relying on a value.

MIT License.
