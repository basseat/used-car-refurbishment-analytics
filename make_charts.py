import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from pathlib import Path

ROOT = Path(__file__).parent
O = ROOT / "outputs"
C = ROOT / "charts"
C.mkdir(exist_ok=True)
BLUE, ORANGE, GREY, TXT, TXT2 = "#257de0", "#f47230", "#c9c9c9", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TXT,
                     "axes.edgecolor": "#cccccc", "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2})


def clean(ax):
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    ax.tick_params(left=False)


# 1. Late-found damage: days and rework
lf = pd.read_csv(O / "04_late_found_damage.csv").sort_values("late_found_damage")
labels = ["Found at inspection", "Found later"]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
for ax, col, title, fmt in [(axes[0], "avg_days", "Days in production per car", "{:.1f} days"),
                             (axes[1], "rework_rate", "Cars sent back after quality control", "{:.0%}")]:
    vals = lf[col].tolist()
    bars = ax.barh(labels, vals, color=[GREY, ORANGE], height=0.5)
    ax.invert_yaxis()
    for b, v in zip(bars, vals):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, "  " + fmt.format(v), va="center", fontsize=10)
    ax.set_title(title, loc="left", fontsize=11, color=TXT)
    ax.set_xticks([])
    clean(ax)
    ax.set_xlim(0, max(vals) * 1.3)
fig.suptitle("Damage missed at inspection doubles the time a car spends in production",
             x=0.01, ha="left", fontsize=12, fontweight="bold")
fig.text(0.01, -0.02, "Synthetic data, 26,720 cars across 6 centres. 12% of cars had damage found after inspection.",
         fontsize=8.5, color=TXT2)
fig.tight_layout()
fig.savefig(C / "01_late_found_damage.png", dpi=160, bbox_inches="tight")

# 2. Parts wait by centre
st = pd.read_csv(O / "02_stage_breakdown.csv")
pw = st[st.stage == "parts_wait"].sort_values("days_per_car")
fig, ax = plt.subplots(figsize=(7.5, 3.2))
cols = [BLUE if c == "IT-1" else GREY for c in pw.centre_id]
bars = ax.barh(pw.centre_id, pw.days_per_car, color=cols, height=0.55)
for b, v in zip(bars, pw.days_per_car):
    ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  {v:.1f}", va="center")
ax.set_xticks([])
clean(ax)
ax.set_xlim(0, pw.days_per_car.max() * 1.2)
ax.set_title("IT-1 waits about a day longer for parts than every other centre\nParts-wait days per car",
             loc="left", fontsize=11)
fig.tight_layout()
fig.savefig(C / "02_parts_wait_by_centre.png", dpi=160, bbox_inches="tight")

# 3. Scenario impact
wb = load_workbook(O / "refurbishment_scenario_model.xlsx", data_only=True)
s = wb["Scenarios"]
names = ["C. ES-1 rework quality", "B. IT-1 parts lead time", "A. Damage found at inspection"]
vals = [s["B38"].value, s["B37"].value, s["B36"].value]
if any(v is None for v in vals):
    # openpyxl writes formulas without cached results, so a workbook fresh from
    # build_model.py (not yet saved in Excel) has none. Recompute the same
    # formulas from the workbook's Inputs and Scenarios assumptions.
    i = {r: wb["Inputs"][f"B{r}"].value for r in range(5, 19)}
    CARS, LATE, HRS, MARGIN, HOLD, XDAYS, XHRS, XLAB, XPARTS, ITCARS, ITPARTS, ESCARS, ESRW, ESCOST = (
        i[r] for r in range(5, 19))
    avoided = CARS * 52 / 26 * LATE * s["B7"].value
    impact_a = (avoided * (XDAYS * HOLD + XLAB + XPARTS * s["B8"].value)
                + avoided * XHRS / HRS * s["B9"].value * MARGIN)
    impact_b = ITCARS * 52 / 26 * max(ITPARTS - s["B23"].value, 0) * HOLD
    impact_c = ESCARS * 52 / 26 * max(ESRW - s["B29"].value, 0) * ESCOST
    vals = [impact_c, impact_b, impact_a]
fig, ax = plt.subplots(figsize=(7.5, 2.8))
bars = ax.barh(names, vals, color=[GREY, GREY, BLUE], height=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  €{v/1e3:,.0f}k", va="center")
ax.set_xticks([])
clean(ax)
ax.set_xlim(0, max(vals) * 1.22)
ax.set_title("Catching damage at inspection is worth over 10x the next option\nEstimated annual impact, base case",
             loc="left", fontsize=11)
fig.tight_layout()
fig.savefig(C / "03_scenario_impact.png", dpi=160, bbox_inches="tight")
print("charts saved")
