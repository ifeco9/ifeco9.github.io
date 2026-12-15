# Findings summary (for LinkedIn, CV and interviews)

**CV bullet:** Modelled annual medical charges for 1,337 people in Python (statsmodels OLS, SciPy hypothesis tests). An interaction term showed that smoking combined with obesity adds about $19.9k a year beyond either factor alone, which raised adjusted R² from 0.75 to 0.86 (hold-out R² 0.89, MAE $2.5k).

**30-second interview version:** Smokers cost almost four times more, which was expected. The interesting part was that obesity on its own made almost no difference, but obese smokers cost five times more than non-smokers. A plain regression missed that. Adding an interaction term captured it and lifted explained variance from 75% to 86%. I tested on held-out data to make sure it wasn't overfitting. Then I looked at where the model failed: mostly high-cost non-smokers, which tells you diagnosis data is the next thing to collect.

**Likely interview follow-ups to prepare:**
- *What is an interaction term?* The effect of one variable depends on another (here, BMI only matters if you smoke).
- *Why Welch's t-test?* The two groups have very different variances.
- *Why not drop outliers?* They are real high-cost people. They are the business problem, not noise.
- *Correlation vs causation?* This is observational data. A cessation pilot with a control group would test causation.
