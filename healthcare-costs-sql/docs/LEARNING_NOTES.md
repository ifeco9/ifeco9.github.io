# Learning notes: the SQL in this project, explained

Read these alongside `sql/03_analysis.sql`. Each concept has an analogy, the query that uses it, and the interview question it answers.

## 1. Schema: fact and dimension tables
**Analogy:** a dimension table is the contacts list on your phone (one row per person). A fact table is your call log (one row per call, pointing at a contact).
Here `patients` and `payers` are dimensions. `encounters` and `medications` are facts. Every join goes from a fact to the dimension it points at.
**Interview line:** "I check the grain first: what does one row mean?" In `encounters` one row is one visit. In `medications` one row is one prescription, which can have many dispenses.

## 2. Views (`CREATE VIEW`)
**Analogy:** a view is a saved filter on a spreadsheet. The data is not copied. The filter is just applied every time you look.
`medications_clean` fixes the alteplase error once, so no later query can forget to fix it. `enc` and `meds` apply the 2017+ window once.

## 3. CTEs (`WITH ... AS`)
**Analogy:** writing rough working on the side of an exam paper before the final answer.
Q4 builds `drug` (totals per drug), then `ranked` (adds a rank), then selects from it. Each step is readable on its own, which matters when someone reviews your SQL.

## 4. Window functions (`OVER`)
**Analogy:** `GROUP BY` squashes a class register into one line per class. A window function keeps every student's row and writes the class average next to each name.
- `SUM(...) OVER ()` in Q2 gives the grand total on every row, so you can compute a percentage of total in one pass.
- `SUM(...) OVER (ORDER BY cost DESC ROWS UNBOUNDED PRECEDING)` in Q4 is a running total, which gives the Pareto (cumulative %) column.
- `RANK()` in Q4 numbers drugs by cost.
- `NTILE(20)` in Q6 splits patients into 20 equal buckets, so bucket 1 is the top 5%.
- `LAG()` in Q7 looks at last year's row to compute year-on-year growth.
- `LEAD() ... PARTITION BY patient` in Q8 looks at the same patient's next admission. `PARTITION BY` is like giving each patient their own separate sheet.

## 5. `UNION ALL`
**Analogy:** stacking two receipts in one pile before adding them up.
Q6 and Q10 stack visit costs and prescription costs into one list per patient. `UNION ALL` keeps duplicates, and here you want that: two $100 bills are $200, not $100.

## 6. `EXISTS`
**Analogy:** asking "is there at least one?" instead of "how many?". It stops looking at the first match, so it is fast.
Q10 flags whether a patient ever had a diabetes diagnosis.

## 7. `CASE WHEN`
**Analogy:** a sorting hat. Each row goes into exactly one bucket, checked in order.
Q9 turns ages into bands, and Q6 turns NTILE buckets into readable group names.

## 8. Data quality before analysis
The alteplase error would have made one drug look 9 times more expensive than all other drugs combined. The habit: **when a number looks too dramatic, check it before you present it.** In interviews, telling this story ("I found a bug in the data and here is how I handled it") is worth more than any chart.

## Practice questions (try them, then check against the database)
1. Which organisation (hospital) has the highest average cost per inpatient stay?
2. For each payer, what share of its members' encounters were emergency visits?
3. Using `LAG`, find patients whose yearly cost more than doubled from one year to the next.
