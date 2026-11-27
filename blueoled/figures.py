"""Generate a static figure directly from recorded baseline and screening outputs."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    results = Path("results")
    models = pd.read_csv(results / "model_metrics.csv")
    predictions = pd.read_csv(results / "locked_predictions.csv")
    recovery = pd.read_csv(results / "candidate_recovery.csv")
    gap = recovery.loc[recovery["analysis"].eq("gap_only")]
    hybrid = recovery.loc[recovery["analysis"].eq("hybrid_lf_s1_f1")]
    colors = ["#415368", "#437884", "#1e5b9e"]
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "semibold", "axes.labelcolor": "#152436",
                         "text.color": "#152436", "axes.edgecolor": "#a8b3bd"})
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.6), layout="constrained")
    fig.suptitle("Scaffold-held-out gap calibration and candidate recovery", fontsize=17, fontweight="semibold")
    a, b, c, d = axes.ravel()

    a.scatter(predictions["lf_gap"], predictions["hf_gap"], s=16, alpha=.37, color="#31688e", linewidths=0)
    low = float(predictions[["lf_gap", "hf_gap"]].min().min())
    high = float(predictions[["lf_gap", "hf_gap"]].max().max())
    x = np.linspace(low, high, 50)
    a.plot(x, x, linestyle="--", color="#74818e", linewidth=1, label="Raw TD-DFT (identity)")
    m2 = models.loc[models["model"].eq("M2")].iloc[0]
    a.plot(x, m2["slope"]*x+m2["intercept_ev"], color="#b74332", linewidth=1.7, label="M2 fit on development set")
    a.set(xlabel="TD-DFT signed gap (eV)", ylabel="SC-NEVPT2 signed gap (eV)",
          title=f"A  Paired gaps in the locked evaluation set (n={len(predictions)})")
    a.legend(loc="upper left", frameon=False, fontsize=9)

    bars = b.bar(models["model"], models["mae_ev"], color=colors, width=.56)
    b.bar_label(bars, labels=[f"{v:.3f}" for v in models["mae_ev"]], padding=5)
    b.set_ylim(0, models["mae_ev"].max()*1.22)
    b.set(ylabel="Mean absolute error (eV)", title="B  Error versus the computational reference")

    bars = c.bar(gap["model"], gap["recall"]*100, color=colors, width=.56)
    c.bar_label(bars, labels=[f"{tp}/{ref}" for tp,ref in zip(gap["tp"],gap["reference_positives"])], padding=5)
    c.set_ylim(0, 100)
    c.set(ylabel="Recall (%)", title="C  Recovery using the gap criterion")

    bars = d.bar(hybrid["model"], hybrid["recall"]*100, color=colors, width=.56)
    d.bar_label(bars, labels=[f"{tp}/{ref}" for tp,ref in zip(hybrid["tp"],hybrid["reference_positives"])], padding=7)
    d.set_ylim(0, 100)
    d.set(ylabel="Recall (%)", title="D  Recovery using all three criteria")
    d.text(.5,.33,"Each model uses the original TD-DFT S₁ and f₁.\nThe reference contains two positives.",
           ha="center", va="center", transform=d.transAxes, fontsize=10)
    for ax in (b, c, d):
        ax.yaxis.grid(True, alpha=.24)
        ax.set_axisbelow(True)
    destination = results / "figures"
    destination.mkdir(exist_ok=True)
    fig.savefig(destination / "scaffold_calibration.png", dpi=185)


if __name__ == "__main__":
    main()
