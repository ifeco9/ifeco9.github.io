"""Clean the IBM Telco churn sample. Usage: python clean_telco.py <raw_csv> <clean_csv>"""
import sys
import pandas as pd

raw = pd.read_csv(sys.argv[1], dtype={"TotalCharges": str})
d = raw.copy()
# 11 customers have tenure 0 and a blank TotalCharges: brand-new, not billed yet. Set to 0 and flag, do not drop.
d["TotalCharges_was_blank"] = d["TotalCharges"].str.strip().eq("")
d["TotalCharges"] = pd.to_numeric(d["TotalCharges"].str.strip().replace("", "0"))
d["SeniorCitizen"] = d["SeniorCitizen"].map({0: "No", 1: "Yes"})
d["ChurnFlag"] = (d["Churn"] == "Yes").astype(int)
d["TenureBand"] = pd.cut(d["tenure"], [-1, 12, 24, 48, 72],
                         labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"]).astype(str)
addons = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]
d["AddOnCount"] = (d[addons] == "Yes").sum(axis=1)
d["PaymentType"] = d["PaymentMethod"].str.replace(" (automatic)", "", regex=False)
d["AutoPay"] = d["PaymentMethod"].str.contains("automatic").map({True: "Yes", False: "No"})
assert d["customerID"].is_unique and len(d) == len(raw)
d.to_csv(sys.argv[2], index=False)
print(d.shape, "blank TotalCharges fixed:", int(d["TotalCharges_was_blank"].sum()))
