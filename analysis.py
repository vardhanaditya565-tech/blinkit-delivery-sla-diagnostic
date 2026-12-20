"""Analysis for A2-A3, B1-B5, D2 audit checks and the X1 extension.

Run after make_data.py and clean.py:  python analysis.py
Every number quoted in README.md is printed here or by the SQL files in sql/.
"""
import math
import sqlite3

import pandas as pd

pd.set_option("display.width", 120)

clean = pd.read_csv("orders_clean.csv", parse_dates=["order_ts"])
raw = pd.read_csv("orders_raw.csv")
d = clean[clean["status"] == "delivered"].copy()
d["on_time"] = (d["delivery_minutes"] <= 10).astype(int)
d["late"] = (d["delivery_minutes"] > 10).astype(int)
d["hour"] = d["order_ts"].dt.hour
d["week"] = ((d["order_ts"].dt.day - 2) // 7) + 1


def day_part(h):
    if 7 <= h <= 10: return "Morning 07-10"
    if 11 <= h <= 14: return "Midday 11-14"
    if 15 <= h <= 18: return "Afternoon 15-18"
    if 19 <= h <= 21: return "Evening 19-21"
    return "Night 22-23"


d["day_part"] = d["hour"].map(day_part)
ORDER = ["Morning 07-10", "Midday 11-14", "Afternoon 15-18", "Evening 19-21", "Night 22-23"]

print("=== A2: compliance <=10 vs <10 ===")
print(f"delivered={len(d)}  exactly_10.0={int((d['delivery_minutes'] == 10.0).sum())}")
print(f"compliance <=10: {(d['delivery_minutes'] <= 10).mean() * 100:.2f}%")
print(f"compliance <10 : {(d['delivery_minutes'] < 10).mean() * 100:.2f}%")
print(f"mean minutes (delivered): {d['delivery_minutes'].mean():.2f}  "
      f"median: {d['delivery_minutes'].median():.1f}  min: {d['delivery_minutes'].min():.1f}")

print("\n=== A3: pandas baseline (compare with sql/a3_baseline.sql) ===")
print(f"overall compliance: {d['on_time'].mean() * 100:.2f}% ({int(d['on_time'].sum())}/{len(d)})")
print(d.groupby("city")["on_time"].agg(orders="count", on_time="sum",
      compliance_pct=lambda s: round(s.mean() * 100, 2)).to_string())
print(d.groupby("week")["on_time"].agg(orders="count", on_time="sum",
      compliance_pct=lambda s: round(s.mean() * 100, 2)).to_string())

con = sqlite3.connect("qc.db")
clean.to_sql("orders_clean", con, if_exists="replace", index=False)
for name in ["sql/a3_baseline.sql", "sql/b1_daypart.sql", "sql/b2_cluster_rank.sql",
             "sql/x1_distance.sql"]:
    print(f"\n=== SQL: {name} ===")
    for stmt in open(name).read().split(";"):
        stmt = "\n".join(l for l in stmt.splitlines()
                         if not l.strip().startswith("--")).strip()
        if stmt:
            print(pd.read_sql(stmt, con).to_string(index=False))

print("\n=== B3: compliance by category (pandas) ===")
cat = d.groupby("category")["on_time"].agg(orders="count", late=lambda s: int((1 - s).sum()),
      compliance_pct=lambda s: round(s.mean() * 100, 2)).sort_values("compliance_pct")
print(cat.to_string())
weakest = list(cat.index[:2])
print("two weakest:", weakest)
for c in weakest:
    sub = d[d["category"] == c]
    print(f"\n-- {c} by city --")
    print(sub.groupby("city")["on_time"].agg(orders="count",
          compliance_pct=lambda s: round(s.mean() * 100, 2)).to_string())
    print(f"-- {c}: Evening vs other hours --")
    sub = sub.assign(period=sub["day_part"].eq("Evening 19-21").map(
        {True: "Evening", False: "Other hours"}))
    print(sub.groupby("period")["on_time"].agg(orders="count",
          compliance_pct=lambda s: round(s.mean() * 100, 2)).to_string())
    print(f"-- {c}: share of orders in Evening = "
          f"{(sub['day_part'] == 'Evening 19-21').mean() * 100:.1f}% "
          f"(all delivered: {(d['day_part'] == 'Evening 19-21').mean() * 100:.1f}%)")
print("\nCategory x city compliance % (pivot):")
print(d.pivot_table(index="category", columns="city", values="on_time",
      aggfunc=lambda s: round(s.mean() * 100, 2)).to_string())
print("\nCategory x Evening/Other compliance % (pivot):")
d["period"] = d["day_part"].eq("Evening 19-21").map({True: "Evening", False: "Other"})
print(d.pivot_table(index="category", columns="period", values="on_time",
      aggfunc=lambda s: round(s.mean() * 100, 2)).to_string())

print("\n=== B4: excess late orders by family ===")
overall_late_rate = d["late"].mean()
print(f"overall late rate = {overall_late_rate:.4f} ({overall_late_rate * 100:.2f}%)")


def excess(group_cols):
    g = d.groupby(group_cols).agg(orders=("late", "count"), late_orders=("late", "sum"),
          compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2))).reset_index()
    g["excess_late"] = (g["late_orders"] - g["orders"] * overall_late_rate).round(1)
    return g.sort_values("excess_late", ascending=False)


fam_day = excess("day_part"); fam_clu = excess(["city", "cluster"])
fam_cc = excess(["city", "category"])
print("\nDay-parts:\n", fam_day.to_string(index=False))
print("\nClusters:\n", fam_clu.to_string(index=False))
print("\nCity x category:\n", fam_cc.to_string(index=False))
top = [("day-part", fam_day.iloc[0]), ("cluster", fam_clu.iloc[0]),
       ("city x category", fam_cc.iloc[0])]
print("\nLargest from each family, ranked:")
for fam, row in sorted(top, key=lambda t: -t[1]["excess_late"]):
    print(fam, dict(row))

print("\n=== B5: 95% confidence intervals for mean-minutes gaps ===")


def ci(seg, comp, label):
    m1, m2 = seg.mean(), comp.mean()
    se = math.sqrt(seg.var(ddof=1) / len(seg) + comp.var(ddof=1) / len(comp))
    gap = m1 - m2
    lo, hi = gap - 1.96 * se, gap + 1.96 * se
    print(f"{label}: n1={len(seg)} mean1={m1:.2f} | n2={len(comp)} mean2={m2:.2f} | "
          f"gap={gap:+.2f} min, SE={se:.3f}, 95% CI [{lo:+.2f}, {hi:+.2f}], "
          f"includes zero: {'YES' if lo <= 0 <= hi else 'NO'}")
    return gap, lo, hi


ev = d[d["day_part"] == "Evening 19-21"]["delivery_minutes"]
ci(ev, d[d["day_part"] != "Evening 19-21"]["delivery_minutes"],
   "Evening vs all other day-parts")
wf = d[d["cluster"] == "Whitefield"]["delivery_minutes"]
ci(wf, d[d["cluster"] != "Whitefield"]["delivery_minutes"],
   "Whitefield vs all other clusters")
# city x category winner is filled from B4 output; compute for the top pair
top_cc = fam_cc.iloc[0]
seg = d[(d["city"] == top_cc["city"]) & (d["category"] == top_cc["category"])]
comp = d[(d["city"] == top_cc["city"]) & (d["category"] != top_cc["category"])]
ci(seg["delivery_minutes"], comp["delivery_minutes"],
   f"{top_cc['city']} x {top_cc['category']} vs other categories in {top_cc['city']}")
ice = d[d["category"] == "Ice Cream & Frozen"]["delivery_minutes"]
gro = d[d["category"] == "Grocery & Staples"]["delivery_minutes"]
ci(ice, gro, "Ice Cream & Frozen vs Grocery & Staples (all hours)")
dne = d[d["day_part"] != "Evening 19-21"]
ci(dne[dne["category"] == "Ice Cream & Frozen"]["delivery_minutes"],
   dne[dne["category"] == "Grocery & Staples"]["delivery_minutes"],
   "Ice Cream & Frozen vs Grocery & Staples (outside Evening)")

print("\n=== D2 audit checks ===")
print(f"raw rows={len(raw)}, raw date range {raw['order_ts'].min()} to {raw['order_ts'].max()}")
print("raw columns:", list(raw.columns))
print("Mumbai delivered (clean):", int(((d['city'] == 'Mumbai')).sum()),
      "| Mumbai rows in raw with exact spelling 'Mumbai':",
      int((raw['city'] == 'Mumbai').sum()),
      "| raw Mumbai-spelling variants delivered:",
      raw[raw['city'].str.strip().str.lower() == 'mumbai']['status'].value_counts().to_dict())
print(f"mean delivered minutes={d['delivery_minutes'].mean():.2f}, "
      f"share <=10 = {(d['delivery_minutes'] <= 10).mean() * 100:.2f}%")
print(f"min delivered minutes (clean)={d['delivery_minutes'].min():.1f}; "
      f"min in raw={raw['delivery_minutes'].min():.1f} "
      f"(test records at 1.0: {int((raw['delivery_minutes'] == 1.0).sum())}, "
      f"all test_01: {bool((raw.loc[raw['delivery_minutes'] == 1.0, 'customer_id'] == 'test_01').all())})")
wk = d.groupby("week")["on_time"].mean() * 100
print("weekly compliance %:", {int(k): round(v, 2) for k, v in wk.items()},
      f"| week1-week4 drop = {wk.loc[1] - wk.loc[4]:.2f} pp")
print("columns available for causes:", list(clean.columns))

print("\n=== X1: distance buckets (pandas mirror of sql/x1_distance.sql) ===")
def bucket(x):
    return "under 1.0 km" if x < 1.0 else ("1.0 to 1.5 km" if x <= 1.5 else "over 1.5 km")
d["dist_bucket"] = d["distance_km"].map(bucket)
for label, frame in [("all clusters", d), ("excluding Whitefield", d[d["cluster"] != "Whitefield"])]:
    print(label)
    print(frame.groupby("dist_bucket")["on_time"].agg(orders="count",
          compliance_pct=lambda s: round(s.mean() * 100, 2))
          .reindex(["under 1.0 km", "1.0 to 1.5 km", "over 1.5 km"]).to_string())
print("Whitefield distance: mean", round(d[d.cluster=='Whitefield']['distance_km'].mean(),2),
      "km vs others", round(d[d.cluster!='Whitefield']['distance_km'].mean(),2), "km")
print("share over 1.5 km: Whitefield",
      f"{(d[d.cluster=='Whitefield']['distance_km'] > 1.5).mean()*100:.1f}%",
      "vs others", f"{(d[d.cluster!='Whitefield']['distance_km'] > 1.5).mean()*100:.1f}%")

