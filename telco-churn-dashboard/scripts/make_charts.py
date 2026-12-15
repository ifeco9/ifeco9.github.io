"""Website charts for the Telco churn project. Usage: python make_charts.py <clean_csv> <out_dir>"""
import sys, pathlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = pd.read_csv(sys.argv[1]); out = pathlib.Path(sys.argv[2])
NAVY, COPPER, INK, MUTED, GRID = "#1b365d", "#9a3412", "#18181b", "#52525b", "#e5e2dc"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
SRC = "Source: IBM Telco Customer Churn sample (fictional company), 7,043 customers. Analysis: Excel formulas, checked in pandas."
def finish(fig, title, sub, name):
    h = fig.get_size_inches()[1]
    fig.text(0.01, 1 - 0.28 / h, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.01, 1 - 0.62 / h, sub, fontsize=10.5, color=MUTED, va="top")
    fig.text(0.01, 0.01, SRC, fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1 - 0.85 / h)); fig.savefig(out / f"{name}.png", dpi=160); plt.close(fig)

# 1 share of customers vs share of churners by contract
g = d.groupby("Contract").agg(n=("ChurnFlag", "size"), c=("ChurnFlag", "sum"))
g["cust"] = g.n / g.n.sum() * 100; g["churn"] = g.c / g.c.sum() * 100
fig, ax = plt.subplots(figsize=(8, 4)); x = range(len(g))
ax.bar([i - 0.2 for i in x], g.cust, 0.38, color=GRID, label="Share of customers")
ax.bar([i + 0.2 for i in x], g.churn, 0.38, color=NAVY, label="Share of churners")
for i, (a, b) in enumerate(zip(g.cust, g.churn)):
    ax.text(i - 0.2, a + 1.5, f"{a:.0f}%", ha="center", fontsize=9.5, color=MUTED)
    ax.text(i + 0.2, b + 1.5, f"{b:.0f}%", ha="center", fontsize=9.5, fontweight="bold")
ax.set_xticks(list(x)); ax.set_xticklabels(g.index); ax.set_ylim(0, 100); ax.set_ylabel("Percent")
ax.legend(frameon=False, loc="upper right"); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
finish(fig, "Month-to-month customers are 55% of the base but 89% of churners",
       "Share of all customers vs share of all churned customers, by contract type", "01_contract_share")

# 2 heatmap contract x tenure
order_b = ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
order_c = ["Month-to-month", "One year", "Two year"]
t = pd.crosstab(d.Contract, d.TenureBand, values=d.ChurnFlag, aggfunc="mean").loc[order_c, order_b] * 100
fig, ax = plt.subplots(figsize=(8, 3.8))
im = ax.imshow(t.values, cmap="Oranges", vmin=0, vmax=55, aspect="auto")
for i in range(t.shape[0]):
    for j in range(t.shape[1]):
        v = t.values[i, j]; ax.text(j, i, f"{v:.1f}%", ha="center", va="center", color="white" if v > 35 else INK, fontsize=11)
ax.set_xticks(range(4)); ax.set_xticklabels(order_b); ax.set_yticks(range(3)); ax.set_yticklabels(order_c)
ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
finish(fig, "New month-to-month customers churn at 51%",
       "Churn rate by contract type and tenure band (darker = higher)", "02_contract_tenure_heatmap")

# 3 payment method
g = d.groupby("PaymentMethod").ChurnFlag.mean().sort_values() * 100
fig, ax = plt.subplots(figsize=(8, 3.6))
b = ax.barh(g.index, g.values, color=[COPPER if v > 40 else NAVY for v in g.values], height=0.55)
for bb, v in zip(b, g.values): ax.text(v + 0.6, bb.get_y() + bb.get_height() / 2, f"{v:.1f}%", va="center")
ax.set_xlim(0, 55); ax.set_xlabel("Churn rate"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
finish(fig, "Electronic check payers churn at three times the autopay rate",
       "Churn rate by payment method", "03_payment_method")
print("ok")
