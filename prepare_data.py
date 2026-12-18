"""
Data preparation for
"Dynamics of (im)mobility under five climate risks: Evidence from a
nationwide scenario survey in South Korea"

Reads the raw survey responses (Raw_data_coded.xlsx, N = 1,000), applies
the exclusion criteria, derives the response types, cross-hazard patterns
and explanatory variables, and writes the analytical dataset
(Analysis_data.xlsx, N = 874) used by analysis.py.

Required packages: pandas, numpy, openpyxl
"""
import numpy as np
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment

d = pd.read_excel("Raw_data_coded.xlsx", sheet_name="data")
d["q33"] = d["q33"].replace(6, 1)   # "not applicable (inland residence)" -> 1

# hazard: (current aspiration, severe aspiration, severe feasibility,
#          severe necessity, most important reason for staying, damage item)
H = {"heat":  ("q39", "q45", "q46", "q47", "q50", "q29"),
     "flood": ("q51", "q57", "q58", "q59", "q62", "q30"),
     "fire":  ("q63", "q69", "q70", "q71", "q74", "q31"),
     "surge": ("q87", "q93", "q94", "q95", "q98", "q33"),
     "slr":   ("q99", "q105", "q106", "q107", "q110", "q33")}  # no SLR damage item: storm surge used
LABEL = {"heat": "Heatwave and tropical nights", "flood": "Urban flooding and heavy rainfall",
         "fire": "Wildfire", "surge": "Storm surge and coastal flooding",
         "slr": "Long-term sea-level rise"}

# ---- exclusion of internally inconsistent respondents ----
ca = np.zeros(len(d), bool); cb = ca.copy(); cc = ca.copy()
for cur, asp, fea, nec, rea, dmg in H.values():
    ca |= (d[rea] == 2) & (d[nec] == 5)          # (a) "able to adapt" but necessity 5
    cb |= (d[cur] - d[asp]) >= 2                  # (b) current aspiration >= severe + 2
    cc |= (d["q111"] == 8) & (d[fea] == 5)        # (c) cannot afford to move but feasibility 5
print(f"Excluded: (a) {ca.sum()}, (b) {cb.sum()}, (c) {cc.sum()}, total {(ca | cb | cc).sum()}")
k = d[~(ca | cb | cc)].copy()
print("Analytical sample:", len(k))


def rtype(asp, rea):
    high = asp >= 4
    if rea == 1:
        return "Voluntary mover" if high else "Forced mover"
    pref = rea in (2, 6)
    if high:
        return "Ambivalent immobility" if pref else "Involuntary immobility"
    return "Voluntary/acquiescent immobility" if pref else "Precarious immobility"


# ---- respondent-level dataset ----
R = pd.DataFrame({"id": k["no"].values})
R["female"] = (k.q1 == 2).astype(int).values
R["age"] = k.q2_1.values
R["older60"] = (k.q2_1 >= 60).astype(int).values
R["climate_interest"] = k.q7.values
R["tertiary"] = (k.q113 >= 3).astype(int).values
R["income_band"] = k.q122.values
R["net_assets_band"] = k.q123.values
R["debt_burden"] = k.q124.values
R["renter"] = (k.q118 != 1).astype(int).values
R["cost_threshold_raw"] = k.q111.values
R["cost_le100k"] = k.q111.isin([1, 2, 3]).astype(int).values
R["cost_100_300k"] = k.q111.isin([4, 5]).astype(int).values
R["cost_ge300k"] = k.q111.isin([6, 7]).astype(int).values
R["not_employed"] = k.q126.isin([5, 6, 7, 8]).astype(int).values
R["job_tied"] = k.q129.isin([3, 4]).astype(int).values
R["hh_size"] = k.q115_1.values
R["care_dependent"] = (k.q116_1.notna() | k.q116_3.notna() | k.q116_4.notna()).astype(int).values
R["born_province"] = k.q117.isin([1, 2, 3]).astype(int).values
R["years8"] = k.q117.isin([3, 6]).astype(int).values
for h, (cur, asp, fea, nec, rea, dmg) in H.items():
    R["asp_" + h] = k[asp].values
    R["reason_" + h] = k[rea].values
    R["damage_" + h] = k[dmg].values
    R["type_" + h] = [rtype(a, r) for a, r in zip(k[asp], k[rea])]
mov = sum((R["reason_" + h] == 1).astype(int) for h in H)
R["n_mover"] = mov
R["pattern"] = np.select([mov == 5, mov == 0], ["Always mover", "Always stayer"], "Conditional stayer")
R["damage_mean"] = R[[f"damage_{h}" for h in H]].mean(axis=1).round(3)

# ---- person-hazard dataset ----
base = [c for c in R.columns if not c.startswith(("asp_", "reason_", "damage_", "type_"))]
L = []
for h in H:
    t = R[base].copy()
    t.insert(1, "hazard", LABEL[h])
    t["aspiration"] = R["asp_" + h]
    t["stay_reason"] = R["reason_" + h]
    t["damage"] = R["damage_" + h]
    t["type"] = R["type_" + h]
    t["mover"] = (t["stay_reason"] == 1).astype(int)
    L.append(t)
L = pd.concat(L).sort_values("id", kind="stable").reset_index(drop=True)

print(R["pattern"].value_counts().to_dict())
print("Person-hazard rows:", len(L))

# ---- write (codebook sheet copied from the existing codebook file if present) ----
try:
    cb_sheet = pd.read_excel("Codebook.xlsx")
except FileNotFoundError:
    cb_sheet = None
with pd.ExcelWriter("Analysis_data.xlsx") as w:
    R.to_excel(w, sheet_name="respondent", index=False)
    L.to_excel(w, sheet_name="person_hazard", index=False)
    if cb_sheet is not None:
        cb_sheet.to_excel(w, sheet_name="codebook", index=False)
print("Saved Analysis_data.xlsx")
