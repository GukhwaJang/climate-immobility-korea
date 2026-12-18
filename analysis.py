"""
Dynamics of (im)mobility under five climate risks:
Evidence from a nationwide scenario survey in South Korea

Analysis code. Reads Analysis_data.xlsx and reproduces Table 2, Table 3,
Table 4 (with the linearity and IIA checks), Table 5, Supplementary Table S1
the values and plot of Fig. 2 (saved as Fig2.png) and a robustness check
of Table 4 without the sea-level rise observations.

Required packages: pandas, numpy, scipy, statsmodels, openpyxl, matplotlib
"""

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from itertools import combinations
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)

DATA_PATH = "Analysis_data.xlsx"
R = pd.read_excel(DATA_PATH, sheet_name="respondent")    # 874 respondents
L = pd.read_excel(DATA_PATH, sheet_name="person_hazard")  # 4,370 person-hazard rows

HAZARDS = ["Heatwave and tropical nights", "Urban flooding and heavy rainfall",
           "Wildfire", "Storm surge and coastal flooding", "Long-term sea-level rise"]
TYPES = ["Voluntary mover", "Forced mover",
         "Involuntary immobility", "Ambivalent immobility",
         "Precarious immobility", "Voluntary/acquiescent immobility"]
PATTERNS = ["Always stayer", "Conditional stayer", "Always mover"]


def stars(p):
    return "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else ""


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    out, prev, m = np.empty(len(p)), 0.0, len(p)
    for rank, i in enumerate(order):
        prev = max(prev, min(1.0, (m - rank) * p[i]))
        out[i] = prev
    return out


# Derived categories used in the tables
R["cost_cannot"] = (R["cost_threshold_raw"] == 8).astype(int)
R["employed_mobile"] = ((R["not_employed"] == 0) & (R["job_tied"] == 0)).astype(int)

# ------------------------------------------------------------------
# Supplementary Table S1: response types by hazard
# ------------------------------------------------------------------
print("=" * 70)
print("Supplementary Table S1. Response types by climate hazard (n, %)")
print("=" * 70)
s1 = pd.crosstab(L["type"], L["hazard"]).reindex(index=TYPES, columns=HAZARDS)
s1["All hazards"] = s1.sum(axis=1)
pct = (s1 / s1.sum() * 100).round(1)
print(s1.astype(str) + " (" + pct.astype(str) + ")")
print("Movers:", L["mover"].sum(), "| Stayers:", (1 - L["mover"]).sum())

# ------------------------------------------------------------------
# Cross-hazard patterns
# ------------------------------------------------------------------
print("\n[Cross-hazard patterns]")
print(R["pattern"].value_counts().reindex(PATTERNS))

# ------------------------------------------------------------------
# Table 2: characteristics of the analytical sample
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Table 2. Characteristics of the analytical sample (N = 874)")
print("=" * 70)
CONT = [("climate_interest", "Climate change interest (1-5)", R),
        ("damage", "Direct damage experience (1-5)", L),
        ("income_band", "Monthly household income (1-7)", R),
        ("net_assets_band", "Net assets (1-7)", R),
        ("debt_burden", "Housing cost and debt burden (1-5)", R),
        ("hh_size", "Household size", R)]
for v, lab, df in CONT:
    s = df[v]
    print(f"  {lab:40s} {s.mean():.2f}  SD {s.std():.2f}  min {s.min()}  max {s.max()}")
BIN = [("female", "Female"), ("older60", "Older adult (60+)"),
       ("tertiary", "Tertiary education"), ("renter", "Renter"),
       ("cost_cannot", "Cannot afford to move at all"),
       ("cost_le100k", "Up to KRW 100k per month"),
       ("cost_100_300k", "KRW 100-300k per month"),
       ("cost_ge300k", "KRW 300k or more per month"),
       ("employed_mobile", "Employed and able to relocate"),
       ("job_tied", "Employed, job-tied"), ("not_employed", "Not employed"),
       ("care_dependent", "Care-dependent household member"),
       ("born_province", "Born in current province"),
       ("years8", "8+ years in current neighbourhood")]
for v, lab in BIN:
    n = R[v].sum()
    print(f"  {lab:40s} {n} ({n / len(R) * 100:.1f})")

# ------------------------------------------------------------------
# Table 3: comparison of the three cross-hazard patterns
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Table 3. Baseline characteristics of the three cross-hazard patterns")
print("=" * 70)


def dunn(groups):
    """Dunn's test with Holm correction (tie-corrected)."""
    allv = np.concatenate(groups)
    ranks = stats.rankdata(allv)
    n = len(allv)
    _, counts = np.unique(allv, return_counts=True)
    tie = np.sum(counts ** 3 - counts) / (12 * (n - 1))
    idx = np.cumsum([0] + [len(g) for g in groups])
    mean_r = [ranks[idx[i]:idx[i + 1]].mean() for i in range(len(groups))]
    pairs, ps = [], []
    for i, j in combinations(range(len(groups)), 2):
        se = np.sqrt((n * (n + 1) / 12 - tie) * (1 / len(groups[i]) + 1 / len(groups[j])))
        z = (mean_r[i] - mean_r[j]) / se
        pairs.append((i, j))
        ps.append(2 * stats.norm.sf(abs(z)))
    return pairs, holm(ps)


R["damage_mean"] = R["damage_mean"].astype(float)
T3_CONT = [("climate_interest", "Climate change interest (1-5)"),
           ("damage_mean", "Direct damage experience (person-hazard mean)"),
           ("income_band", "Monthly household income (1-7)"),
           ("net_assets_band", "Net assets (1-7)"),
           ("debt_burden", "Housing cost and debt burden (1-5)"),
           ("hh_size", "Household size")]
print(f"  {'':46s} {'Always st.':>10s} {'Conditional':>11s} {'Always mv.':>10s}   p")
for v, lab in T3_CONT:
    g = [R.loc[R["pattern"] == p, v].values for p in PATTERNS]
    _, p = stats.kruskal(*g)
    print(f"  {lab:46s} {g[0].mean():10.2f} {g[1].mean():11.2f} {g[2].mean():10.2f}   {p:.3f}{stars(p)}")
    if p < .05:
        pairs, ph = dunn(g)
        for (i, j), q in zip(pairs, ph):
            print(f"      Dunn (Holm) {PATTERNS[i]} vs {PATTERNS[j]}: p = {q:.3f}{stars(q)}")
for v, lab in BIN[:2] + [BIN[2]] + BIN[3:]:
    if v in ("female", "older60", "tertiary", "renter", "cost_cannot", "cost_le100k",
             "cost_100_300k", "cost_ge300k", "employed_mobile", "job_tied",
             "not_employed", "care_dependent", "born_province", "years8"):
        tab = pd.crosstab(R["pattern"], R[v]).reindex(PATTERNS)
        chi2, p, _, _ = stats.chi2_contingency(tab, correction=False)
        pc = [R.loc[R["pattern"] == q, v].mean() * 100 for q in PATTERNS]
        print(f"  {lab:46s} {pc[0]:10.1f} {pc[1]:11.1f} {pc[2]:10.1f}   {p:.3f}{stars(p)}")
        if p < .05:
            ps, prs = [], []
            for i, j in combinations(range(3), 2):
                sub = tab.iloc[[i, j]]
                ps.append(stats.fisher_exact(sub.values)[1])
                prs.append((i, j))
            for (i, j), q in zip(prs, holm(ps)):
                print(f"      Fisher (Holm) {PATTERNS[i]} vs {PATTERNS[j]}: p = {q:.3f}{stars(q)}")

# ------------------------------------------------------------------
# Table 4: multinomial logistic regression among stayers
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Table 4. Multinomial logit of the form of immobility (stayers)")
print("=" * 70)
S = L[L["mover"] == 0].copy().reset_index(drop=True)
OUTCOME = {"Voluntary/acquiescent immobility": 0, "Involuntary immobility": 1,
           "Ambivalent immobility": 2, "Precarious immobility": 3}
S["y"] = S["type"].map(OUTCOME)
for h, short in zip(HAZARDS[1:], ["flood", "fire", "surge", "slr"]):
    S["hz_" + short] = (S["hazard"] == h).astype(int)

X_VARS = ["hz_flood", "hz_fire", "hz_surge", "hz_slr",
          "climate_interest", "damage",
          "female", "older60", "tertiary", "income_band", "net_assets_band",
          "debt_burden", "renter", "cost_le100k", "cost_100_300k", "cost_ge300k",
          "not_employed", "job_tied", "hh_size", "care_dependent",
          "born_province", "years8"]
X = sm.add_constant(S[X_VARS].astype(float))
model = sm.MNLogit(S["y"], X).fit(method="newton", maxiter=200, disp=False,
                                  cov_type="cluster", cov_kwds={"groups": S["id"]})

print(f"Respondents: {S['id'].nunique()}  person-hazard observations: {len(S)}")
print(S["type"].value_counts())
cols = ["Involuntary", "Ambivalent", "Precarious"]
params, bse, pv = model.params, model.bse, model.pvalues
out = pd.DataFrame(index=X_VARS)
for k, c in enumerate(cols):
    b, se, p = params.iloc[:, k], bse.iloc[:, k], pv.iloc[:, k]
    out[c] = [f"{np.exp(b[v]):.2f} ({np.exp(b[v] - 1.96 * se[v]):.2f}-"
              f"{np.exp(b[v] + 1.96 * se[v]):.2f}){stars(p[v])}" for v in X_VARS]
print(out.to_string())
print(f"McFadden pseudo R2: {model.prsquared:.3f}")

# Assumption checks
min_cat = S["y"].value_counts().min()
print(f"\nObservations per parameter (smallest category): {min_cat / (len(X_VARS) + 1):.1f}")
vif = [variance_inflation_factor(X.values, i) for i in range(1, X.shape[1])]
print(f"Maximum VIF: {max(vif):.2f}")
print("Ambivalent observations among respondents who cannot afford to move at all:",
      int(((S["y"] == 2) & (S["cost_le100k"] + S["cost_100_300k"] + S["cost_ge300k"] == 0)).sum()))

# ------------------------------------------------------------------
# Table 5: average predicted shares by condition
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Table 5. Average predicted shares (%) of the four forms of immobility")
print("=" * 70)
ORDER = ["Voluntary/acquiescent", "Involuntary", "Ambivalent", "Precarious"]


def aps(setter):
    Xc = X.copy()
    setter(Xc)
    pr = model.predict(Xc).mean(axis=0) * 100
    return pd.Series(pr.values, index=ORDER)


def set_cols(d):
    def f(Xc):
        for k, v in d.items():
            Xc[k] = v
    return f


HZ0 = {"hz_flood": 0, "hz_fire": 0, "hz_surge": 0, "hz_slr": 0}
C0 = {"cost_le100k": 0, "cost_100_300k": 0, "cost_ge300k": 0}
E0 = {"not_employed": 0, "job_tied": 0}
CONDS = [
    ("Heatwave", HZ0),
    ("Urban flooding", {**HZ0, "hz_flood": 1}),
    ("Wildfire", {**HZ0, "hz_fire": 1}),
    ("Storm surge", {**HZ0, "hz_surge": 1}),
    ("Sea-level rise", {**HZ0, "hz_slr": 1}),
    ("Cannot afford to move", C0),
    ("Up to KRW 100k", {**C0, "cost_le100k": 1}),
    ("KRW 100-300k", {**C0, "cost_100_300k": 1}),
    ("KRW 300k or more", {**C0, "cost_ge300k": 1}),
    ("Employed, mobile", E0),
    ("Job-tied", {**E0, "job_tied": 1}),
    ("Not employed", {**E0, "not_employed": 1}),
    ("Debt burden 1", {"debt_burden": 1}),
    ("Debt burden 3", {"debt_burden": 3}),
    ("Debt burden 5", {"debt_burden": 5}),
    ("Aged 19-59", {"older60": 0}),
    ("Aged 60 or over", {"older60": 1}),
    ("High school or below", {"tertiary": 0}),
    ("Tertiary", {"tertiary": 1}),
    ("Born elsewhere", {"born_province": 0}),
    ("Born in current province", {"born_province": 1}),
]
t5 = pd.DataFrame({lab: aps(set_cols(d)) for lab, d in CONDS}).T.round(1)
t5 = t5[["Voluntary/acquiescent", "Ambivalent", "Involuntary", "Precarious"]]
print(t5.to_string())

# ------------------------------------------------------------------
# Model assumption checks for Table 4: linearity and IIA
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Assumption checks for the multinomial logit (Table 4)")
print("=" * 70)


def fit_mnl(data, xvars, cluster=True):
    Xd = sm.add_constant(data[xvars].astype(float))
    kw = dict(cov_type="cluster", cov_kwds={"groups": data["id"]}) if cluster else {}
    return sm.MNLogit(data["y"], Xd).fit(method="newton", maxiter=200, disp=False, **kw), Xd


# (1) Linearity of ordinal and count variables in the logit:
#     add the squared term and test it jointly across the three equations
#     with a cluster-robust Wald test; Holm correction across variables.
ORD = ["climate_interest", "damage", "income_band", "net_assets_band",
       "debt_burden", "hh_size"]
rows = []
for v in ORD:
    S[v + "_sq"] = S[v].astype(float) ** 2
    m, Xd = fit_mnl(S, X_VARS + [v + "_sq"])
    k = list(Xd.columns).index(v + "_sq")
    b = m.params.values[k, :]
    idx = [j * Xd.shape[1] + k for j in range(m.params.shape[1])]
    V = m.cov_params().values[np.ix_(idx, idx)]
    chi2 = float(b @ np.linalg.solve(V, b))
    rows.append((v, chi2, len(b), stats.chi2.sf(chi2, len(b))))
lin = pd.DataFrame(rows, columns=["variable", "chi2", "df", "p"])
lin["p_holm"] = holm(lin["p"].values)
print("[Linearity: squared term, cluster-robust Wald test]")
print(lin.round(3).to_string(index=False))

# (2) Independence of irrelevant alternatives: Hausman-McFadden test,
#     omitting each non-reference outcome in turn and comparing the
#     coefficients of the remaining equations (model-based covariance).
full, Xf = fit_mnl(S, X_VARS, cluster=False)
NAMES = {1: "Involuntary", 2: "Ambivalent", 3: "Precarious"}
print("\n[IIA: Hausman-McFadden test]")
for drop in (1, 2, 3):
    sub = S[S["y"] != drop].copy()
    keep = [c for c in (1, 2, 3) if c != drop]
    sub["y"] = sub["y"].map({0: 0, keep[0]: 1, keep[1]: 2})
    restr, Xr = fit_mnl(sub, X_VARS, cluster=False)
    p = Xf.shape[1]
    cols_full = [c - 1 for c in keep]          # equation columns in the full model
    bf = np.concatenate([full.params.values[:, c] for c in cols_full])
    br = np.concatenate([restr.params.values[:, j] for j in range(2)])
    Vf_all = full.cov_params().values
    idx_f = [c * p + i for c in cols_full for i in range(p)]
    Vf = Vf_all[np.ix_(idx_f, idx_f)]
    Vr = restr.cov_params().values
    d = br - bf
    chi2 = float(d @ np.linalg.pinv(Vr - Vf) @ d)
    df = len(d)
    pval = stats.chi2.sf(max(chi2, 0), df)
    print(f"  Omitting {NAMES[drop]:12s} chi2({df}) = {chi2:8.2f}  p = {pval:.3f}"
          + ("  (negative statistic: no evidence against IIA)" if chi2 < 0 else ""))

# ------------------------------------------------------------------
# Fig. 2: cross-hazard mobility patterns
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Fig. 2. Cross-hazard mobility patterns (N = 874)")
print("=" * 70)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# (a) number of hazards under which respondents would stay
R["n_stay"] = 5 - R["n_mover"]
fa = R["n_stay"].value_counts().reindex(range(6), fill_value=0)
print("[a] Number of hazards under which the respondent would stay")
print(pd.DataFrame({"n": fa, "%": (fa / len(R) * 100).round(1)}).to_string())

# (b) hazard-specific responses of conditional stayers
cs_ids = R.loc[R["pattern"] == "Conditional stayer", "id"]
LB = L[L["id"].isin(cs_ids)]
fb = pd.crosstab(LB["type"], LB["hazard"]).reindex(index=TYPES, columns=HAZARDS, fill_value=0)
print("\n[b] Conditional stayers (n = %d): response type by hazard (n)" % len(cs_ids))
print(fb.to_string())
mv = LB.groupby("hazard")["mover"].agg(["sum", "mean"]).reindex(HAZARDS)
print("Movers by hazard:", {h: f"{int(r['sum'])} ({r['mean'] * 100:.1f}%)" for h, r in mv.iterrows()})
stay = LB[LB["mover"] == 0]
inv = stay.groupby("hazard")["type"].apply(lambda s: (s == "Involuntary immobility").mean() * 100).reindex(HAZARDS)
print("Involuntary share among staying responses (%):", inv.round(1).to_dict())

# (c) forms of immobility among always stayers
as_ids = R.loc[R["pattern"] == "Always stayer", "id"]
LC = L[L["id"].isin(as_ids)]
fc = (pd.crosstab(LC["type"], LC["hazard"], normalize="columns") * 100).reindex(index=TYPES[2:], columns=HAZARDS)
print("\n[c] Always stayers (n = %d): form of immobility by hazard (%%)" % len(as_ids))
print(fc.round(1).to_string())
same = LC.groupby("id")["type"].nunique().eq(1).sum()
print(f"Same form under all five hazards: {same} ({same / len(as_ids) * 100:.1f}%)")
hi = LC.assign(h=LC["aspiration"] >= 4).groupby("id")["h"].nunique().gt(1).mean() * 100
pref = LC.assign(p=LC["stay_reason"].isin([2, 6])).groupby("id")["p"].nunique().gt(1).mean() * 100
print(f"Changed between high and low aspiration: {hi:.1f}%  | changed reason type: {pref:.1f}%")

SHORT = ["Heat", "Flood", "Wildfire", "Storm\nsurge", "Sea-level\nrise"]
COL = {"Voluntary mover": "#8c8c8c", "Forced mover": "#c9c9c9",
       "Involuntary immobility": "#b2403a", "Ambivalent immobility": "#e3a33b",
       "Precarious immobility": "#3a6ea5", "Voluntary/acquiescent immobility": "#6aa96a"}
fig, ax = plt.subplots(1, 3, figsize=(12, 4))
ax[0].bar(fa.index, fa.values, color=["#3a6ea5"] + ["#e3a33b"] * 4 + ["#6aa96a"])
ax[0].set_xlabel("Number of hazards under which the respondent would stay")
ax[0].set_ylabel("Respondents"); ax[0].set_title("(a) All respondents (N = 874)")
for panel, tab, ttl in ((ax[1], fb, "(b) Conditional stayers (n = %d)" % len(cs_ids)),
                        (ax[2], fc, "(c) Always stayers (n = %d)" % len(as_ids))):
    share = tab / tab.sum() * 100
    bottom = np.zeros(len(HAZARDS))
    for t in share.index:
        panel.bar(SHORT, share.loc[t].values, bottom=bottom, color=COL[t], label=t)
        bottom += share.loc[t].values
    panel.set_ylabel("%"); panel.set_title(ttl); panel.tick_params(axis="x", labelsize=8)
ax[1].legend(fontsize=7, loc="upper left", bbox_to_anchor=(0, -0.12), ncol=2, frameon=False)
plt.tight_layout()
plt.savefig("Fig2.png", dpi=300)
print("\nSaved Fig2.png")

# ------------------------------------------------------------------
# Robustness check: Table 4 model without long-term sea-level rise
# (damage experience for sea-level rise is proxied by storm surge
#  experience; this check drops those observations)
# ------------------------------------------------------------------
print("\n" + "=" * 70)
print("Robustness check: Table 4 model excluding sea-level rise observations")
print("=" * 70)
S2 = S[S["hazard"] != "Long-term sea-level rise"].copy()
X2_VARS = [v for v in X_VARS if v != "hz_slr"]
rob, X2 = fit_mnl(S2, X2_VARS)
print(f"Respondents: {S2['id'].nunique()}  person-hazard observations: {len(S2)}")
rob_tab = pd.DataFrame(index=X2_VARS)
for k, c in enumerate(cols):
    b, se, p = rob.params.iloc[:, k], rob.bse.iloc[:, k], rob.pvalues.iloc[:, k]
    rob_tab[c] = [f"{np.exp(b[v]):.2f} ({np.exp(b[v] - 1.96 * se[v]):.2f}-"
                  f"{np.exp(b[v] + 1.96 * se[v]):.2f}){stars(p[v])}" for v in X2_VARS]
print(rob_tab.to_string())
print(f"McFadden pseudo R2: {rob.prsquared:.3f}")
