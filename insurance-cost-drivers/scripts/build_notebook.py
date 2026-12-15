"""Build notebook/insurance_cost_drivers.ipynb. Usage: python build_notebook.py <out_ipynb>"""
import sys, nbformat as nbf
nb = nbf.v4.new_notebook(); C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# What Drives Medical Insurance Costs?
**Question for an insurer's pricing team:** which customer traits raise annual medical charges, by how much, and is the evidence strong enough to price on?

**Data:** public `insurance.csv` (1,338 people: age, sex, BMI, children, smoker, US region, annual medical charges). It is a teaching dataset from Brett Lantz's *Machine Learning with R*, where the author describes it as simulated from US Census demographic statistics. **Treat it as realistic practice data, not real claims.**

**Methods:** descriptive statistics, Welch's t-test, Kruskal-Wallis, correlation, multiple linear regression with an interaction term, and a hold-out test.
""")
code("""
import pandas as pd, numpy as np
import matplotlib.pyplot as plt, seaborn as sns
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.model_selection import train_test_split
NAVY, COPPER, MUTED, GRID = "#1b365d", "#9a3412", "#52525b", "#e5e2dc"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRID,
                     "font.size": 11, "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": MUTED})
SRC = "Source: insurance.csv (Lantz, Machine Learning with R; simulated from US Census statistics), n = 1,337."
def save(fig, name, title, sub):
    h = fig.get_size_inches()[1]
    fig.text(0.01, 1 - 0.28 / h, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.01, 1 - 0.62 / h, sub, fontsize=10.5, color=MUTED, va="top")
    fig.text(0.01, 0.01, SRC, fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1 - 0.85 / h)); fig.savefig(f"../charts/{name}.png", dpi=160); plt.show()
raw = pd.read_csv("../data/insurance.csv")
raw.shape, raw.dtypes
""")
md("""
## 1. Data quality
Checks: missing values, duplicates, impossible values (negative charges, BMI outside a human range).
""")
code("""
print("missing values:", raw.isna().sum().sum())
print("exact duplicate rows:", raw.duplicated().sum())
display(raw[raw.duplicated(keep=False)])
print(raw.describe().round(2))
""")
md("""
**Decision:** one row appears twice with identical values in all 7 columns, including charges to 4 decimal places. Two different people matching exactly on a continuous cost figure is very unlikely, so this is treated as a double entry and the copy is dropped (1,338 → 1,337). No missing values; all ranges are plausible (age 18–64, BMI 16–53).
""")
code("""
d = raw.drop_duplicates().reset_index(drop=True)
d["obese"] = (d.bmi >= 30).astype(int)          # WHO definition of obesity
d["smoker_flag"] = (d.smoker == "yes").astype(int)
len(d)
""")
md("""
## 2. What does the target look like?
**Analogy:** charges are like incomes in a city. Most people sit in a big cluster, and a few earn far more, which pulls the average (mean) above the typical (median) value. That's called right skew.
""")
code("""
print(d.charges.agg(["mean", "median", "std", "min", "max"]).round(0))
print("skew:", round(d.charges.skew(), 2))
""")
md("""
## 3. Smokers vs non-smokers: is the gap real?
**Analogy for a p-value:** imagine smoking made *no* difference. The p-value is how surprising our data would be in that world. A tiny p-value means "this would almost never happen by chance", so we doubt the no-difference world.

Welch's t-test is used because the two groups have very different spreads (it doesn't assume equal variances).
""")
code("""
g = d.groupby("smoker").charges.agg(["count", "mean", "median"]).round(0); display(g)
t = stats.ttest_ind(d[d.smoker == "yes"].charges, d[d.smoker == "no"].charges, equal_var=False)
print(f"Welch t = {t.statistic:.1f}, p = {t.pvalue:.1e}")
print("smokers pay", round(g.loc["yes", "mean"] / g.loc["no", "mean"], 1), "x the mean of non-smokers")
""")
md("""
## 4. Region and sex: do they matter on their own?
Kruskal-Wallis compares several groups without assuming a bell curve, which suits skewed charges.
""")
code("""
kw = stats.kruskal(*[x.charges for _, x in d.groupby("region")])
mw = stats.mannwhitneyu(d[d.sex == "male"].charges, d[d.sex == "female"].charges)
print(f"region: H = {kw.statistic:.2f}, p = {kw.pvalue:.3f}")
print(f"sex:    U-test p = {mw.pvalue:.3f}")
display(d.groupby("region").charges.median().round(0))
""")
md("""
## 5. Correlation
**Analogy:** correlation is how tightly two dancers move together, from -1 (mirror opposites) through 0 (ignoring each other) to +1 (in perfect step). It says nothing about who is leading, so it isn't causation.
""")
code("""
corr = d[["age", "bmi", "children", "smoker_flag", "charges"]].corr().round(2)
display(corr)
""")
md("""
## 6. The key chart: BMI only matters for smokers
""")
code("""
fig, ax = plt.subplots(figsize=(8, 4.6))
for flag, col, lab in [("no", NAVY, "Non-smoker"), ("yes", COPPER, "Smoker")]:
    s = d[d.smoker == flag]; ax.scatter(s.bmi, s.charges / 1000, s=14, alpha=0.6, color=col, label=lab, edgecolors="none")
ax.axvline(30, color=MUTED, lw=1, ls="--"); ax.text(30.3, 62, "BMI 30 (obese)", color=MUTED, fontsize=9)
ax.set_xlabel("Body mass index (BMI)"); ax.set_ylabel("Annual charges ($ thousands)")
ax.legend(frameon=False, loc="upper left"); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
save(fig, "01_bmi_smoker_scatter", "Obese smokers form their own high-cost group",
     "Annual medical charges by BMI. Above BMI 30, smokers' charges jump. Non-smokers' don't.")
""")
code("""
grp = d.groupby(["smoker", "obese"]).charges.agg(["count", "mean"]).round(0); display(grp)
labels = ["Non-smoker,\\nnot obese", "Non-smoker,\\nobese", "Smoker,\\nnot obese", "Smoker,\\nobese"]
vals = grp["mean"].values / 1000
fig, ax = plt.subplots(figsize=(8, 4.2))
bars = ax.bar(labels, vals, color=[NAVY, NAVY, NAVY, COPPER], width=0.55)
for b, v, n in zip(bars, vals, grp["count"].values):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f"${v:,.1f}k", ha="center", fontweight="bold")
    ax.text(b.get_x() + b.get_width() / 2, 1, f"n={n}", ha="center", color="white", fontsize=9)
ax.set_ylabel("Mean annual charges ($ thousands)"); ax.set_ylim(0, 48)
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
save(fig, "02_smoker_obese_means", "Obese smokers average $41.6k a year, about 5x non-smokers",
     "Mean annual medical charges by smoking status and obesity (BMI 30 or more)")
""")
md("""
## 7. Regression: separating overlapping effects
**Analogy:** a regression is like working out what each ingredient adds to a restaurant bill when you only see the totals of many different orders. It estimates each trait's effect *holding the others fixed*.

**Model A** uses every trait. **Model B** adds an *interaction* (smoker × obese): the idea that two things together can cost more than the sum of each alone, like rain plus wind making a storm.
""")
code("""
mA = smf.ols("charges ~ age + bmi + children + C(sex) + C(smoker) + C(region)", d).fit()
mB = smf.ols("charges ~ age + children + C(sex) + C(region) + smoker_flag * obese", d).fit()
print(f"Model A adj R2 = {mA.rsquared_adj:.3f}   Model B adj R2 = {mB.rsquared_adj:.3f}")
coef = pd.DataFrame({"coef": mB.params, "ci_low": mB.conf_int()[0], "ci_high": mB.conf_int()[1], "p": mB.pvalues}).round(3)
coef.to_csv("../results/model_b_coefficients.csv"); display(coef)
pd.DataFrame({"coef": mA.params, "p": mA.pvalues}).round(3).to_csv("../results/model_a_coefficients.csv")
""")
md("""
**Reading Model B (holding the other traits fixed):**
- Each extra year of age adds about $265 a year.
- Smoking adds about $13.4k for a non-obese person.
- Obesity alone adds about $200, which is not statistically significant (p ≈ 0.47).
- Smoking **and** obesity together add a further ~$19.9k on top. That interaction is the single biggest driver.
- R² rises from 0.75 to 0.86: the interaction explains a lot of what Model A missed.
""")
md("""
## 8. Does the model hold up on data it hasn't seen?
**Analogy:** studying from past papers, then sitting a paper you've never seen. If the score drops a lot, you memorised rather than learned (overfitting).
""")
code("""
tr, te = train_test_split(d, test_size=0.25, random_state=42)
fit = smf.ols("charges ~ age + children + C(sex) + C(region) + smoker_flag * obese", tr).fit()
pred = fit.predict(te)
r2 = 1 - ((te.charges - pred) ** 2).sum() / ((te.charges - te.charges.mean()) ** 2).sum()
mae = (te.charges - pred).abs().mean()
print(f"hold-out R2 = {r2:.3f}, mean absolute error = ${mae:,.0f}")
pd.DataFrame({"metric": ["train_adj_r2", "holdout_r2", "holdout_mae"], "value": [fit.rsquared_adj, r2, mae]}).round(3).to_csv("../results/holdout.csv", index=False)
""")
code("""
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.scatter(pred / 1000, te.charges / 1000, s=14, alpha=0.6, color=NAVY, edgecolors="none")
lim = [0, 65]; ax.plot(lim, lim, color=COPPER, lw=1.5)
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_xlabel("Predicted charges ($k)"); ax.set_ylabel("Actual charges ($k)")
ax.text(52, 46, "perfect prediction", color=COPPER, fontsize=9)
ax.grid(True, color=GRID); ax.set_axisbelow(True)
save(fig, "03_predicted_vs_actual", f"The model explains {r2:.0%} of cost variation on unseen data",
     "Predicted vs actual charges for the 25% hold-out set (Model B). Points above the line are under-predicted.")
""")
md("""
## 9. Residual check
The points scattered above the line are mostly non-smokers with unusually high charges. The model has no variable for them (perhaps a chronic illness), so it under-predicts. That's a limitation to state, not hide.
""")
code("""
te = te.assign(pred=pred, resid=te.charges - pred)
print("share of hold-out with residual > $10k:", round((te.resid > 10000).mean(), 3))
display(te[te.resid > 10000].smoker.value_counts())
""")
md("""
## 10. Summary
| Driver | Effect on annual charges (Model B) |
|---|---|
| Smoker and obese (combined) | ≈ +$33k vs a non-smoking, non-obese person |
| Smoker, not obese | ≈ +$13.4k |
| Obese, non-smoker | ≈ +$0.2k (not significant) |
| Each year of age | ≈ +$265 |
| Each child | ≈ +$524 |
| Sex, region | small or inconsistent |

**Caveats:** simulated teaching data; observational, so these are associations; BMI and smoking are self-reported traits in real life; one model specification, linear in age.
""")
nb["cells"] = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
