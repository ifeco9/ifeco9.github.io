# Customer Churn KPI Dashboard (Excel + Power BI)

**Tools:** Excel (COUNTIFS, SUMIFS, AVERAGEIFS, IFERROR, conditional formatting, Excel Tables, charts), Power Query (M), Power BI and DAX, Python (pandas) for cleaning and cross-checking
**Data:** [IBM Telco Customer Churn sample](https://github.com/IBM/telco-customer-churn-on-icp4d), 7,043 customers of a fictional telecom company over one quarter. **Sample data, not a real company.**

## Business question
Which customers leave, and how much monthly revenue does that cost? Where should a retention team focus first?

## KPIs (all live formulas in the workbook)
| KPI | Value |
|---|---|
| Customers | 7,043 |
| Churned | 1,869 |
| Churn rate | 26.5% |
| Monthly recurring revenue (MRR) | $456,117 |
| MRR lost to churn | $139,131 (30.5%) |
| Average bill, churned vs stayed | $74.44 vs $61.27 |

## Findings (observed)
1. **Contract type is the biggest split.** Month-to-month customers are 55% of the base but 89% of churners. Their churn rate is 42.7%, against 11.3% for one-year and 2.8% for two-year contracts.
2. **The first year is the danger zone.** Customers in their first 12 months churn at 47.4%, against 9.5% after four years. Month-to-month customers in their first year churn at 51.4%, and that one group accounts for $68,301 (49%) of the MRR lost.
3. **Electronic check payers churn at 45.3%**, about three times the rate of automatic bank (16.7%) or card (15.2%) payers. Caution: 78% of electronic check payers are also on month-to-month contracts, so the two effects overlap.
4. **Support add-ons go with lower churn.** Customers without tech support churn at 41.6% against 15.2% with it. Without online security, 41.8% against 14.6%.
5. **Churners were higher-value customers.** They paid $13.17 more per month on average, so 26.5% of customers took 30.5% of MRR.
6. **Fiber optic customers churn at 41.9%**, against 19.0% on DSL, despite (or because of) the higher price.

## Recommendations
1. **Run a first-year onboarding and contract-upgrade offer** for month-to-month customers in months 0 to 12 (1,994 customers). Every 10-point drop in this group's churn keeps about $11,600 of MRR (1,994 × 10% × $58.22 average bill). Test it with a control group before rolling out.
2. **Nudge electronic check payers to autopay** with a small discount. Measure whether churn falls for those who switch compared with those who don't, because contract type may be the real driver.
3. **Bundle tech support or online security into fiber plans** for the first 6 months, and track churn in that cohort against fiber customers without the bundle.

## Limitations
- One-quarter snapshot of a sample dataset. There is no time series, so this cannot show trends or when in a month customers leave.
- All segment differences are associations. Contract type, payment method and tenure overlap heavily. Project 3 in this portfolio shows how regression separates overlapping effects.
- "MRR lost" uses the last monthly charge. It does not include install costs, discounts or lifetime value.

## Files
```
data/Telco-Customer-Churn.csv            raw download (unchanged)
data/telco_churn_clean.csv               cleaned (11 blank TotalCharges set to 0 and flagged; derived columns added)
excel/Telco_Churn_KPI_Dashboard.xlsx     Dashboard, Calc and Data sheets, 161 live formulas
powerbi/power_query_clean.m              same cleaning in Power Query M
powerbi/dax_measures.txt                 9 DAX measures with expected values
powerbi/BUILD_STEPS.md                   two-page Power BI build guide
scripts/clean_telco.py                   cleaning script (pandas)
scripts/build_workbook.py                builds the Excel workbook with openpyxl
scripts/make_charts.py                   website charts
docs/LEARNING_NOTES.md                   the Excel and BI concepts, with analogies
```
