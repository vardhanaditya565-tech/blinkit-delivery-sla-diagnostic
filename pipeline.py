"""D3: reusable pipeline. Run: python pipeline.py"""
import pandas as pd

RAW_FILE = "orders_raw.csv"          # the raw file name is set in this one line
STORES_FILE = "dark_stores.csv"


def clean(raw, stores):
    df = raw.drop_duplicates().copy()
    df = df[df["customer_id"] != "test_01"].copy()
    df = df.drop(columns=["city"]).merge(stores, on="store_id", how="left")
    cols = ["order_id", "customer_id", "store_id", "city", "cluster", "order_ts",
            "category", "items", "order_value_inr", "distance_km",
            "delivery_minutes", "status"]
    return df[cols].sort_values("order_ts").reset_index(drop=True)


def check(raw, clean_df):
    dedup = raw.drop_duplicates()
    table = pd.DataFrame([
        ("Raw rows", len(raw)),
        ("Exact duplicate rows removed", len(raw) - len(dedup)),
        ("Test records removed (customer_id = test_01)",
         int((dedup["customer_id"] == "test_01").sum())),
        ("Rows after cleaning", len(clean_df)),
        ("Cancelled", int((clean_df["status"] == "cancelled").sum())),
        ("Delivered", int((clean_df["status"] == "delivered").sum())),
    ], columns=["step", "rows"])
    print(table.to_string(index=False))
    return table


def summarize(clean_df):
    d = clean_df[clean_df["status"] == "delivered"].copy()
    d["on_time"] = (d["delivery_minutes"] <= 10).astype(int)
    print(f"\nOverall compliance: {d['on_time'].mean() * 100:.2f}% "
          f"({int(d['on_time'].sum())} of {len(d)} delivered orders)")
    by_city = d.groupby("city")["on_time"].agg(["sum", "count", "mean"])
    by_city["compliance_pct"] = (by_city["mean"] * 100).round(2)
    print("\nCompliance by city:")
    print(by_city[["sum", "count", "compliance_pct"]].to_string())
    by_cluster = d.groupby(["city", "cluster"])["on_time"].agg(["count", "mean"])
    by_cluster["compliance_pct"] = (by_cluster["mean"] * 100).round(2)
    worst = by_cluster["compliance_pct"].idxmin()
    print(f"\nWorst cluster: {worst[1]} ({worst[0]}) at "
          f"{by_cluster.loc[worst, 'compliance_pct']:.2f}% compliance "
          f"on {int(by_cluster.loc[worst, 'count'])} delivered orders")
    return by_city, by_cluster


if __name__ == "__main__":
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)
    clean_df = clean(raw, stores)
    check(raw, clean_df)
    summarize(clean_df)
