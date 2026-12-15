# What Drives Medical Insurance Costs? (Python, statistics and regression)

**Tools:** Python, pandas, NumPy, SciPy (Welch t-test, Kruskal-Wallis, Mann-Whitney), statsmodels (OLS regression with an interaction term), scikit-learn (train/test split), Matplotlib, Seaborn
**Data:** `insurance.csv`, 1,338 people (age, sex, BMI, children, smoker, US region, annual medical charges). It is a public teaching dataset from Brett Lantz's *Machine Learning with R*, where the author describes it as simulated from US Census demographic statistics. **Practice data, not real claims.**

## Business question
An insurer's pricing team asks: which customer traits raise annual medical charges, by how much, and is the evidence strong enough to act on?

## Findings
1. **Smokers' charges average $32,050, against $8,441 for non-smokers (3.8x).** Welch t = 32.7, p < 0.001.
2. **The biggest driver is the combination of smoking and obesity.** Obese smokers (BMI 30+, n = 145) average $41,558, about 5x non-smokers. Non-obese smokers average $21,363. For non-smokers, obesity barely matters ($8,856 vs $7,977).
3. **The regression confirms it.** Holding age, sex, children and region fixed:
   - smoking adds about $13,360,
   - obesity alone adds about $204, which is not significant (p = 0.47),
   - smoking and obesity *together* add a further $19,855 (95% CI $18,653 to $21,056).
   - Each year of age adds $265, and each child $524.
4. **Adding the interaction raised adjusted R² from 0.749 to 0.862.** On a 25% hold-out set the model scored R² 0.889, with a mean absolute error of $2,480.
5. **Sex and region matter little.** Unadjusted tests found no significant differences (Mann-Whitney p = 0.69 for sex, Kruskal-Wallis p = 0.20 for region). In the model, only the southwest region is significant (−$1,161).
6. **The model under-predicts a group of high-cost non-smokers.** 21 of 335 hold-out people (6.3%) cost over $10k more than predicted, and 16 of them are non-smokers. Something not in the data, such as a chronic illness, likely explains them.

## Recommendations
1. **Target smoking cessation and weight management at obese smokers first.** They are 11% of members (145 of 1,337) but have the highest costs. The cost gap to obese non-smokers is $32.7k per person a year. That gap is an upper bound on savings, since the data is observational and quitting does not reverse costs overnight. Pilot the programme and measure the result.
2. **Price on what the law allows.** Smoking is a strong, well-evidenced pricing factor. Some markets restrict pricing by health status, though. For example, the US ACA individual market allows only age, location, family size and tobacco use. Check the rules before using BMI.
3. **Collect diagnosis data.** The largest prediction errors are non-smokers, so adding chronic-condition flags is the most likely way to improve the model.

## Limitations
- Simulated teaching data, so the effects are cleaner than real claims would be.
- Observational, so all effects are associations.
- One linear model. Age is treated as a straight line, and the obesity cut-off at BMI 30 is a simplification.
- One exact duplicate row was removed (n = 1,337). It was judged a double entry, since it matches on all 7 fields including charges to 4 decimal places.

## Files
```
data/insurance.csv                    raw data (unchanged)
notebook/insurance_cost_drivers.ipynb executed notebook with teaching notes (analogies) between steps
notebook/insurance_cost_drivers.py    same code as a script
results/model_a_coefficients.csv      model without interaction
results/model_b_coefficients.csv      final model, with 95% CIs
results/holdout.csv                   train vs hold-out metrics
charts/                               three takeaway charts
scripts/build_notebook.py             generates the notebook
docs/findings_summary.md              CV bullet and interview answer
```
