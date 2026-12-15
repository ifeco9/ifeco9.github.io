"""Build the Telco churn Excel KPI workbook with live formulas.
Usage: python build_workbook.py <clean_csv> <out_xlsx>"""
import sys
import pandas as pd
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList

d = pd.read_csv(sys.argv[1])
N = len(d); LAST = N + 1
F = "Arial"; NAVY = "1B365D"; COPPER = "9A3412"; MUTED = "52525B"; LIGHT = "F4F2ED"
thin = Side(style="thin", color="E5E2DC")

wb = Workbook()
# ---------- README ----------
ws = wb.active; ws.title = "README"
rows = [
    ("Telco Customer Churn KPI Workbook", Font(name=F, size=16, bold=True, color=NAVY)),
    ("", None),
    ("Business question: which customers leave, and how much monthly revenue does that cost?", Font(name=F, size=11)),
    ("Source: IBM Telco Customer Churn sample dataset (fictional telecom company, 7,043 customers, one quarter).", Font(name=F, size=11)),
    ("URL: https://github.com/IBM/telco-customer-churn-on-icp4d (data/Telco-Customer-Churn.csv)", Font(name=F, size=11)),
    ("", None),
    ("Sheets", Font(name=F, size=12, bold=True, color=NAVY)),
    ("Dashboard: KPI cards, a contract x tenure heatmap and four charts. Every number is a formula.", Font(name=F, size=11)),
    ("Calc: segment tables built with COUNTIFS, SUMIFS and AVERAGEIFS on the Data sheet.", Font(name=F, size=11)),
    ("Data: the cleaned customer table (Excel Table 'tblCustomers'). Use it as the source for PivotTables.", Font(name=F, size=11)),
    ("", None),
    ("Cleaning notes and assumptions", Font(name=F, size=12, bold=True, color=NAVY)),
    ("1. 11 customers had a blank TotalCharges. All have tenure 0 (new, not yet billed), so TotalCharges was set to 0 and flagged in TotalCharges_was_blank. No rows were dropped.", Font(name=F, size=11)),
    ("2. SeniorCitizen recoded from 0/1 to No/Yes so it reads like the other Yes/No fields.", Font(name=F, size=11)),
    ("3. Added columns: ChurnFlag (1 = churned), TenureBand (0-12, 13-24, 25-48, 49-72 months), AddOnCount (number of the 6 internet add-ons taken), AutoPay (automatic payment Yes/No), PaymentType.", Font(name=F, size=11)),
    ("4. 'Monthly revenue lost' = the sum of MonthlyCharges for churned customers. It is the monthly recurring revenue (MRR) that walked out, not annual or lifetime value.", Font(name=F, size=11)),
    ("5. This is a snapshot, not a time series: churn rates describe who left this quarter, and differences between segments are associations, not proven causes.", Font(name=F, size=11)),
]
for i, (t, f) in enumerate(rows, 1):
    c = ws.cell(row=i, column=1, value=t)
    if f: c.font = f
    c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 120

# ---------- Data ----------
wd = wb.create_sheet("Data")
cols = list(d.columns)
for j, c in enumerate(cols, 1):
    wd.cell(row=1, column=j, value=c)
for r in d.itertuples(index=False):
    wd.append([bool(v) if isinstance(v, (bool,)) else v for v in r])
L = {c: get_column_letter(j) for j, c in enumerate(cols, 1)}
tab = Table(displayName="tblCustomers", ref=f"A1:{get_column_letter(len(cols))}{LAST}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
wd.add_table(tab)
wd.freeze_panes = "B2"
for j, c in enumerate(cols, 1):
    wd.column_dimensions[get_column_letter(j)].width = max(11, min(24, len(c) + 3))
    for cell in wd[get_column_letter(j)]:
        cell.font = Font(name=F, size=10, bold=(cell.row == 1))
for col in ("MonthlyCharges", "TotalCharges"):
    for cell in wd[L[col]][1:]:
        cell.number_format = '$#,##0.00'

def rng(col):
    return f"Data!${L[col]}$2:${L[col]}${LAST}"

# ---------- Calc ----------
wc = wb.create_sheet("Calc")
wc["A1"] = "Segment tables (all formulas reference the Data sheet)"; wc["A1"].font = Font(name=F, size=14, bold=True, color=NAVY)
wc["A2"] = "Churn rate = churned / customers. Share of churn = segment churned / all churned. Monthly revenue lost = SUMIFS of MonthlyCharges where Churn = Yes."
wc["A2"].font = Font(name=F, size=10, italic=True, color=MUTED)
wc["H4"] = "Total churned"; wc["I4"] = f'=COUNTIFS({rng("Churn")},"Yes")'
wc["H4"].font = Font(name=F, size=10, bold=True); wc["I4"].font = Font(name=F, size=10)
segments = [
    ("Contract", ["Month-to-month", "One year", "Two year"]),
    ("TenureBand", ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]),
    ("PaymentMethod", ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"]),
    ("InternetService", ["Fiber optic", "DSL", "No"]),
    ("TechSupport", ["No", "Yes", "No internet service"]),
    ("SeniorCitizen", ["Yes", "No"]),
    ("AutoPay", ["No", "Yes"]),
    ("AddOnCount", [0, 1, 2, 3, 4, 5, 6]),
]
hdr = ["Segment", "Customers", "Churned", "Churn rate", "Monthly revenue lost", "Share of churn"]
anchors = {}
r = 4
for col, vals in segments:
    wc.cell(row=r, column=1, value=col).font = Font(name=F, size=11, bold=True, color=NAVY)
    r += 1
    for j, h in enumerate(hdr, 1):
        c = wc.cell(row=r, column=j, value=h)
        c.font = Font(name=F, size=10, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVY)
    start = r + 1
    for v in vals:
        r += 1
        wc.cell(row=r, column=1, value=v)
        crit = f"$A{r}"
        wc.cell(row=r, column=2, value=f"=COUNTIFS({rng(col)},{crit})")
        wc.cell(row=r, column=3, value=f'=COUNTIFS({rng(col)},{crit},{rng("Churn")},"Yes")')
        wc.cell(row=r, column=4, value=f"=IF(B{r}=0,0,C{r}/B{r})").number_format = "0.0%"
        wc.cell(row=r, column=5, value=f'=SUMIFS({rng("MonthlyCharges")},{rng(col)},{crit},{rng("Churn")},"Yes")').number_format = "$#,##0"
        wc.cell(row=r, column=6, value=f"=C{r}/$I$4").number_format = "0.0%"
        for j in range(1, 7):
            wc.cell(row=r, column=j).font = Font(name=F, size=10); wc.cell(row=r, column=j).border = Border(bottom=thin)
        wc.cell(row=r, column=2).number_format = "#,##0"; wc.cell(row=r, column=3).number_format = "#,##0"
    anchors[col] = (start, r)
    wc.conditional_formatting.add(f"D{start}:D{r}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=COPPER))
    r += 2
wc.column_dimensions["A"].width = 26
for k in "BCDEF": wc.column_dimensions[k].width = 18
wc.column_dimensions["H"].width = 16

# ---------- Dashboard ----------
ws = wb.create_sheet("Dashboard", 0)
ws.sheet_view.showGridLines = False
ws["B2"] = "Customer Churn Dashboard"; ws["B2"].font = Font(name=F, size=20, bold=True, color=NAVY)
ws["B3"] = "IBM Telco sample dataset (fictional company), 7,043 customers, one quarter. All figures are live formulas on the Data sheet."
ws["B3"].font = Font(name=F, size=10, color=MUTED)
kpis = [
    ("Customers", f"=COUNTA({rng('customerID')})", "#,##0"),
    ("Churned", f'=COUNTIFS({rng("Churn")},"Yes")', "#,##0"),
    ("Churn rate", "=C7/B7", "0.0%"),
    ("Monthly revenue (MRR)", f"=SUM({rng('MonthlyCharges')})", "$#,##0"),
    ("MRR lost to churn", f'=SUMIFS({rng("MonthlyCharges")},{rng("Churn")},"Yes")', "$#,##0"),
    ("Share of MRR lost", "=F7/E7", "0.0%"),
    ("Avg bill: churned", f'=AVERAGEIFS({rng("MonthlyCharges")},{rng("Churn")},"Yes")', "$#,##0.00"),
    ("Avg bill: stayed", f'=AVERAGEIFS({rng("MonthlyCharges")},{rng("Churn")},"No")', "$#,##0.00"),
]
for j, (label, f, fmt) in enumerate(kpis, 2):
    lc = ws.cell(row=6, column=j, value=label); vc = ws.cell(row=7, column=j, value=f)
    lc.font = Font(name=F, size=9, color=MUTED); lc.alignment = Alignment(wrap_text=True, vertical="bottom")
    vc.font = Font(name=F, size=16, bold=True, color=COPPER if label in ("Churn rate", "MRR lost to churn", "Share of MRR lost") else NAVY)
    vc.number_format = fmt
    for c in (lc, vc):
        c.fill = PatternFill("solid", fgColor=LIGHT); c.border = Border(left=Side(style="thick", color="FFFFFF"), right=Side(style="thick", color="FFFFFF"))
    ws.column_dimensions[get_column_letter(j)].width = 17
ws.row_dimensions[6].height = 28; ws.row_dimensions[7].height = 30
ws.column_dimensions["A"].width = 2

# Heatmap: contract x tenure churn rate
ws["B10"] = "Churn rate by contract and tenure"; ws["B10"].font = Font(name=F, size=12, bold=True, color=NAVY)
ws["B11"] = "Darker = higher churn. New month-to-month customers churn most."; ws["B11"].font = Font(name=F, size=9, color=MUTED)
bands = ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
contracts = ["Month-to-month", "One year", "Two year"]
ws["B12"] = "Contract \\ Tenure"
for j, b in enumerate(bands, 3): ws.cell(row=12, column=j, value=b)
for i, ct in enumerate(contracts, 13):
    ws.cell(row=i, column=2, value=ct)
    for j in range(3, 7):
        col = get_column_letter(j)
        f = (f'=IFERROR(COUNTIFS({rng("Contract")},$B{i},{rng("TenureBand")},{col}$12,{rng("Churn")},"Yes")'
             f'/COUNTIFS({rng("Contract")},$B{i},{rng("TenureBand")},{col}$12),0)')
        c = ws.cell(row=i, column=j, value=f); c.number_format = "0.0%"; c.alignment = Alignment(horizontal="center")
for row in ws["B12:F15"]:
    for c in row:
        c.font = Font(name=F, size=10, bold=(c.row == 12 or c.column == 2)); c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
ws.conditional_formatting.add("C13:F15", ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF",
                                                         end_type="num", end_value=0.55, end_color="C2410C"))

def bar(col, title, anchor, horizontal=False):
    s, e = anchors[col]
    ch = BarChart(); ch.type = "bar" if horizontal else "col"
    ch.title = title; ch.style = 2; ch.roundedCorners = False
    ch.add_data(Reference(wc, min_col=4, min_row=s - 1, max_row=e), titles_from_data=True)
    ch.set_categories(Reference(wc, min_col=1, min_row=s, max_row=e))
    ch.legend = None
    ch.y_axis.numFmt = "0%"; ch.y_axis.majorGridlines = None
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.series[0].graphicalProperties.solidFill = NAVY
    ch.series[0].graphicalProperties.line.solidFill = NAVY
    ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True; ch.dataLabels.showCatName = False
    ch.dataLabels.showSerName = False; ch.dataLabels.showLegendKey = False; ch.dataLabels.showPercent = False
    ch.dataLabels.numFmt = "0.0%"
    ch.height = 7; ch.width = 13
    ch.title.overlay = False
    ws.add_chart(ch, anchor)

bar("Contract", "Churn rate by contract", "B18")
bar("TenureBand", "Churn rate by tenure", "F18")
bar("PaymentMethod", "Churn rate by payment method", "B33", horizontal=True)
bar("InternetService", "Churn rate by internet service", "F33")

ws["B48"] = "Key takeaways (observed in this data)"; ws["B48"].font = Font(name=F, size=12, bold=True, color=NAVY)
notes = [
    "1. Month-to-month contracts hold 55% of customers but 89% of churners (42.7% churn vs 2.8% on two-year).",
    "2. Customers in their first 12 months churn at 47.4%. Month-to-month customers in their first year churn at 51.4%.",
    "3. Electronic check payers churn at 45.3%, about three times the rate of automatic card or bank payers (15 to 17%).",
    "4. Churned customers paid more per month ($74.44 vs $61.27), so churn removes 30.5% of MRR from 26.5% of customers.",
    "These are associations in one quarter's snapshot. They show where to test retention offers, not proof of what causes churn.",
]
for i, t in enumerate(notes, 49):
    c = ws.cell(row=i, column=2, value=t); c.font = Font(name=F, size=10, italic=(i == 53), color=MUTED if i == 53 else "18181B")

ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(sys.argv[2])
print("saved", sys.argv[2])
