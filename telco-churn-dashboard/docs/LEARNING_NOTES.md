# Learning notes: Excel KPIs and churn, explained

## 1. Churn rate and MRR
**Analogy:** a gym. Churn rate is the share of members who cancelled. MRR (monthly recurring revenue) is the total of everyone's monthly fee. "MRR lost" is the fees that walked out the door.
Why both? Losing 10 students on a $10 plan hurts less than losing 2 executives on a $100 plan. Here churners paid more than average, so revenue loss (30.5%) is worse than customer loss (26.5%).

## 2. COUNTIFS and SUMIFS
**Analogy:** a teacher counting hands. `COUNTIFS` counts hands raised for *all* the questions asked ("on month-to-month AND churned?"). `SUMIFS` adds up what those people are holding (their monthly bill).
```
=COUNTIFS(Data!$P$2:$P$7044, "Month-to-month", Data!$U$2:$U$7044, "Yes")
=SUMIFS(Data!$S$2:$S$7044, Data!$P$2:$P$7044, "Month-to-month", Data!$U$2:$U$7044, "Yes")
```
The `$` signs lock the range so you can copy the formula down without the range sliding.

## 3. Rate = count ÷ count, always with a guard
`=IFERROR(churned / customers, 0)` stops a `#DIV/0!` when a segment is empty. In DAX the same idea is `DIVIDE(a, b)`.

## 4. Segmentation and cohorts
**Analogy:** sorting laundry before you wash it. You can't see that the reds bleed until you separate them out. TenureBand groups customers by how long they've been with you (a simple cohort). The heatmap crosses two segments at once, which is how the 51.4% "new and month-to-month" hotspot appears.

## 5. Confounding (why "association, not cause")
**Analogy:** ice cream sales and sunburn rise together, but the sun causes both. Electronic check payers churn a lot, but 78% of them are also month-to-month. Is it the payment method, the contract, or both? A pivot can't tell you. A controlled test or a regression can (project 3).

## 6. Excel Table vs a range
Converting the data to a Table (`tblCustomers`) is like giving a folder a name label: PivotTables, Power Query and charts can find it by name, and it grows automatically when you add rows.

## 7. Excel vs Power BI: why build both?
Excel is a calculator you can see inside of, and every number traces to a formula. Power BI is a reporting app: a data model, measures, and interactive filters for people who won't open a spreadsheet. Employers want both, and building the same KPIs twice proves the numbers match.

## Do-it-yourself (15 minutes, then you can say you did it)
1. Open the workbook > Data sheet > click inside the table > Insert > **PivotTable** (new sheet).
2. Rows: `Contract`. Values: `customerID` (Count) and `ChurnFlag` set to **Average**, formatted as %. The average of a 1/0 column *is* the churn rate. Work out why before moving on.
3. Insert > **Slicer** > `InternetService`. Click Fiber optic and watch month-to-month churn rise to 54.6%.
