// Power Query (M) version of the cleaning step.
// In Power BI Desktop: Get Data > Text/CSV > choose Telco-Customer-Churn.csv (the RAW file) > Transform Data,
// then Home > Advanced Editor and paste this, changing the file path on the Source line.
let
    Source      = Csv.Document(File.Contents("C:\Users\USER\Documents\telco\Telco-Customer-Churn.csv"),
                    [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted    = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // 11 new customers (tenure 0) have a blank TotalCharges: treat as 0, not missing
    FixBlank    = Table.ReplaceValue(Promoted, " ", "0", Replacer.ReplaceValue, {"TotalCharges"}),
    Typed       = Table.TransformColumnTypes(FixBlank, {
                    {"tenure", Int64.Type}, {"MonthlyCharges", type number},
                    {"TotalCharges", type number}, {"SeniorCitizen", Int64.Type}}),
    Senior      = Table.TransformColumns(Typed, {{"SeniorCitizen", each if _ = 1 then "Yes" else "No", type text}}),
    ChurnFlag   = Table.AddColumn(Senior, "ChurnFlag", each if [Churn] = "Yes" then 1 else 0, Int64.Type),
    TenureBand  = Table.AddColumn(ChurnFlag, "TenureBand", each
                    if [tenure] <= 12 then "0-12 months"
                    else if [tenure] <= 24 then "13-24 months"
                    else if [tenure] <= 48 then "25-48 months"
                    else "49-72 months", type text),
    TenureSort  = Table.AddColumn(TenureBand, "TenureBandOrder", each
                    if [tenure] <= 12 then 1 else if [tenure] <= 24 then 2 else if [tenure] <= 48 then 3 else 4, Int64.Type),
    AutoPay     = Table.AddColumn(TenureSort, "AutoPay", each
                    if Text.Contains([PaymentMethod], "automatic") then "Yes" else "No", type text)
in
    AutoPay
