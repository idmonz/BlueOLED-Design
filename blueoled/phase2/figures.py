"""Plot molecular-level failures, replacement oracles, and predictive recovery."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .common import capture, run_option


def main():
    args = run_option(__doc__).parse_args()
    run,_ = capture(args.run)
    failures = pd.read_csv(run/"candidate_failure_taxonomy.csv")
    oracle = pd.read_csv(run/"candidate_oracle_ablation.csv")
    pred = pd.read_csv(run/"model_candidate_recovery.csv")
    rates = ["gap","s1","f1"]
    missed = [int((~failures[f"{field}_pass_lf"]).sum()) for field in rates]
    selected = oracle.loc[oracle["scope"].eq("all")].set_index("perfect_reference_replacement")
    bar_order = ["gap","s1","f1","gap+s1","gap+f1","s1+f1","gap+s1+f1"]
    keys = ["raw_td_dft","ols","ols","nested_mae_selection","rf_morgan"]
    modes = ["direct","direct","derived_s1_minus_t1","direct","derived_s1_minus_t1"]
    values, false = [],[]
    for key,mode in zip(keys,modes):
        row = pred.loc[pred["model"].eq(key)&pred["gap_mode"].eq(mode)].iloc[0]
        values.append(row["tp"])
        false.append(row["fp"])
    fig, (a,b,c) = plt.subplots(1,3,figsize=(13.2,4.7),layout="constrained")
    fig.suptitle("Where three-property recovery fails",fontweight="bold",fontsize=16)
    bars = a.bar(["Gap","S1","f1"],missed,color=["#548599","#477b87","#183a58"],width=.64)
    a.bar_label(bars,padding=3)
    a.set(title="A   TD-DFT criterion failures",ylabel="Failed among 23 reference candidates",ylim=(0,25))
    bars = b.barh(bar_order,selected.loc[bar_order,"tp"],color="#4a7680")
    b.bar_label(bars,padding=3)
    b.invert_yaxis()
    b.set(title="B   Perfect replacement (oracle)",xlabel="Recovered among 23",xlim=(0,25))
    names = ["Raw TD-DFT","OLS, direct gap","OLS, derived gap","Nested MAE, direct","Morgan RF, derived"]
    bars = c.barh(names,values,color="#37607a",label="True positives")
    bars2 = c.barh(names,false,left=values,color="#a9bec7",label="False positives")
    c.bar_label(bars,labels=[str(int(x)) if x else "" for x in values],label_type="center",color="white")
    c.bar_label(bars2,labels=[str(int(x)) if x else "" for x in false],label_type="center")
    c.invert_yaxis()
    c.set(title="C   Development CV calls",xlabel="Predicted positive (21 reference positives)",xlim=(0,110))
    c.legend(loc="lower right",fontsize=8,frameon=False)
    for ax in (a,b,c):
        ax.spines[["right","top"]].set_visible(False)
        ax.set_axisbelow(True)
    a.grid(axis="y",alpha=.22)
    b.grid(axis="x",alpha=.22)
    c.grid(axis="x",alpha=.22)
    fig.savefig(run/"phase2_candidate_recovery.png",dpi=180)


if __name__ == "__main__":
    main()
