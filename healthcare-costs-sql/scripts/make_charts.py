"""Build the project charts from results/*.csv. Usage: python make_charts.py"""
import pathlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = pathlib.Path(__file__).resolve().parents[1]
R = lambda n: pd.read_csv(root / "results" / f"{n}.csv")
NAVY, COPPER, INK, MUTED, GRID = "#1b365d", "#9a3412", "#18181b", "#52525b", "#e5e2dc"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})

def finish(fig, ax, title, subtitle, name, source=True):
    h = fig.get_size_inches()[1]
    fig.text(0.01, 1 - 0.28 / h, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.01, 1 - 0.62 / h, subtitle, fontsize=10.5, color=MUTED, va="top")
    if source:
        fig.text(0.01, 0.01, "Source: Synthea synthetic patient records (1,142 patients, seed 42), 2017 to Dec 2026. Analysis: SQL in SQLite.",
                 fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1 - 0.85 / fig.get_size_inches()[1]))
    fig.savefig(root / "charts" / f"{name}.png", dpi=160)
    plt.close(fig)

# 1. Coverage gap
d = R("q11_coverage_gap")
fig, ax = plt.subplots(figsize=(8, 3.6))
labels = ["Visits and procedures", "Prescriptions"]
bars = ax.barh(labels, d.pct_covered, color=[NAVY, COPPER], height=0.5)
for b, v in zip(bars, d.pct_covered):
    ax.text(v + 1, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontweight="bold")
ax.set_xlim(0, 100); ax.invert_yaxis(); ax.set_xlabel("Share of the bill paid by the insurer")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
finish(fig, ax, "Insurers pay 72% of visit costs but only 14% of drug costs",
       "Share of billed cost covered by the payer, all payers combined", "01_coverage_gap")

# 2. Medication coverage by payer
d = R("q12_med_coverage_by_payer").sort_values("pct_covered")
fig, ax = plt.subplots(figsize=(8, 4.6))
cols = [COPPER if v < 10 else NAVY for v in d.pct_covered]
bars = ax.barh(d.payer_name, d.pct_covered, color=cols, height=0.6)
for b, v in zip(bars, d.pct_covered):
    ax.text(v + 0.4, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=10)
ax.set_xlabel("Share of prescription cost paid by the payer"); ax.set_xlim(0, 30)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
finish(fig, ax, "Four commercial insurers cover under 10% of drug costs",
       "Prescription cost covered by payer, insured patients only (copper = under 10%)", "02_med_coverage_by_payer")

# 3. Cost concentration
d = R("q06_cost_concentration")
share_pat = [5, 15, 30, 50]
fig, ax = plt.subplots(figsize=(8, 4))
x = range(len(d))
ax.bar([i - 0.2 for i in x], share_pat, width=0.38, color=GRID, label="Share of patients")
ax.bar([i + 0.2 for i in x], d.pct_of_cost, width=0.38, color=NAVY, label="Share of total cost")
for i, (p, c) in enumerate(zip(share_pat, d.pct_of_cost)):
    ax.text(i - 0.2, p + 1, f"{p}%", ha="center", fontsize=9.5, color=MUTED)
    ax.text(i + 0.2, c + 1, f"{c:.0f}%", ha="center", fontsize=9.5, fontweight="bold")
ax.set_xticks(list(x)); ax.set_xticklabels(d.patient_group); ax.set_ylim(0, 60)
ax.set_ylabel("Percent"); ax.legend(frameon=False, loc="upper left")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
finish(fig, ax, "The costliest 20% of patients account for 61% of spend",
       "Patients ranked by 10-year cost (visits plus prescriptions)", "03_cost_concentration")

# 4. Cost by care setting
d = R("q02_cost_by_setting").head(6).sort_values("avg_cost")
names = {"ambulatory": "Ambulatory", "wellness": "Wellness", "outpatient": "Outpatient", "emergency": "Emergency",
         "inpatient": "Inpatient", "snf": "Skilled nursing"}
fig, ax = plt.subplots(figsize=(8, 4.2))
bars = ax.barh([names[c] for c in d.encounterclass], d.avg_cost, color=NAVY, height=0.6)
for b, v in zip(bars, d.avg_cost):
    ax.text(v + 150, b.get_y() + b.get_height() / 2, f"${v:,.0f}", va="center", fontsize=10)
ax.set_xlabel("Average cost per encounter (USD)"); ax.set_xlim(0, 18500)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
finish(fig, ax, "Hospital and nursing-facility stays average \\$10k to \\$16k each",
       "Average billed cost per encounter, six largest care settings by total cost", "04_avg_cost_by_setting")
print("charts done")
