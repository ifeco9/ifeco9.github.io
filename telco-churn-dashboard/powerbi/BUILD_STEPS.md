# Power BI build steps (about 60 to 90 minutes)

You build this one by hand in Power BI Desktop. That is deliberate: in an interview you will be asked how you built it, and clicking through it once is what lets you answer.

## 1. Load and clean (Power Query)
1. Get Data > Text/CSV > `data/Telco-Customer-Churn.csv` (the raw file) > **Transform Data**.
2. Home > Advanced Editor > paste `power_query_clean.m`, then fix the file path on the `Source` line.
3. Rename the query `Telco`. Close & Apply.
4. Select the `TenureBand` column > Column tools > **Sort by column** > `TenureBandOrder`. (Without this, the bands sort alphabetically.)

## 2. Measures
Create the measures in `dax_measures.txt`. Put a card with `[Customers]` on the page and check that it says 7,043 before going further.

## 3. Page 1: "Who leaves?"
Layout, top to bottom:
- **Title (text box):** "1 in 4 customers left this quarter, taking 30.5% of monthly revenue"
- **KPI cards:** Customers, Churn Rate, MRR Lost, % MRR Lost
- **Matrix heatmap:** Rows = Contract, Columns = TenureBand, Values = Churn Rate. Then Format > Cell elements > Background color > gradient from white to orange.
- **Bar charts:** Churn Rate by Contract, and Churn Rate by PaymentMethod
- **Slicers (one row at the top):** InternetService, SeniorCitizen, AutoPay

## 4. Page 2: "Where is the revenue at risk?"
- **Title:** "Half of lost revenue came from month-to-month customers in their first year"
- **Clustered bar:** MRR Lost by TenureBand, with the legend set to Contract
- **Table:** Contract | TenureBand | Customers | Churned | Churn Rate | MRR Lost, sorted by MRR Lost
- **Text box:** the three recommendations from the README

## 5. Finish
- Use one accent colour (orange) for "bad" and navy for everything else.
- Save as `powerbi/telco_churn.pbix` and export screenshots of each page to `images/`.
- Send the screenshots back in the project thread and they get added to the case study page.
