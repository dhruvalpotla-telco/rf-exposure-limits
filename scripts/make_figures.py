"""Generate the two figures described in the project specification."""

from pathlib import Path
import os

# Keep matplotlib's cache in a writable, disposable location for CI/sandboxes.
os.environ.setdefault("MPLCONFIGDIR", "/tmp/rfexposure-matplotlib")
import matplotlib.pyplot as plt
import numpy as np

from rfexposure.compare import compare
from rfexposure.fcc import sar_exemption_threshold_mw
from rfexposure.ised import sar_exemption_mw


OUT = Path(__file__).parents[1] / "figures"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    frequencies = np.logspace(1, 5, 800)
    values = {name: [] for name in ("FCC", "ISED", "ICNIRP")}
    for frequency in frequencies:
        for row in compare(float(frequency)):
            values[row.rule_set].append(np.nan if row.s_w_m2 is None else row.s_w_m2)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for name, data in values.items():
        ax.loglog(frequencies, data, label=name, linewidth=2)
    ax.set(xlabel="Frequency (MHz)", ylabel="Power density limit (W/m²)", xlim=(10, 100000),
           title="General-public exposure limits: FCC vs Canada vs ICNIRP")
    ticks = [1, 2, 5, 10, 20]
    ax.set_yticks(ticks, [str(v) for v in ticks]); ax.minorticks_off()
    ax.set_xticks([10, 100, 1000, 10000, 100000], ["10", "100", "1,000", "10,000", "100,000"])
    ax.grid(True, which="both", alpha=.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "limits_vs_frequency.png", dpi=150); plt.close(fig)

    distance = np.linspace(5, 50, 200)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for frequency, label in ((835, "835 MHz"), (2450, "2450 MHz")):
        fcc = [sar_exemption_threshold_mw(frequency / 1000, d / 10) for d in distance]
        rss = [sar_exemption_mw(frequency, d) for d in distance]
        ax.plot(distance, fcc, label=f"FCC P_th, {label}")
        ax.plot(distance, rss, "--", label=f"RSS-102 Table 11, {label}")
    ax.set(xlabel="Separation distance (mm)", ylabel="Highest power still exempt (mW)",
           title="SAR test exemption: FCC formula vs Canada's table")
    ax.grid(True, alpha=.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "sar_exemption_vs_distance.png", dpi=150); plt.close(fig)


if __name__ == "__main__": main()
